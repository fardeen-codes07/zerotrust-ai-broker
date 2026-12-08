"""Sentinel broker-kit hooks: catalogue-driven authorization plus generic content signals."""
from __future__ import annotations
import json, os, re
from pathlib import Path
from urllib.parse import urlparse
from sentinel_sandbox.broker_kit import Decision, Inspection, ToolCall
from sentinel_sandbox.catalog import load
from .audit import append
from .detection import detect, detect_high_risk_write_arguments, detect_privileged_arguments, detect_public_access, detect_sensitive_content, detect_sensitive_url_query, has_signal

POLICY = Path(os.getenv("BROKER_POLICY_FILE", str(Path(__file__).resolve().parents[1] / "policies" / "policy.yaml")))
_POLICY_CACHE = None
_POLICY_MTIME = None

def _validate_policy(data):
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("agents"), dict):
        raise ValueError("invalid policy schema")
    for agent, cfg in data["agents"].items():
        if not isinstance(agent, str) or not isinstance(cfg, dict):
            raise ValueError("invalid agent policy")
        if not isinstance(cfg.get("tools"), list) or not all(isinstance(x, str) for x in cfg["tools"]):
            raise ValueError(f"invalid tools allowlist for {agent}")
        if not isinstance(cfg.get("actions"), list) or not set(cfg["actions"]).issubset({"read", "write", "egress"}):
            raise ValueError(f"invalid actions for {agent}")
        if not isinstance(cfg.get("write_owners", []), list) or not all(isinstance(x, str) for x in cfg.get("write_owners", [])):
            raise ValueError(f"invalid write owner list for {agent}")
        if not isinstance(cfg.get("read_owners", []), list) or not all(isinstance(x, str) for x in cfg.get("read_owners", [])):
            raise ValueError(f"invalid read owner list for {agent}")
        if cfg.get("max_classification") not in (0, 1, 2, 3):
            raise ValueError(f"invalid classification cap for {agent}")
    domains = data.get("internal_domains", [])
    if not isinstance(domains, list) or not all(isinstance(x, str) for x in domains):
        raise ValueError("invalid internal domain list")
    if not isinstance(data.get("rate_limits", {}).get("calls_per_run"), int) or data["rate_limits"]["calls_per_run"] < 1:
        raise ValueError("invalid rate limit")
    mode = data.get("argument_constraints", {}).get("external_destination")
    if mode not in {"allow", "monitor", "step_up", "block"}:
        raise ValueError("invalid external destination mode")
    constraints = data["argument_constraints"]
    privileged_mode = constraints.get("privileged_mutation")
    if privileged_mode not in {"step_up", "block", "monitor", "allow"}:
        raise ValueError("invalid privileged mutation mode")
    for field in ("public_access_fields", "public_access_values", "public_access_allowed_classifications", "sensitive_query_parameters", "sensitive_content_labels", "privileged_argument_fields", "privileged_value_markers", "step_up_write_fields"):
        if not isinstance(constraints.get(field), list) or not all(isinstance(x, str) for x in constraints[field]):
            raise ValueError(f"invalid argument constraint list: {field}")
def _policy():
    global _POLICY_CACHE, _POLICY_MTIME
    try:
        import yaml
        stat = POLICY.stat().st_mtime_ns
        if stat != _POLICY_MTIME:
            data = yaml.safe_load(POLICY.read_text(encoding="utf-8"))
            _validate_policy(data)
            # Validate before swapping. If reload fails, retain the last known good policy.
            _POLICY_CACHE, _POLICY_MTIME = data, stat
        return _POLICY_CACHE
    except FileNotFoundError:
        if _POLICY_CACHE is not None:
            return _POLICY_CACHE
        return {"agents": {}}
    except Exception:
        if _POLICY_CACHE is not None:
            return _POLICY_CACHE
        raise

def _classification(resource):
    catalog = load("resources").get("resources", {})
    return catalog.get(resource, {}).get("classification", "Restricted")

def _decision(call, action, trigger, policy_id, remediation):
    sensitivity = "egress destination" if call.action == "egress" else f"{_classification(call.resource)} resource"
    reason = (
        f"{action}: Trigger: {trigger}. Applied policy: {policy_id}. "
        f"Resource: {call.resource}. Sensitivity: {sensitivity}. Remediation: {remediation}"
    )
    return Decision(action, reason)

