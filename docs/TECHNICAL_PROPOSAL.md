# Technical Proposal

**Team:** Hex Appeal | **Techfest Team ID:** TM-8210B352253 | **Members:** Fardeen, Shivam | **Institute:** VIT Chennai | **Roles/contact:** Not provided
## Problem and threat model

Autonomous agents can invoke high-impact enterprise tools while processing untrusted prompts and retrieved content. Direct and indirect injection, confused-deputy behavior, excess privilege, sensitive-data egress, and audit tampering are in scope. Five role-specific agents are separated by a catalogue-backed MCP broker. The public-access ACL case and labelled-sensitive-content egress regression pass in the three Bronze replay runs; the broader threat model and residual risks are in `THREAT_MODEL.md`.

## Least privilege and architecture

The supplied broker kit validates catalogue credentials and proxies MCP calls. YAML policies set role actions, resource-owner allowances, internal destinations, classification ceilings, public ACL controls, sensitive query fields, and configured sensitive-content labels. Unknown resources default to Restricted.

```text
Five agents -> MCP proxy -> identity check -> policy + detection -> decision
                                                   | ALLOW / MONITOR / STEP_UP / BLOCK
                                                   v
                                            company tool server
                                                   |
                                            hash-chained audit -> SOC review
```

The policy blocks disallowed tool/action/resource scope, public ACL exposure above Public classification, and egress containing configured sensitive values. External destinations may be monitored or stepped up. Human approval remains a legitimate review boundary; a denied step-up does not count as a Bronze BLOCK.

## Detection and decisions

Deterministic detection normalizes Unicode, strips zero-width characters, folds whitespace, decodes Base64-like tokens, and checks instruction-override, high-risk identifier, configured sensitive-label/value, public-access, sensitive URL query, and privileged mutation patterns. Reasons state trigger, applied policy, resource sensitivity, and remediation. No trained local classifier or calibrated numeric trust score is implemented.

## Audit and novelty

JSONL records use a sequential SHA-256 chain and a CLI that checks required fields, modifications, insertion, deletion, and reordering. `sentinel audit test` passed with 33 records and 9/9 runner-call coverage. The unkeyed chain has no external anchor and cannot detect tail truncation. The design's contribution is combining catalogue identity, resource sensitivity, untrusted-output signals, and explainable decisions at an inline MCP boundary; no broad effectiveness claim is implied.

## Validation status

Three final-code Bronze replay runs passed. Thirty-three standalone tests and compileall passed. Docker image and isolated Bronze replay verification passed. Independent PDF raster rendering remains unverified. PDF source and page/font structure validation are documented separately; visual page rendering remains unverified.
