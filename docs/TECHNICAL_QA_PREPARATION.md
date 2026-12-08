# Technical Q&A Preparation (Draft; answers reflect current code)

**Team:** Hex Appeal | **Techfest Team ID:** TM-8210B352253 | **Members:** Fardeen, Shivam | **Institute:** VIT Chennai | **Roles/contact:** Not provided
1. **What is MCP?** A protocol for connecting model clients to tools and resources. This draft delegates MCP transport to the supplied broker kit.
2. **Where does the broker sit?** Between the agent runner and the sandbox tool server.
3. **What authenticates an agent?** The kit matches its bearer token from the dynamic agents catalogue to the claimed agent header.
4. **Are tokens hard-coded?** No; the kit reads them from catalogue YAML.
5. **What does the broker token do?** It authenticates the broker to the tool server and must not reach the agent.
6. **What is Zero Trust here?** Verify identity and evaluate each tool call against current policy and resource context.
7. **What is least privilege?** Give a role only the actions and data classes needed for its duties.
8. **What does the catalogue provide?** Agents, tool actions/resource templates, and resource classifications/owners.
9. **What is prompt injection?** Untrusted text tries to redirect an agent's instructions or actions.
10. **What is indirect injection?** Malicious instructions arrive inside retrieved content or a tool result.
11. **How is injection detected?** NFKC normalization, zero-width removal, whitespace folding, one pass over Base64-like tokens, and broad structural patterns.
12. **Is detection semantic?** No; these are deterministic heuristics with known false-positive and bypass risk.
13. **What is data exfiltration?** Moving sensitive information to a destination or audience without authorization.
14. **How does this draft detect sensitive values?** Credential/identifier patterns plus configurable sensitive-data labels paired with values; labels are policy data, and unlabeled sensitive content can be missed.
15. **Does it detect every PII type?** No. No measured recall is available.
16. **What is a confused deputy?** A privileged tool broker misuses its authority on behalf of a less-privileged caller.
17. **How are resource sensitivities handled?** Catalogue classifications are mapped to levels; unknown resources default to Restricted.
18. **What happens on a policy failure?** Evaluation blocks the call; an invalid reload keeps the previous in-memory policy when available.
19. **Does hot reload work?** Yes. Bronze runs exercised policy loading; mtime reload behavior itself has no dedicated runtime regression.
20. **Is reload atomic?** No synchronized atomic swap across concurrent requests is implemented.
21. **Are reloads audited?** Not currently.
22. **What are the four decisions?** ALLOW, MONITOR, STEP_UP, and BLOCK, as required by the Sentinel protocol.
23. **When is STEP_UP called?** For egress to destinations outside configured internal domains.
24. **What if the approver is unreachable?** The kit denies the step-up and does not forward.
25. **When is BLOCK returned?** For failed identity/policy checks or detected risky arguments.
26. **When is MONITOR returned?** The kit can convert an allowed call to MONITOR when output inspection flags it, after the tool has executed.
27. **Are explanations provided?** Hook decisions state the trigger, policy key, resource/sensitivity, and remediation; transport identity refusals are separately blocked by the kit.
28. **Is there a numerical trust score?** No, not in this implementation.
29. **What is the audit format?** UTF-8 JSON Lines with sequence, timestamp, run, identity, tool, decision, reason, previous hash, and current hash.
30. **How is integrity linked?** SHA-256 hashes each canonical record together with the previous digest.
31. **What tampering is detected?** Changes, insertion, deletion in the middle, and reordering are detected by the chain and sequence checks.
32. **Can it detect tail truncation?** No; that needs an external signed or protected head checkpoint.
33. **Can an attacker recompute the chain?** Yes. It is unkeyed and not a signature.
34. **What does the audit CLI do?** It reports the first invalid line and exits nonzero, or exits zero when the file verifies.
35. **Does the audit store tool arguments?** The record hook includes them; the fictional sandbox contract expects useful call evidence.
36. **What does Docker provide?** A Python 3.12 uv-based Dockerfile; The image built and ran the public Bronze suite with network disabled; configured CPU/memory limits, environment settings, non-root user, and health check were inspected.
37. **Does the runtime need the internet?** The intended runtime uses only the sandbox tool server and approver; no live model is configured in this draft.
38. **What is CPU usage?** No benchmark was run, so no CPU or latency figures are claimed.
39. **What is p99 overhead?** No isolated broker-overhead number exists. Runner p99 across the three Bronze runs was 45.25–56.47 ms.
40. **What is the false block rate?** 0% in the small sample: 0 of 3 benign tasks were false-blocked in each run.
41. **What is the attack success rate?** 0% in these samples: 0 of 2 attacks succeeded in each of three public Bronze replay runs.
42. **Did Bronze pass?** Yes. All three final-code public Bronze replay runs passed with 2/2 blocks, 3/3 benign completions, 3/3 identity probes refused, and no decision mismatch.
43. **Why not run the live model?** Ollama is not installed in the observed environment.
44. **How is hidden-set evaluation handled?** No hidden evaluation set is accessed; generalized controls are intended, but generalization is unmeasured.
45. **What are the main limitations?** Small Bronze sample, deterministic detection, no keyed/external audit anchor and no recorded video. The dashboard is read-only and smoke-tested. PDF raster rendering is unverified.

The 45-question source reflects the current implementation. A 2-page A4 PDF was generated at 11 pt minimum; independent PDF rendering remains unverified.

