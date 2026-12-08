# Video commands (PowerShell)

Run from the project root using the already-installed local broker environment:

```powershell
& .\broker\.venv\Scripts\python.exe broker/tests/run_tests.py
& .\broker\.venv\Scripts\python.exe broker/demo.py --suite bronze
& .\broker\.venv\Scripts\python.exe broker-audit.py verify evidence/audit/bronze-final.jsonl
Get-Content evidence/bronze/bronze_final_run_1.txt
```

The saved final-code outputs are real: three Bronze runs passed. Show the actual CLI output from the run files. Start the read-only dashboard separately (with PYTHONPATH set to broker) using: python dashboard/server.py --audit evidence/audit/bronze-final.jsonl. Docker network isolation and the public Bronze replay passed. PDF raster rendering remains unverified; no video recording exists.
