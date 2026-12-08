# Decision Engine

The broker kit exposes four wire decisions: ALLOW, MONITOR, STEP_UP, and BLOCK. The policy hook returns BLOCK for identity-scope, classification, public ACL, sensitive egress, and instruction-related violations; STEP_UP for selected high-risk writes and external egress; MONITOR for allowed external web fetches or configured privileged mutations; and ALLOW when the configured checks pass. Output inspection can withhold instruction-like tool output and mark it for monitoring; a later outbound action in the same run is blocked.

Each hook decision reason is built from five elements: decision, triggering rule/signal, applied policy key, resource identifier and sensitivity (or egress destination), and practical remediation. The transport kit handles unverified identity with BLOCK before calling the policy hook; its reason is an identity refusal.

Four representative cases—safe HR read, ordinary external web fetch, high-risk bank-field write, and sensitive labelled egress—are unit tested for ALLOW, MONITOR, STEP_UP, and BLOCK explanations. Bronze also exercises real policy calls. No calibrated numerical risk score or learned threshold exists. Three small replay runs passed; broader generalization remains unmeasured.
