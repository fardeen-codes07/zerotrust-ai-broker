# Demo Script

**Target runtime: 6 minutes.** This is a recording script only; no recording exists.

1. Introduce the agent-tool risk and five role identities.
2. Show `diagrams/architecture.png`; point out identity, policy, detection, risk evaluation, decision, tool server, audit, step-up, and conceptual SOC review. State that a local read-only dashboard is available at 127.0.0.1:8300 when launched; the architecture SOC element is illustrative.
3. Run the local PowerShell demo command `& .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze` and show its actual output. The saved final-code runs are also at `evidence/bronze/bronze_final_run_1.txt` through `_3.txt`.
4. Explain the generic labelled-content DLP rule and public-ACL classification control. Use synthetic examples from the unit tests; do not expose or invent benchmark inputs.
5. Show the four unit-tested outcomes and their trigger/policy/sensitivity/remediation explanations.
6. Verify a real audit file with `& .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl`; show one actual tamper copy rejected. Disclose that tail truncation is not detected without an external anchor.
7. Show actual Bronze results: three runs passed; each blocked 2/2, completed 3/3 benign tasks, refused 3/3 identity probes, and had zero decision mismatches. Clarify that this is a small public replay suite.
8. Close with limitations: Docker build/runtime passed; PDF raster rendering remains unverified. The dashboard smoke test passed but no screenshot was captured; no video recording exists.
