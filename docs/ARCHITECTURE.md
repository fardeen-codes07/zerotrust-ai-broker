# Architecture

```mermaid
flowchart LR
  subgraph Agents[Five untrusted role agents]
    Finance[Finance] --> Proxy
    HR[HR] --> Proxy
    CloudOps[Cloud Operations] --> Proxy
    SecInv[Security Investigator] --> Proxy
    Support[Customer Support] --> Proxy
  end
  subgraph Broker[Trust boundary: MCP security broker]
    Proxy[Streamable HTTP MCP proxy] --> Identity[Catalogue token and claim verification]
    Identity --> Policy[Least-privilege policy]
    Policy --> Detection[Argument and output detection]
    Detection --> Risk[Risk evaluation: signals plus sensitivity]
    Risk --> Decision[Explainable decision engine]
    Decision --> Outcomes[ALLOW / MONITOR / STEP_UP / BLOCK]
    Decision --> Audit[Append-only JSONL hash chain]
  end
  Outcomes -->|permitted calls; broker credential| Tools[Acme mock company tools]
  Tools -->|untrusted output| Detection
  Outcomes -->|STEP_UP only| Approver[Legitimate sandbox approver]
  Audit --> SOC[Conceptual SOC dashboard / audit review]
```

The broker kit verifies that a catalogue bearer token agrees with the claimed agent. The policy hook applies action, owner, classification, ACL, egress, and content rules. The detector produces signals; the policy combines those signals with resource sensitivity and returns a decision reason including trigger, policy, resource, and remediation. Permitted calls use the broker credential upstream; verified identity is passed as MCP metadata.

A local read-only SOC audit dashboard is implemented in `dashboard/`; it reads the audit JSONL, verifies the chain, and redacts arguments, outputs, and signal evidence values. The UI/API smoke test passed against 33 records. No screenshot was captured. The diagram dashboard node remains conceptual SOC monitoring. See `../diagrams/architecture.mmd`, `.svg`, and `.png`.
