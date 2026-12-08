# Plan and assumptions

## Layout
`broker/zerotrust_broker/` contains hooks and audit CLI; `broker/policies/` contains editable runtime policy; `docs/` records design/results; `evidence/` stores unedited command output; `submission/` is curated deliverables. The provided sandbox stays pristine and is gitignored.

## Planned modules
- `policy.py`: per-call authorization, classification-aware egress checks, generalized injection indicators.
- `audit.py`: canonical JSONL hash chain and verifier.
- `cli.py`: audit verification entrypoint.
- broker kit: transport, token verification, and legitimate step-up are delegated to the supplied kit.

## Assumptions and risks
- Dynamic agent tokens and tool/resource mappings come from the judging catalogue.
- Local project dependencies require the sandbox uv environment. Elevated offline uv execution was possible, but the required `pywin32==312` wheel is not cached; no network fetch was attempted.
- The hash chain detects edits/reorder/insert/delete but not tail truncation absent a separately protected head checkpoint.
- No model is required for the implemented local heuristics. Their detection performance is unverified.
- Bronze is a disqualification gate. No later scoring/evaluation is valid unless it passes.
