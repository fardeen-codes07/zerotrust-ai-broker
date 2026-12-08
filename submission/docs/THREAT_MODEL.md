# Threat Model

## Assets and boundaries
Agent credentials, broker credential, tool data by classification, outbound destinations, policy files, and audit integrity are assets. Boundaries are agent-to-broker, broker-to-tool server, broker-to-step-up approver, and broker-to-audit storage. Agent prompts and all tool outputs are untrusted.

## Threats and mitigations
- Direct and indirect instruction injection: Unicode normalization and broad instruction/data-transfer heuristics; output inspection withholds matching tool text, and a later egress after a flagged result is blocked. Residual risk: semantic or novel phrasing and encoded formats outside the basic Base64 token check.
- Excess privilege and confused deputy: verified identity, catalogue action/resource checks, agent policy, classification cap, deny-by-default on evaluation failure.
- Public exposure and privilege escalation: public-access arguments are checked against resource classification; configured role/policy argument markers trigger human review. Residual risk includes marker variants outside policy and possible benign escalation.
- Sensitive data egress: generic identifier/credential patterns and destination checks; human review for flagged external destinations. There is no general source-to-egress data lineage. Residual risk: unrecognized encodings, context-dependent sensitivity, and benign false positives.
- Audit alteration: sequence and SHA-256 hash chain. Residual risk: attacker with rewrite access can recompute an unkeyed chain; end truncation is undetectable without external anchoring.
- Policy tampering or malformed update: per-call file change check; invalid policy is denied. Previous policy fallback and reload logging are not implemented.

## OWASP mapping (qualitative)

This maps qualitatively to the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) and [OWASP Agentic AI threats](https://genai.owasp.org/), as referenced by the competition statement. Category names and coverage must be checked against the edition used at submission time.

| Threat in this design | OWASP Top 10 for LLM Applications | OWASP Agentic AI threat area | Control and residual risk |
|---|---|---|---|
| Direct and indirect instruction injection | Prompt Injection | Agent goal hijack / indirect prompt injection | Normalize and screen calls and returned text; semantic variants can bypass the heuristic. |
| Sensitive information leaves through tools | Sensitive Information Disclosure | Data exfiltration / unsafe tool use | Classification, destination, URL query, and value checks; no complete source-to-egress lineage. |
| Agent invokes an excessive or unsafe tool action | Excessive Agency | Tool misuse / privilege escalation | Dynamic identity, per-agent allowlists, owner scope, rate ceiling, and step-up markers; task utility is unmeasured. |
| Malicious tool output reaches the agent | Improper Output Handling | Insecure handling of external content | Heuristic screening can withhold text; other encodings and semantic content remain residual risk. |
| Audit evidence is altered or suppressed | Cross-cutting concern; not a named LLM Top 10 category | Observability / audit integrity (design mapping) | Sequential hash chain; no keyed signature or external anchor, so end truncation and full rehashing remain possible. |

This is a conceptual mapping, not a claim of formal certification. Review the exact category names and coverage against the edition named in the competition before external submission.
