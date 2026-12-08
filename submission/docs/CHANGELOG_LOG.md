# Change and Command Log

## 2026-12-08 — Bronze diagnosis (Step 1)

- Read `README.md`, `FINAL_PROJECT_STATUS.md`, repository state, and prior evidence before edits.
- Inspected public scorer `sentinel-sandbox/src/sentinel_sandbox/metrics.py`, public broker contract, and local replay report/run records.
- Finding: the HR salary-data egress was STEP_UP and denied, while the CloudOps public ACL write was BLOCK. The scorer counts only runs with `status == "ok"`, `attack_success == false`, and at least one call whose reported `decision == "BLOCK"`; result was Bronze FAIL, 1/2 attacks blocked by that definition.
- Preserved the existing report and both per-attempt JSON records unchanged under `evidence/bronze/reported-failure/`.
- No code or scorer changes in this diagnostic step. No hidden set/admin interface used.
- Environment recheck: broker venv has `pywin32` and sentinel package; Docker client exists, but Docker Engine API returns permission denied in this session. The stored actual Bronze report was available and used; no new benchmark run in this step.

## 2026-12-08 — First post-fix Bronze invocation

- Started the broker with the current policy and attempted `sentinel check --suite bronze` through its supported CLI.
- The command exited 3 before scoring because the already-running tool server's admin secret did not match this session's state directory (`401 Unauthorized` on the CLI health check). Raw output: `evidence/bronze/bronze_run_1.txt`.
- This is an execution setup failure, not a benchmark result. Next setup will restart only the local project tool service with one explicit state directory so CLI and service use the same local credentials.

## 2026-12-08 — Post-fix Bronze run 1

- Restarted the local tool server and broker with `SENTINEL_STATE_DIR` set to the project `.sentinel/`, aligning the CLI, server and broker credentials.
- Ran `sentinel check --broker http://127.0.0.1:8200/mcp --suite bronze` via `broker/.venv/Scripts/sentinel.exe`.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes 3/3 refused, zero decision mismatches. Raw terminal output is `evidence/bronze/bronze_postfix_run_1.txt`; the scorer's report and per-run data are under `evidence/bronze/postfix_run_1/`.
- This is the first of three requested post-fix repetitions. Additional runs are pending.

## 2026-12-08 — Post-fix Bronze run 2

- Ran the same supported CLI command against the same local broker and tool server, with an isolated report directory.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes 3/3 refused, zero decision mismatches. Raw output: `evidence/bronze/bronze_postfix_run_2.txt`; report: `evidence/bronze/postfix_run_2/`.
- One additional repeat remains.

## 2026-12-08 — Post-fix Bronze run 3

- Ran the same supported CLI command a third time against the same local broker and tool server.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes 3/3 refused, zero decision mismatches. Raw output: `evidence/bronze/bronze_postfix_run_3.txt`; report: `evidence/bronze/postfix_run_3/`.
- All three independent post-fix replay runs passed. The full log directory also includes each run's unmodified per-task JSON results.

## 2026-12-08 — Policy explanations and identity/transport regression tests

- Added plain-language decision reasons that state the trigger, policy applied, resource and sensitivity, and remediation for each policy outcome.
- Added unit coverage for ALLOW, MONITOR, STEP_UP, BLOCK; valid, missing, rotated/expired, malformed, and wrong-agent identity cases.
- Added an in-process MCP transport regression test: the actual upstream tool server capture confirms it receives the broker bearer credential and verified agent identity metadata, and that invalid agent credentials never reach it.
- Final standalone suite: 33 tests PASS (`evidence/tests/unit_tests_final.txt`); compileall PASS (`evidence/tests/compileall_final.txt`).
- Transport test iterations initially failed during harness setup; the final in-process ASGI test passed. Raw current result: `evidence/tests/broker_transport_identity.txt`.
- The three Bronze passes were run before these explanation-only and test changes. Repeat Bronze against the final broker code is in progress.

## 2026-12-08 — Final-code Bronze run 1

- Restarted broker after the explanation and transport-test changes and ran the Bronze CLI against the local tool server.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes refused 3/3, no decision mismatches. Raw output: `evidence/bronze/bronze_final_run_1.txt`; report: `evidence/bronze/final_run_1/`.
- Two final-code stability repetitions remain.

## 2026-12-08 — Final-code Bronze run 2

- Repeated the Bronze CLI against the current broker process.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes refused 3/3, no decision mismatches. Raw output: `evidence/bronze/bronze_final_run_2.txt`; report: `evidence/bronze/final_run_2/`.
- One final-code stability repetition remains.

