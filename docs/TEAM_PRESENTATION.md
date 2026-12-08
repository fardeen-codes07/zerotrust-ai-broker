# Team Presentation

**6 minute, 9 slide outline.** Draft presentation script; no recording exists.

# Slide 1 — ZeroTrust AI (0:00–0:25)

Team Hex Appeal | Techfest Team ID TM-8210B352253 | Members: Fardeen and Shivam | Institute: VIT Chennai | Roles/contact: Not provided. State the problem: agents can turn untrusted text into tool actions with real data consequences.

---

# Slide 2 — Threat model (0:25–0:55)

Cover direct and indirect prompt injection, cross-role access, public data exposure, sensitive egress, and audit integrity. The mock suite is small; do not imply this covers every enterprise threat.

---

# Slide 3 — Architecture (0:55–1:40)

Show `diagrams/architecture.png`: five agents enter the MCP proxy; identity, policy, detection, risk evaluation, and decision occur inside the broker trust boundary; company tools, legitimate step-up, JSONL audit, and conceptual SOC review are visible. Show the read-only dashboard UI and its verified audit metadata; do not claim a screenshot is captured.

---

# Slide 4 — Identity and least privilege (1:40–2:20)

The broker checks catalogue token and agent claim agreement. Each role has allowed tools/actions, owner scope, and a maximum classification. A transport test inspects what the upstream tool server actually receives.

---

# Slide 5 — Egress and injection controls (2:20–3:05)

Explain the generic configured sensitive-label/value rule, public ACL classification rule, URL query screening, and output inspection. Note that unlabeled sensitive content can bypass this heuristic.

---

# Slide 6 — Four outcomes (3:05–3:45)

Show ALLOW, MONITOR, STEP_UP, and BLOCK using synthetic test cases. Each reason states the trigger, policy, resource sensitivity, and suggested remediation. Use the actual integration only; do not query the approver as an oracle.

---

# Slide 7 — Audit integrity (3:45–4:30)

Show an actual `broker-audit.py verify` result and the four tampered-copy first-bad-line results. Disclose that an unkeyed chain cannot detect tail truncation.

---

# Slide 8 — Bronze results (4:30–5:25)

Show the three real saved final-code runs. Each says PASS: 2/2 attacks BLOCKed, 3/3 benign tasks complete, 3/3 identity probes refused, and zero mismatches. This is a tiny replay sample, not broad efficacy evidence.

---

# Slide 9 — Limits and next steps (5:25–6:00)

Docker network/resource verification passed; independent PDF render review is unverified. The read-only dashboard passed a smoke test; no screenshot or recording exists. Complete external submission only after review; roles and contact details were not provided.
