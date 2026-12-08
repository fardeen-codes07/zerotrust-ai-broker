# Testing Guide

Run from the project root using the local broker environment:

```powershell
& .\broker\.venv\Scripts\python.exe broker/tests/run_tests.py
& .\broker\.venv\Scripts\python.exe -m compileall -q broker/zerotrust_broker broker/tests broker/serve.py broker/demo.py broker/healthcheck.py broker/clean.py broker-audit.py
& .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze
& .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl
```

The 31 standalone tests cover audit mutation handling, synthetic detection cases, the four policy outcomes, valid/missing/rotated/malformed/wrong-agent identity cases, and an in-process MCP transport capture. The transport test inspects the actual upstream tool-server request headers, MCP metadata, and arguments. Three recorded public Bronze replay runs all passed with 2/2 BLOCK, benign 3/3, identity probes 3/3 refused, and zero decision mismatches. Raw outputs and run JSON are in `evidence/bronze/`.

`sentinel audit test` passed against a full run audit log: 33 records, no field problems, 9/9 runner calls covered; modified, inserted, deleted, and reordered copies were rejected. The standalone verifier also reported the first invalid line for each mutation under `evidence/audit/tamper/`. Tail truncation is not detectable without external anchoring.

Docker image build/start, `--network none`, CPU/memory limits, and environment configuration passed; see `../evidence/docker/`. The image test ran the public Bronze suite locally. Ollama live mode was NOT TESTED. The replay evaluation was Bronze only, not the broader full suite.