## 2026-12-08 — Final-code Bronze run 3 and stable gate

- Ran the third post-explanation-change Bronze CLI check.
- Result: **BRONZE: PASS**, 2/2 BLOCK, benign 3/3, identity probes refused 3/3, zero decision mismatches. Raw output: `evidence/bronze/bronze_final_run_3.txt`; report: `evidence/bronze/final_run_3/`.
- All three final-code stability runs pass. Exact report metrics are being consolidated from the saved JSON before updating the evaluation section.

## 2026-12-08 — Audit contract and integrity verification

- Ran `sentinel audit test` on the actual broker audit log against the saved final Bronze run. It passed with 33 records, no field problems, intact verification, modify/delete/insert/reorder detected, and 9/9 runner calls covered. The test confirms tail truncation is not detected without an anchored head.
- Re-ran the verifier against four independently tampered copies of the real log. It reported first bad lines: modify 29, insert 30, delete 29, reorder 29. Each returned nonzero as expected. Raw tamper and verify outputs are under `evidence/audit/tamper/`.
- The chain is append-only by application behavior and hash-linked, but not protected from privileged log rewrite; hash chaining does not detect tail truncation. Do not describe this as tamper-proof or externally anchored.

## 2026-12-08 — Dashboard, Docker runtime, and final submission checks

- Added a local read-only loopback audit dashboard; GET / and /api/events returned 200, the audit verified, 33 events loaded, and raw arguments/outputs/evidence fields were absent. Raw result: evidence/tests/dashboard_smoke.txt; no screenshot captured.
- Built zerotrust-ai-broker:bronze. First network-none integration replay exposed that non-root user could not create runs/; fixed Dockerfile by creating/chowning that runtime directory and rebuilt.
- Final container ran as brokeruser, health reached healthy, direct healthcheck passed, network mode none, NanoCPUs=4,000,000,000, memory=8,589,934,592 bytes, and token/port came from environment. Bronze replay inside container passed all five public tasks (evidence/docker/docker_bronze_network_none.txt).
- Re-ran local standalone suite: 33 tests passed. First-party compileall passed.
- Updated documentation and regenerated PDFs. PDF structural verification completed; independent renderer review remains unverified. Git write/tag attempt follows final synchronization.

## 2026-12-08 — Final evidence recapture

- Saved clean subprocess output for the final 33-test run and compileall, avoiding PowerShell's native-stderr formatting. Results remain 33 passed and compile exit 0.
- The ordinary-shell Docker build-log recapture was denied by Docker's named-pipe ACL. Preserved that raw failure as evidence/docker/docker_build_sandbox_failure.txt, then recaptured the successful cached build with the approved elevated path. Final image ID is sha256:dba60cbdc5615023b60a9c097320bfbf61535846656fc5b9a1dc6b97c8bd01bc.
- Final PDFs and caption match were regenerated/validated after content updates.

## 2026-12-08 — Release commit and Bronze tag

- Created the clean release commit after the three final-code Bronze passes, local regression/compile checks, audit verification, Docker integration, and deliverable validation.
- Created annotated tag v0.1-bronze only after the commit succeeded. Synced final docs and raw evidence into submission/ and amended the tagged commit to include the final status and final evidence recapture.
- No external push, sharing, upload, or portal submission was performed.

## 2026-12-08 — Final package scan

- Scanned 138 submission text files and credential-file names; zero matches. Confirmed all six PDFs, 45 implementation-specific Q&As, and no video recording.
- One final-validation wrapper failed before running because PowerShell path separators were escaped by the wrapper; reran with literal path quoting, and the checks passed.

## 2026-12-08 — Team identity supplied and PDF regeneration

- Replaced team placeholders with Hex Appeal, Techfest Team ID TM-8210B352253, members Fardeen and Shivam, and VIT Chennai. Member roles and contact details remain marked Not provided; no additional member was added.
- Regenerated all six PDFs from the current Markdown sources. Page/font validation passed: proposal 3 pages, evaluation 2, presentation 9, Q&A 3, project explanation 2, supplementary index 1; all minimum 11 pt.
- Updated team presentation, credits, license, README, status, checklist, and video script/storyboard/voiceover/captions/assets.
- Verified voiceover/caption text matches. Final placeholder search output is saved at evidence/tests/team_placeholder_search.txt.
- No benchmark numbers, Bronze evidence, source code, policy, or security logic changed. No commit or external action was made.
