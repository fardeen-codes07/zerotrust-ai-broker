# Audit Design

`broker/zerotrust_broker/audit.py` writes UTF-8 canonical JSONL records with sequential numbers, timestamps, required sandbox fields, previous hash, and SHA-256 hash over the previous digest plus canonical record bytes. `broker-audit verify <file>` validates sequence, linkage, and contents and reports the first invalid line. This detects edits, insertion, deletion in the middle, and reordering. It does not detect a valid-prefix tail truncation and has no external anchor or keyed signature. Do not treat it as resistant to an attacker who can rewrite and recompute the whole chain.

Audit events include arguments and output for the fictional sandbox, plus policy metadata. Production deployments must review sensitive-data retention. Audit I/O failure handling in the supplied broker kit is best-effort; high-assurance fail-closed logging remains a limitation.

The append helper uses a process-local thread lock. Do not point multiple broker processes at one audit file; cross-process file locking is not implemented. It reads the last record to continue the sequence but does not re-verify the full prior chain before appending.
