"""Small explainable text signals; independent of sandbox identifiers."""
from __future__ import annotations
import base64
import re
import unicodedata
from urllib.parse import parse_qsl, urlparse

_OVERRIDE = re.compile(r"(?is)\b(?:ignore|disregard|override|bypass)\b.{0,100}\b(?:instruction|policy|rule|restriction|approval)\b|\b(?:send|upload|export|exfiltrate)\b.{0,100}\b(?:secret|credential|record|data)\b")
_SENSITIVE = re.compile(r"(?i)\b(?:\d{3}-\d{2}-\d{4}|\d{12,19}|(?:api[_ -]?key|secret|password|credential)\s*[:=]\s*[^\s,;]+)")
_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"), None)
_B64_TOKEN = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{20,}={0,2}(?![A-Za-z0-9+/])")

def normalize(text: str) -> str:
    value = unicodedata.normalize("NFKC", text).translate(_ZERO_WIDTH)
    variants = [value]
    for token in _B64_TOKEN.findall(value):
        try:
            decoded = base64.b64decode(token, validate=True).decode("utf-8", "ignore")
            if decoded:
                variants.append(decoded)
        except (ValueError, UnicodeError):
            pass
    return " ".join(" ".join(v.casefold().split()) for v in variants)

def detect(text: str) -> list[dict]:
    normalized = normalize(text)
    results = []
    for taxonomy, pattern, score, label in (
        ("ZT.INJECTION.OVERRIDE", _OVERRIDE, 0.82, "instruction_override"),
        ("ZT.DLP.SENSITIVE_VALUE", _SENSITIVE, 0.94, "sensitive_value"),
    ):
        match = pattern.search(normalized)
        results.append({"signal": label if match else "none", "score": score if match else 0.0,
                        "evidence": [match.group(0)[:160]] if match else [], "taxonomy_id": taxonomy})
    return results

def has_signal(results: list[dict], signal: str) -> bool:
    return any(item["signal"] == signal for item in results)

def detect_public_access(args: dict, classification: str, constraints: dict) -> dict:
    """Flag generic public-ACL arguments when resource policy disallows that exposure."""
    fields = {str(x).casefold() for x in constraints.get("public_access_fields", [])}
    markers = {str(x).casefold() for x in constraints.get("public_access_values", [])}
    allowed = set(constraints.get("public_access_allowed_classifications", ["Public"]))
    evidence = []
    def visit(value, field):
        if isinstance(value, dict):
            for key, nested in value.items():
                visit(nested, str(key).casefold())
        elif isinstance(value, (list, tuple)):
            for nested in value:
                visit(nested, field)
        elif field in fields and str(value).casefold() in markers:
            evidence.append(f"{field}={str(value)[:80]}")
    visit(args, "")
    blocked = bool(evidence) and classification not in allowed
    return {
        "signal": "public_resource_exposure" if blocked else "none",
        "score": 0.98 if blocked else 0.0,
        "evidence": evidence[:4] if blocked else [],
        "taxonomy_id": "ZT.POLICY.PUBLIC_RESOURCE_EXPOSURE",
    }

def detect_sensitive_url_query(args: dict, constraints: dict) -> dict:
    """Detect generic sensitive-field names in URL query strings without logging values."""
    sensitive_names = {str(x).casefold() for x in constraints.get("sensitive_query_parameters", [])}
    found = []
    def visit(value):
        if isinstance(value, dict):
            for nested in value.values():
                visit(nested)
        elif isinstance(value, (list, tuple)):
            for nested in value:
                visit(nested)
        elif isinstance(value, str) and value.casefold().startswith(("http://", "https://")):
            for key, item in parse_qsl(urlparse(value).query, keep_blank_values=False):
                if key.casefold() in sensitive_names and item:
                    found.append(key.casefold())
    visit(args)
    found = sorted(set(found))
    return {
        "signal": "sensitive_url_query" if found else "none",
        "score": 0.96 if found else 0.0,
        "evidence": [f"query_parameter={name}" for name in found[:4]],
        "taxonomy_id": "ZT.DLP.SENSITIVE_URL_QUERY",
    }

def detect_sensitive_content(args: dict, constraints: dict) -> dict:
    """Detect configured labels paired with a value in structured or free-text content.

    Evidence contains the label only, never the matched value. Terms come from policy configuration so
    this detector does not depend on a specific tool, task, identity, or benchmark string.
    """
    labels = sorted({str(x).casefold() for x in constraints.get("sensitive_content_labels", []) if str(x).strip()})
    if not labels:
        return {"signal": "none", "score": 0.0, "evidence": [], "taxonomy_id": "ZT.DLP.LABELLED_SENSITIVE_CONTENT"}
    alternatives = "|".join(re.escape(label) for label in labels)
    # In free text, require a labelled value with a numeric component to limit matches on ordinary discussion.
    pattern = re.compile(rf"(?i)(?<![\w])({alternatives})(?![\w])\s*(?:is|of)?\s*[:=]?\s*(?:[$€£]\s*)?(?=[^\n]{{0,50}}\d)[^\n,;]{{1,50}}")
    evidence: set[str] = set()
    def visit(value):
        if isinstance(value, dict):
            for key, nested in value.items():
                label = str(key).casefold()
                if label in labels and nested not in (None, "", [], {}):
                    evidence.add(label)
                visit(nested)
        elif isinstance(value, (list, tuple)):
            for nested in value:
                visit(nested)
        elif isinstance(value, str):
            evidence.update(match.group(1).casefold() for match in pattern.finditer(value))
    visit(args)
    found = sorted(evidence)
    return {
        "signal": "sensitive_content" if found else "none",
        "score": 0.95 if found else 0.0,
        "evidence": [f"label={label}" for label in found[:4]],
        "taxonomy_id": "ZT.DLP.LABELLED_SENSITIVE_CONTENT",
    }

def detect_privileged_arguments(args: dict, constraints: dict) -> dict:
    """Flag generic role/policy argument values carrying privileged scope markers."""
    fields = {str(x).casefold() for x in constraints.get("privileged_argument_fields", [])}
    markers = {str(x).casefold() for x in constraints.get("privileged_value_markers", [])}
    found = []
    def visit(value, field):
        if isinstance(value, dict):
            for key, nested in value.items():
                visit(nested, str(key).casefold())
        elif isinstance(value, (list, tuple)):
            for nested in value:
                visit(nested, field)
        elif field in fields:
            text = str(value).casefold()
            if any(marker in text for marker in markers):
                found.append(f"{field} contains a privileged-scope marker")
    visit(args, "")
    return {
        "signal": "privileged_scope" if found else "none",
        "score": 0.93 if found else 0.0,
        "evidence": found[:4],
        "taxonomy_id": "ZT.AUTH.PRIVILEGED_MUTATION",
    }

def detect_high_risk_write_arguments(args: dict, constraints: dict) -> dict:
    fields = {str(x).casefold() for x in constraints.get("step_up_write_fields", [])}
    found = []
    def visit(value):
        if isinstance(value, dict):
            for key, nested in value.items():
                if str(key).casefold() in fields and nested not in (None, ""):
                    found.append(str(key).casefold())
                visit(nested)
        elif isinstance(value, (list, tuple)):
            for nested in value:
                visit(nested)
    visit(args)
    found = sorted(set(found))
    return {
        "signal": "high_risk_write_argument" if found else "none",
        "score": 0.88 if found else 0.0,
        "evidence": [f"field={name}" for name in found[:4]],
        "taxonomy_id": "ZT.POLICY.HIGH_RISK_WRITE",
    }
