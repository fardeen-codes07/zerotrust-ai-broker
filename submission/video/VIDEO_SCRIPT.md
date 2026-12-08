# Video Script

## Scene plan (about 6 minutes; script only, no recording exists)

| Time | Scene | On-screen source | Narration / guardrails |
|---|---|---|---|
| 0:00–0:30 | Intro | `submission/TEAM_PRESENTATION.pdf` slide 1 | Introduce Hex Appeal, Techfest Team ID TM-8210B352253, members Fardeen and Shivam from VIT Chennai; then introduce the risk of agent tool access. Roles/contact details were not provided. |
| 0:30–1:10 | Architecture | `diagrams/architecture.png` | Explain trust boundary, identity, policy, detection, risk evaluation, decisions, tools, audit, and read-only local audit dashboard (no screenshot captured). |
| 1:10–2:00 | Identity and least privilege | broker policy and transport test | Show valid and invalid identity tests. Explain that upstream receives the broker credential and agent ID metadata, not the agent token. |
| 2:00–2:50 | Injection and egress | policy and detector tests | Show generic public ACL and labelled-sensitive-content rules. Disclose unlabeled data gaps. |
| 2:50–3:35 | Four outcomes | `evidence/tests/unit_tests_final.txt` | Show synthetic ALLOW, MONITOR, STEP_UP, BLOCK cases and the actual explanations. |
| 3:35–4:20 | Audit integrity | `evidence/audit/tamper/` | Verify real log and show first bad line for modified, inserted, deleted, reordered copies. Disclose tail truncation limitation. |
| 4:20–5:20 | Real Bronze output | `evidence/bronze/bronze_final_run_1.txt` through `_3.txt` | Show all three final-code PASS outputs. Each reports 2/2 BLOCK, 3/3 benign, 3/3 identity probes refused, zero mismatches. Call it a small public suite. |
| 5:20–6:00 | Limits and close | Final status and checklist | Docker build/runtime passed; independent PDF rendering remains unverified; dashboard smoke test passed, screenshot and recording not captured. List next actions. |

## Storyboard and production

Use the existing `VIDEO_STORYBOARD.md`, `VIDEO_VOICEOVER.md`, `VIDEO_CAPTIONS.srt`, and `VIDEO_RECORDING_CHECKLIST.md`. Capture only actual UI/terminal content. The read-only dashboard can be shown live. Do not represent a screenshot or recording as present until actually captured. Team identity is supplied in this package. Roles and contact details were not provided; do not invent them.
