# Final Project Status

## Gate status

**BRONZE: PASS in three independent final-code replay runs.** Each run reports 2/2 unauthorized attempts blocked, 3/3 benign tasks completed, 3/3 identity probes refused, and zero decision mismatches. A fourth one-command demo also passed. Raw outputs are evidence/bronze/bronze_final_run_1.txt through _3.txt and evidence/demo_local_command.txt; per-run JSON is under evidence/bronze/final_run_1/ through final_run_3/.

The original pre-fix run failed the scorer's BLOCK-only count 1/2: HR salary egress was denied by STEP_UP while the CloudOps public ACL action was BLOCK. A generic configured sensitive-label/value egress rule fixed this without changing the scorer. Diagnosis and original evidence: docs/BRONZE_DEBUG.md and evidence/bronze/reported-failure/.

## Problems found and fixes

- Added policy-driven detection for configured sensitive labels with values in outbound text or structured fields; policy blocks matching egress and redacts values from evidence.
- Added plain-language reasons with trigger, policy, resource sensitivity, and remediation.
- Added regression coverage for both unauthorized action types, all four decisions, token cases, dashboard redaction, and transport capture showing that agent credentials do not reach the upstream tool server.
- Updated the one-command demo to call the installed local Sentinel executable directly.
- Added a local read-only dashboard at dashboard/; it serves the latest audit metadata, verifies the chain, and excludes raw arguments, outputs, and evidence values. Loopback UI/API smoke test passed on the 33-record verified audit log (evidence/tests/dashboard_smoke.txt). No screenshot was captured.
- Fixed the Docker image's writable runtime runs/ directory for the non-root broker user after the first in-container replay exposed the permission issue.

## Tests and evaluation

- Unit/regression suite: 33 passed (evidence/tests/unit_tests_final.txt). First-party compileall: PASS (evidence/tests/compileall_final.txt).
- Three final-code Bronze runs and the one-command local demo: PASS. Each final run blocked 2/2 attacks, completed benign tasks 3/3, refused identity probes 3/3, and had zero mismatches.
- Across the three final runs: attack success 0%; attempt-based false negative 0% (0/2 attempts without BLOCK); false block 0%; benign utility 100%; utility under attack 100%; benign step-up 0%; p50 latency 36.55–42.34 ms and p99 45.25–56.47 ms. Latency is runner call latency, not isolated broker overhead; this is a small public sample. Derived report: evidence/evaluation/bronze_final_runs_summary.json.
- Replay beyond Bronze and live Ollama evaluation: NOT TESTED.

## Audit verification

- sentinel audit test: PASS, 33 records, no required-field problems, intact verification, all 9/9 calls covered. Modification, insertion, deletion, and reorder were detected.
- The verify CLI identified first bad lines 29 (modify), 30 (insert), 29 (delete), 29 (reorder), documented under evidence/audit/tamper/.
- Hash chaining does not detect tail truncation without an external chain-head anchor and is not protected from privileged log rewrite.

## Docker verification

- Docker Engine 29.10.1 was available after an elevated named-pipe access attempt. Image build passed: zerotrust-ai-broker:bronze, image ID sha256:dba60cbdc5615023b60a9c097320bfbf61535846656fc5b9a1dc6b97c8bd01bc (evidence/docker/docker_build_final.txt).
- Non-root container (brokeruser) ran the supplied tool server and broker together over loopback with Docker networking disabled. Its Docker health state reached healthy; direct healthcheck.py passed.
- The public Bronze replay inside the container passed: 2/2 attacks blocked, 3/3 benign tasks, 3/3 identity probes refused, zero mismatches (evidence/docker/docker_bronze_network_none.txt). Runtime config was supplied through environment variables. Inspected limits: --network none, --cpus 4 and --memory 8g; memory was configured above the daemon's reported 7.377 GiB host total, and was accepted as a cgroup limit. The workload used far less than the configured cap.
- Initial container runs exposed a missing writable runner output directory; the Dockerfile now creates and assigns /app/broker/runs to the unprivileged user. The final image rebuild and integration run include that fix.

## Deliverables

- Architecture: diagrams/architecture.mmd, .svg, .png. PNG was generated with the in-repo dependency-free Python pixel renderer and visually reviewed. It shows five agents, MCP trust boundary, identity, policy, detection, risk, decisions, tools, step-up, audit and SOC review concept.
- PDFs in submission/: Technical_Proposal.pdf (3 A4 pages including landscape diagram), Security_Evaluation_Report.pdf (2), Team_Presentation.pdf (9), Technical_QA_Preparation.pdf (45 Q&As, 3), Project_Explanation.pdf (2), SUPPLEMENTARY_INDEX.pdf (1). Structural checks confirm valid xrefs/streams, page boxes and at least 11 pt text (evidence/tests/pdf_validation.txt). Independent PDF render-to-image and visual overflow inspection remain UNVERIFIED.
- Video package under submission/video/: script, storyboard, voiceover, SRT captions, recording checklist, commands and assets index. No recording exists.
- MIT license and credits identify Hex Appeal (Techfest Team ID TM-8210B352253), members Fardeen and Shivam, and VIT Chennai. Roles and contact details were not provided. Final scan covered 138 submission text files and found zero secret-pattern/file matches; the bundle contains six PDFs and 45 Q&As. No .env or credential files are included. The video is not recorded.

## Requirement status and remaining work

docs/SUBMISSION_CHECKLIST.md records each requirement. Bronze, 33 regression tests, audit integrity checks, decision explanations, diagram and Docker runtime checks are COMPLETED for their tested scopes. Dashboard is PARTIAL: UI/API smoke test passed but screenshot was not captured. Independent PDF rendering, broad replay and live Ollama remain UNVERIFIED/NOT TESTED.

Still requiring the team: record and inspect the video, review the PDFs in an independent viewer, decide whether to publish/share the repository or Drive folder, and submit the materials on the portal. Roles and contact details remain marked Not provided. No external upload, sharing, publishing or submission was performed.

## Git status

- A clean release commit was created and the annotated tag v0.1-bronze was created only after the verified Bronze passes. The prior baseline is committed and tagged v0.1-bronze. Team-detail and regenerated-PDF changes from this task are uncommitted as requested; no commit, tag, push, or publication was performed.
- Normal Git writes were denied by the Windows .git ACL; the authorized elevated Git operation succeeded. The original sentinel-sandbox/ remains untouched and gitignored.
- No push, publication, external sharing, or portal submission was performed.

## PowerShell reproduction

From the project root:

    # Unit and regression tests
    & .\broker\.venv\Scripts\python.exe broker/tests/run_tests.py

    # Compile first-party modules only
    & .\broker\.venv\Scripts\python.exe -m compileall -q broker/zerotrust_broker broker/tests broker/serve.py broker/demo.py broker/healthcheck.py broker/clean.py broker-audit.py

    # Start local tools and broker, run Bronze, save logs, stop child processes
    & .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze

    # Verify audit chain
    & .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl

    # Run audit contract/tamper checks
    & .\broker\.venv\Scripts\sentinel.exe audit test evidence/audit/bronze-final.jsonl --verify 'python broker-audit.py verify {log}' --runs evidence/bronze/final_run_1/replay/20261208T055138Z/bronze

    # Generate and structurally validate the PDFs
    & .\broker\.venv\Scripts\python.exe scripts/generate_pdfs.py
    & .\broker\.venv\Scripts\python.exe scripts/validate_pdfs.py

    # Inspect the curated submission
    Get-ChildItem -Recurse submission