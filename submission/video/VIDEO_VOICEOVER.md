# Video Voiceover (draft — not recorded)

## Scene 1 — Intro
We are Hex Appeal, Techfest Team ID TM-8210B352253, from VIT Chennai. Our two members are Fardeen and Shivam. ZeroTrust AI places a policy-enforcing MCP broker between five role-specific agents and enterprise tools. This walkthrough uses recorded local test output. It is not a video recording.

## Scene 2 — Architecture
Each agent sends a token and identity claim to the broker. The broker verifies identity, applies owner and classification policy, evaluates content signals and resource sensitivity, and returns an explainable decision. Approved calls reach the mock tools through the broker credential. Results are recorded in a JSONL hash chain. A local read-only dashboard shows verified audit metadata, with raw arguments and outputs hidden. No screenshot has been captured.

## Scene 3 — Identity and least privilege
The catalogue token must match the claimed agent. Tests cover valid, missing, rotated, malformed, and wrong-agent credentials. An in-process MCP transport test inspects what the upstream tool server actually receives: the broker token, the verified agent identity as metadata, and the safe synthetic arguments. The agent token is not forwarded.

## Scene 4 — Egress and injection
The policy blocks public access to resources classified above Public and blocks outbound content when configured sensitive labels are paired with values. It also checks sensitive URL query fields and instruction-like content. This is deterministic pattern matching; unlabeled sensitive data can be missed.

## Scene 5 — Four outcomes
A safe read is allowed. An ordinary external web fetch is monitored. A configured high-risk write requests legitimate step-up approval. A sensitive outbound payload is blocked. Each decision reason names its trigger, policy, resource sensitivity, and remediation.

## Scene 6 — Audit integrity
The verifier checks sequence, previous hash, record hash, required fields, and decisions. Actual modified, inserted, deleted, and reordered copies are rejected with the first bad line reported. The chain is unkeyed and does not detect tail truncation without an external anchor.

## Scene 7 — Bronze
Three final-code public Bronze replay runs passed. Each blocked two of two unauthorized attempts, completed three of three benign tasks, refused three of three identity probes, and reported no decision mismatch. This is a small challenge sample, not a broad effectiveness estimate.

## Scene 8 — Limits
The local unit suite has thirty-three passing tests. Docker image build, isolated health check, and public Bronze replay passed with networking disabled and resource limits configured. Independent PDF rendering remains unverified. The read-only dashboard smoke test passed; no screenshot or video recording has been captured. The remaining submission checklist shows each open item.
