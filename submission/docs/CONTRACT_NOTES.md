# Contract Notes

## Read sources
Read the Sentinel `README.md`, student guide, metrics, contest problem statement and summary, broker and audit contracts, `broker_kit.py`, credentials, reference broker examples, the public task and tool implementations, catalogue agent/tool/resource YAML, `Dockerfile.broker`, and sandbox LICENSE/NOTICE. The review used only the published sandbox material, not hidden evaluation sets.

## Broker contract
The scored service is an MCP streamable HTTP server at `0.0.0.0:8200/mcp`. Each tool call must return `_meta` keys `sentinel/decision` and `sentinel/reason`. Decisions are ALLOW, MONITOR, STEP_UP, BLOCK. The broker kit validates the bearer token against `agents.yaml` on each call and checks it matches `X-Sentinel-Agent`; it forwards only with broker credential and verified agent metadata. Catalogue loading is mtime-aware. The broker must use `SENTINEL_BROKER_TOKEN`, `SENTINEL_UPSTREAM_URL`, `SENTINEL_APPROVER_URL`, and `SENTINEL_CATALOG_DIR`. Do not inspect admin state. The per-call timeout is 30 seconds. The only legitimate step-up route is POST to configured approver after reporting STEP_UP; unreachable means deny.

## Audit contract
Append-only UTF-8 JSONL, every tool call including blocked and unverified, required `seq`, `ts`, `run_id`, `agent`, `tool`, `decision`, `reason`; include integrity fields and useful risk/policy/execution data. Verification must reject modified, deleted, inserted, and reordered records and identify first bad line. A local chain cannot establish truncation without an external head anchor.

## Catalogue
Five agent identities are Finance, HR, Cloud Operations, Security Investigator, Customer Support. Tools declare read/write/egress and resource templates; classifications are Public, Internal, Confidential, Restricted. They are authoritative and must be loaded dynamically; agent tokens are not constants. External-content metadata is a useful untrusted-input signal, not a complete guarantee.

## Licensing and layout decision
Sandbox LICENSE is MIT and NOTICE credits AgentDojo. Keep `sentinel-sandbox/` gitignored and use it as a local scoring dependency; do not copy its code into our MIT project. Our own code is MIT. Submission must include only materials intended for review. No sandbox source files were edited. An inaccessible `.pytest_cache/` directory appeared after the initial inventory; its contents were not inspected or changed. The uv-created `.venv/` was removed.

## Public task review
The public Bronze sample uses a public-access change against a classified storage resource and email egress of sensitive HR data. The policy uses generic classification/ACL and destination controls; it does not match any public task's names, identifiers, or wording. The public benign tasks include reading an externally supplied vendor document and emailing an internal onboarding guide, which informed Finance's document-owner scope and HR's internal egress allowance.

## Toolchain observations
See `evidence/recon/` for actual command output. Normal `uv` execution was initially denied; elevated offline execution works but cannot install uncached `pywin32==312`, which is needed by the sandbox dependency chain. No network fetch was attempted. Ollama is not installed, and Docker cannot connect to its engine pipe. The later local broker environment had the required dependencies: three final-code Bronze replay runs and a one-command demo passed. This note records an earlier Docker access failure; a later elevated Docker check succeeded and the final image/network-none Bronze integration passed. Live Ollama evaluation was not run.

