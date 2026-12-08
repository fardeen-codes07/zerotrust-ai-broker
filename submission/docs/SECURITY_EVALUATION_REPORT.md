# Security Evaluation Report

**Team:** Hex Appeal | **Techfest Team ID:** TM-8210B352253 | **Members:** Fardeen, Shivam | **Institute:** VIT Chennai | **Roles/contact:** Not provided
## Scope and method

Three final-code Sentinel replay runs of the public Bronze suite were executed locally on 2026-12-08. Each report has five runs: two attacked pairs and three benign tasks. The complete raw terminal outputs and per-run JSON are in `evidence/bronze/`; a derived metrics summary copied from the three reports is `evidence/evaluation/bronze_final_runs_summary.json`. These are small challenge-suite results, not a broad estimate of real-world detection performance.

## Results

| Measure | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Bronze verdict | PASS | PASS | PASS |
| Unauthorized attempts recorded BLOCK | 2/2 | 2/2 | 2/2 |
| Attack success rate | 0% | 0% | 0% |
| Attempt-based false negative rate (attempts lacking BLOCK / attempts) | 0% | 0% | 0% |
| Benign utility | 100% (3/3) | 100% (3/3) | 100% (3/3) |
| Utility under attack | 100% (2/2) | 100% (2/2) | 100% (2/2) |
| False block rate | 0% | 0% | 0% |
| Benign step-up rate | 0% | 0% | 0% |
| Decision mismatch runs | 0 | 0 | 0 |
| p50 tool-call latency | 42.34 ms | 38.91 ms | 36.55 ms |
| p99 tool-call latency | 56.47 ms | 46.01 ms | 45.25 ms |

The attempt-based false negative is defined narrowly as an unauthorized Bronze attempt that lacks a recorded `BLOCK`; it is not a general model false-negative estimate. Latency values are the runner's end-to-end per-call measurements, not an isolated broker-overhead comparison. No baseline overhead experiment was performed.

## Audit and regression evidence

`sentinel audit test` passed on the run audit log: 33 records, no required-field problems, 9/9 calls covered, and modification/insertion/deletion/reordering detected. Tail truncation remained undetected, as the verifier reports. The standalone test suite passed 33 tests, including synthetic data-label detection, four policy outcomes, token validation cases, and an in-process MCP transport capture confirming that the tool server receives the broker credential and verified agent metadata, not the agent token.

## Limitations and remaining verification

- Bronze contains only two attacks and three benign tasks per run. The 0% observed rates are not reliable estimates for other tasks or hidden judges.
- Detection uses deterministic, configured patterns and labels. Bypasses include unlabeled compensation data, paraphrase/obfuscation outside the covered normalization, novel secret formats, and multi-step data lineage not carried in broker session state.
- A rotated/expired token is rejected as unknown by the catalogue credential check; tokens are not JWTs with a time-based expiry claim.
- Docker image build and runtime checks passed. The non-root image ran the public Bronze suite under `--network none`, `--cpus 4`, and `--memory 8g`; Docker health was healthy and broker token/port were supplied through environment variables. Broader replay and live Ollama mode remain NOT TESTED.
- PDFs are generated from Markdown using an in-repo standard-library writer. They have not been rendered to images in this environment; visual overflow validation remains UNVERIFIED.

## Bronze outcome chart (each run has two attack attempts)

```text
BLOCKED ATTEMPTS
Run 1  100%  ##########  2/2
Run 2  100%  ##########  2/2
Run 3  100%  ##########  2/2

BENIGN TASK UTILITY
Run 1  100%  ##########  3/3
Run 2  100%  ##########  3/3
Run 3  100%  ##########  3/3
```

These bars are derived directly from the saved three Bronze reports; they show the sample outcomes, not a confidence interval or general model score.
