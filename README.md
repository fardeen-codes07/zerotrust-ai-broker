# ZeroTrust AI Security Broker

## Team

Hex Appeal | Techfest Team ID TM-8210B352253 | Fardeen, Shivam | VIT Chennai. Member roles and contact details were not provided.

Competition package for Techfest 2026-27. The broker uses the supplied Sentinel MCP kit, catalogue-driven least-privilege policy, deterministic content signals, explainable ALLOW / MONITOR / STEP_UP / BLOCK decisions, and a SHA-256 chained JSONL audit log.

## Validation snapshot

**Bronze: PASS in three final-code replay runs**, plus a passing one-command demo and a passing in-container public Bronze replay. Each saved final run blocked 2/2 unauthorized attempts, completed 3/3 benign tasks, refused 3/3 identity probes, and had zero decision mismatches. This is a small public-suite sample, not a broad effectiveness estimate. The baseline project is committed and tagged v0.1-bronze; the current team-detail and regenerated-PDF updates are uncommitted as requested.

The standalone suite passes 33 tests; compileall and audit contract/tamper checks pass. Docker image build and runtime checks pass, including health, --network none, 4 CPUs, 8 GiB configured memory, and environment-based config. A read-only loopback audit dashboard passed a smoke test; no screenshot or video recording exists. PDFs are structurally checked; independent PDF rendering remains unverified.

## Layout and sandbox handling

Implementation is in broker/, design/evaluation docs in docs/, raw evidence in evidence/, and curated deliverables in submission/. The separately supplied sentinel-sandbox/ remains untouched and gitignored; its license and notice remain with it.

## PowerShell commands

Run from the project root:

    # Tests
    & .\broker\.venv\Scripts\python.exe broker/tests/run_tests.py

    # First-party compile check
    & .\broker\.venv\Scripts\python.exe -m compileall -q broker/zerotrust_broker broker/tests broker/serve.py broker/demo.py broker/healthcheck.py broker/clean.py broker-audit.py

    # One-command local deterministic Bronze demo
    & .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze

    # Verify an audit log
    & .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl

    # Start local dashboard (loopback only)
    $env:PYTHONPATH = (Join-Path $PWD 'broker')
    & .\broker\.venv\Scripts\python.exe dashboard/server.py --audit evidence/audit/bronze-final.jsonl

The demo starts local tools and broker, runs the chosen suite, saves logs/results, and stops its child processes. See FINAL_PROJECT_STATUS.md, docs/KNOWN_LIMITATIONS.md, and docs/SUBMISSION_CHECKLIST.md.
## Reproducing Bronze
The Sentinel Sandbox is not included in this repository. Download it from the competition's Sentinel Sandbox link and extract it to ./sentinel-sandbox/ in the repository root. Then run the Bronze command documented above.
