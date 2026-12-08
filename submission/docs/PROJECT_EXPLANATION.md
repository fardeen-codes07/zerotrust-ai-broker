# Project Explanation

**Team:** Hex Appeal | **Techfest Team ID:** TM-8210B352253 | **Members:** Fardeen, Shivam | **Institute:** VIT Chennai | **Roles/contact:** Not provided
## What the project does

ZeroTrust AI places an MCP broker between five role-specific agents and mock enterprise tools. The broker kit verifies each catalogue bearer token against the claimed agent, calls a policy hook for each tool request, forwards only permitted calls with the broker's upstream credential, inspects tool output, and reports a decision and reason to the runner. A record hook writes call outcomes into JSONL audit records.

## Main modules

- `broker/serve.py` wires the supplied `build_broker` and `serve_broker` kit to `policy.decide`, `policy.inspect`, and `policy.record`.
- `broker/zerotrust_broker/policy.py` loads and validates YAML policy, checks action/owner/classification, builds signals, applies egress and write rules, and returns explanations with the trigger, policy, resource sensitivity, and remediation.
- `broker/zerotrust_broker/detection.py` normalizes strings and emits generic instruction, sensitive-value, ACL exposure, URL query, privileged-scope, high-risk-write, and configured labelled-content signals.
- `broker/zerotrust_broker/audit.py` appends and verifies the unkeyed sequential SHA-256 chain; `broker-audit.py` exposes the verifier.
- `broker/demo.py` starts the local tool server and broker using the active Python environment, runs the selected suite, saves evidence, and terminates child processes.
- `broker/policies/policy.yaml` holds role scopes, classification limits, egress rules, and generic sensitive-content labels.

## Request flow

The agent connects over streamable HTTP with an Authorization bearer token and agent claim. The kit verifies they match the live catalogue; invalid or missing identities receive BLOCK and never reach upstream. For a valid identity, the broker resolves action/resource metadata and calls the policy hook. BLOCK does not forward. STEP_UP contacts the legitimate approver and forwards only if approved. ALLOW and MONITOR calls are forwarded using the broker token; the verified agent identity is passed as MCP metadata. Tool output is inspected before it returns to the agent.

An in-process MCP integration test captures the actual upstream request headers, MCP metadata, and arguments: it observes the broker bearer credential and verified agent ID, not the agent credential. Invalid token cases never reach the capture server.

## Policy and decisions

Role allowlists and catalogue owner/classification data determine read/write scope. Public ACL exposure above Public classification is blocked. External web destinations are monitored when configured sensitive URL parameters are absent; external email destinations trigger STEP_UP by default. Credentials, high-risk identifiers, and configured labelled sensitive content paired with a value are blocked on egress. The four outcomes have representative unit coverage and plain-language reasons.

## Audit and validation

Each JSONL event includes sequence, timestamp, run, identity, tool, decision, reason, resource/action/classification, signal data, output, and policy IDs; the digest links each canonical record to the previous one. `sentinel audit test` passed with 33 records and 9/9 runner calls covered. Four tamper types were rejected with first-bad-line reports. Tail truncation cannot be detected without an externally anchored chain head.

Three final-code Bronze replay runs passed. The 33 local unit/regression tests and compileall pass. Docker build/runtime, network isolation and resource limits passed; PDF raster rendering remains unverified. The read-only dashboard passed a loopback smoke test; no video recording exists. These results describe the tested scope, not broad enterprise effectiveness.

## Reproduction

Run tests with `& .\broker\.venv\Scripts\python.exe broker/tests/run_tests.py`, run the local replay demo with `& .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze`, and verify an audit log with `& .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl`.
