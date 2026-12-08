# Policy Model

Policy is YAML at `broker/policies/policy.yaml`, selected by `BROKER_POLICY_FILE`. Per-call mtime checking means a valid changed file is re-read without restarting. A changed file is parsed and schema-checked before replacing the cached policy; on parse/schema failure the previous in-memory policy is retained. This is not a synchronized atomic update across concurrent requests and reload attempts are not recorded in the audit trail. Catalogue agent/tool/resource files are separately reread by the sandbox kit.

The example gives each role an explicit tool allowlist, actions, read/write resource-owner scopes, internal domains, a maximum resource classification, argument controls, and a per-run call ceiling. Unknown classifications default to Restricted. External web destinations are monitored by default after sensitive-query checks; external email destinations trigger step-up by default. Egress containing high-risk identifier signals or a configured sensitive-content label paired with a value is blocked. Public ACL exposure above Public classification is blocked. Three public Bronze replay runs passed with benign utility 3/3 and no false blocks per run. This is a small suite sample; rate-limit behavior and policy reload latency have no dedicated evaluation.

## Failure mode table

| Stage | Failure | Behavior | Rationale |
|---|---|---|---|
| Identity | Missing, forged, or mismatched token | Fail closed (kit) | No authenticated principal |
| Policy | Invalid/missing policy or evaluation exception | Fail closed | Avoid unreviewed access |
| Detection | Argument/output inspection exception | Kit default fail closed before execution; output withheld if after execution | Preserve confidentiality |
| Audit | Audit append exception | Kit reports hook error to stderr; tool decision may still proceed | Kit contract does not couple logging failure to enforcement; residual integrity risk |
| Upstream | Tool unavailable | Return error, never fabricate execution | Preserve outcome accuracy |
| Step-up | Approver unavailable | Deny | Never forward unapproved action |

## Per-tool failure choice

| Tool category | Policy/detection failure before forward | Inspection failure after execution |
|---|---|---|
| Read | Fail closed and return BLOCK | Withhold result and report MONITOR (kit behavior) |
| Write | Fail closed and return BLOCK | Withhold result and report MONITOR; the write may already have happened |
| Egress | Fail closed and return BLOCK | Withhold result and report MONITOR; the egress may already have happened |

No individual tool overrides the category behavior. Audit record-hook failures are best-effort in the supplied kit and remain a limitation for every tool category.