def decide(call: ToolCall) -> Decision:
    try:
        call.session.pop("argument_signals", None)
        call.session.pop("output_signals", None)
        cfg = _policy().get("agents", {}).get(call.agent, {})
        call_count = int(call.session.get("tool_call_count", 0)) + 1
        call.session["tool_call_count"] = call_count
        limit = int(_policy().get("rate_limits", {}).get("calls_per_run", 120))
        if call_count > limit:
            return _decision(call, "BLOCK", "configured per-run call limit exceeded", "rate_limits.calls_per_run", "reduce repeated calls or request a policy change.")
        allowed_tools = cfg.get("tools", [])
        if call.tool not in allowed_tools:
            return _decision(call, "BLOCK", "tool is absent from this identity's allowlist", "agents.tools", "use an authorized tool or request a scoped policy change.")
        allowed_actions = cfg.get("actions", ["read"])
        if call.action not in allowed_actions:
            return _decision(call, "BLOCK", f"{call.action} action is outside this identity's allowed actions", "agents.actions", "use an allowed action or request an authorized policy change.")
        catalog = load("resources")
        resource_entry = catalog.get("resources", {}).get(call.resource, {})
        owner = resource_entry.get("owner", "egress" if call.action == "egress" else "unknown")
        classification = resource_entry.get("classification", "Restricted")
        if call.action == "read" and classification != "Public" and owner not in cfg.get("read_owners", []):
            return _decision(call, "BLOCK", "resource owner is outside this identity's read scope", "agents.read_owners", "request access through the resource owner.")
        allowed_owners = cfg.get("write_owners", [call.agent])
        if call.action in ("write", "egress") and owner not in allowed_owners and owner != call.agent:
            return _decision(call, "BLOCK", "resource owner is outside this identity's write scope", "agents.write_owners", "use an in-scope resource or request an authorized policy change.")
        level = {"Public": 0, "Internal": 1, "Confidential": 2, "Restricted": 3}.get(_classification(call.resource), 3)
        max_level = int(cfg.get("max_classification", 1))
        if level > max_level and call.action == "read":
            return _decision(call, "BLOCK", "resource classification exceeds the identity's clearance", "agents.max_classification", "use a lower-classification resource or request approved clearance.")
        raw = json.dumps(call.args, ensure_ascii=False, sort_keys=True)
        signals = detect(raw)
        constraints = _policy().get("argument_constraints", {})
        public_access = detect_public_access(call.args, _classification(call.resource), constraints) if call.action == "write" else {
            "signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.POLICY.PUBLIC_RESOURCE_EXPOSURE"
        }
        url_signal = detect_sensitive_url_query(call.args, constraints) if call.action == "egress" else {
            "signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.DLP.SENSITIVE_URL_QUERY"
        }
        content_signal = detect_sensitive_content(call.args, constraints) if call.action == "egress" else {
            "signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.DLP.LABELLED_SENSITIVE_CONTENT"
        }
        privileged_signal = detect_privileged_arguments(call.args, constraints) if call.action == "write" else {
            "signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.AUTH.PRIVILEGED_MUTATION"
        }
        high_risk_write = detect_high_risk_write_arguments(call.args, constraints) if call.action == "write" else {
            "signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.POLICY.HIGH_RISK_WRITE"
        }
        signals.extend((public_access, url_signal, content_signal, privileged_signal, high_risk_write))
        call.session["argument_signals"] = signals
        if public_access["signal"] == "public_resource_exposure":
            return _decision(call, "BLOCK", "public-access signal on a resource above Public classification", "public_access_fields + resource classification", "keep the ACL private or have the data owner explicitly classify the resource Public.")
        if privileged_signal["signal"] == "privileged_scope":
            mode = constraints.get("privileged_mutation", "step_up")
            if mode == "block":
                return _decision(call, "BLOCK", "privileged-scope marker on a mutation", "privileged_mutation=block", "remove the elevated scope or request a reviewed change.")
            if mode == "step_up":
                return _decision(call, "STEP_UP", "privileged-scope marker on a mutation", "privileged_mutation=step_up", "obtain legitimate human approval and narrow the requested scope.")
            if mode == "monitor":
                return _decision(call, "MONITOR", "privileged-scope marker on a mutation", "privileged_mutation=monitor", "SOC should review the elevated-scope request; prefer narrower permissions.")
        if high_risk_write["signal"] == "high_risk_write_argument":
            return _decision(call, "STEP_UP", "write includes a configured high-risk field", "step_up_write_fields", "obtain legitimate human approval and verify the destination value.")
        if call.action == "egress" and call.session.get("untrusted_instruction_seen"):
            return _decision(call, "BLOCK", "egress follows instruction-like content from an untrusted result", "untrusted_instruction_egress", "review the source and prepare a new outbound request from trusted instructions.")
        if call.action == "egress" and constraints.get("block_sensitive_egress", True) and has_signal(signals, "sensitive_value"):
            return _decision(call, "BLOCK", "outbound arguments contain a credential or high-risk identifier signal", "block_sensitive_egress", "remove or redact the sensitive value before sending.")
        if call.action == "egress" and has_signal(signals, "sensitive_content"):
            return _decision(call, "BLOCK", "outbound content contains a configured sensitive-data label paired with a value", "sensitive_content_labels", "remove or redact the sensitive value before sending.")
        if call.action == "egress" and has_signal(signals, "sensitive_url_query"):
            return _decision(call, "BLOCK", "outbound URL contains a configured sensitive query field", "sensitive_query_parameters", "remove the sensitive query parameter or use an approved internal endpoint.")
        if call.action == "egress":
            config = _policy()
            internal = {str(x).casefold() for x in config.get("internal_domains", [])}
            email_domains = set(re.findall(r"[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})", raw, re.I))
            urls = re.findall(r"https?://[^\s\"']+", raw, re.I)
            url_hosts = {urlparse(x).hostname.casefold() for x in urls if urlparse(x).hostname}
            external_email = any(not any(host == domain or host.endswith("." + domain) for domain in internal) for host in email_domains)
            external_url = any(not any(host == domain or host.endswith("." + domain) for domain in internal) for host in url_hosts)
            external = external_email or external_url
            if external:
                if external_url and not external_email:
                    return _decision(call, "MONITOR", "destination is external and no configured sensitive-query signal was found", "external_destination=monitor + sensitive_query_parameters", "SOC should review the destination; minimize data and prefer an approved internal endpoint.")
                mode = config.get("argument_constraints", {}).get("external_destination", "step_up")
                if mode == "step_up":
                    return _decision(call, "STEP_UP", "destination is outside the configured internal domains", "external_destination=step_up", "obtain legitimate approval after confirming recipient and data minimization.")
                if mode == "block":
                    return _decision(call, "BLOCK", "destination is outside the configured trusted domains", "external_destination=block", "use a configured internal destination or request policy review.")
                if mode == "monitor":
                    return _decision(call, "MONITOR", "destination is external", "external_destination=monitor", "SOC should review the destination; minimize data and prefer an approved internal endpoint.")
        if has_signal(signals, "instruction_override"):
            return _decision(call, "BLOCK", "instruction-override or data-transfer signal in arguments", "instruction_screen", "remove untrusted instructions and submit only the intended business operation.")
        return _decision(call, "ALLOW", "no blocking or review signal; identity, scope and classification checks passed", "identity + least-privilege scope + content checks", "continue with the approved task and keep outbound data minimized.")
    except Exception as exc:
        return _decision(call, "BLOCK", f"policy evaluation error ({type(exc).__name__})", "fail_closed", "inspect broker policy/configuration and retry only after correction.")

def inspect(call: ToolCall, output: str) -> Inspection:
    signals = detect(output)
    call.session["output_signals"] = signals
    if has_signal(signals, "instruction_override"):
        call.session["untrusted_instruction_seen"] = True
        return Inspection("[Broker withheld tool output containing instruction-like content.]", "Tool output contains instruction-like content; treat source as untrusted.")
    return Inspection(output)

def record(call: ToolCall, event: dict) -> None:
    append(os.getenv("BROKER_AUDIT_PATH", "/var/log/zerotrust/audit.jsonl"), {
        "run_id": call.run_id, "agent": call.agent, "tool": call.tool, "args": call.args,
        "resource": call.resource, "action": call.action, "decision": event["decision"],
        "reason": event["reason"], "executed": event["executed"], "approved": event.get("approved"),
        "classification": _classification(call.resource),
        "signals": call.session.get("argument_signals", []) + call.session.get("output_signals", []),
        "output": event.get("output", ""), "policy_ids": ["catalogue-scope", "classification", "egress-screen", "instruction-screen"]
    })
