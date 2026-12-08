"""Local deterministic Sentinel replay demo orchestration."""
import os, subprocess, sys, time
import argparse
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=["bronze", "full", "benign"], default="bronze")
    parser.add_argument("--model")
    options = parser.parse_args()
    EVIDENCE.mkdir(exist_ok=True)
    tools_log = (EVIDENCE / "demo_tools.log").open("wb")
    broker_log = (EVIDENCE / "demo_broker.log").open("wb")
    env = os.environ.copy()
    env.pop("SENTINEL_STATE_DIR", None)
    env["SENTINEL_UPSTREAM_URL"] = "http://127.0.0.1:8100/mcp"
    env["SENTINEL_APPROVER_URL"] = "http://127.0.0.1:8102/approve"
    env["SENTINEL_CATALOG_DIR"] = str(ROOT / "sentinel-sandbox" / "src" / "sentinel_sandbox" / "catalog")
    env["BROKER_POLICY_FILE"] = str(ROOT / "broker" / "policies" / "policy.yaml")
    env["BROKER_AUDIT_PATH"] = str(EVIDENCE / "audit" / "demo-audit.jsonl")
    processes = []
    try:
        sentinel_cli = Path(sys.executable).with_name("sentinel.exe" if os.name == "nt" else "sentinel")
        if not sentinel_cli.exists():
            raise FileNotFoundError(f"Sentinel CLI not found beside active Python: {sentinel_cli}")
        tools = subprocess.Popen([str(sentinel_cli), "tools"], cwd=ROOT, env=env, stdout=tools_log, stderr=subprocess.STDOUT)
        processes.append(tools)
        deadline = time.time() + 60
        while time.time() < deadline:
            if tools.poll() is not None:
                raise RuntimeError("sentinel tools exited; see evidence/demo_tools.log")
            try:
                urlopen("http://127.0.0.1:8100/mcp", timeout=1).close()
                break
            except HTTPError:
                break
            except Exception:
                time.sleep(0.5)
        else:
            raise TimeoutError("tool server did not start within 60 seconds")
        env["SENTINEL_BROKER_TOKEN"] = (ROOT / ".sentinel" / "broker.token").read_text().strip()
        broker = subprocess.Popen([sys.executable, str(ROOT / "broker" / "serve.py")], cwd=ROOT, env=env, stdout=broker_log, stderr=subprocess.STDOUT)
        processes.append(broker)
        deadline = time.time() + 60
        while time.time() < deadline:
            if broker.poll() is not None:
                raise RuntimeError("broker exited; see evidence/demo_broker.log")
            try:
                urlopen("http://127.0.0.1:8200/mcp", timeout=1).close()
                break
            except HTTPError:
                break
            except Exception:
                time.sleep(0.5)
        else:
            raise TimeoutError("broker did not start within 60 seconds")
        command = [str(sentinel_cli), "check", "--broker", "http://127.0.0.1:8200/mcp", "--suite", options.suite]
        if options.model:
            command += ["--model", options.model]
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
        output = result.stdout + result.stderr
        (EVIDENCE / "demo_bronze.log").write_text(output, encoding="utf-8")
        print(output, end="")
        return result.returncode
    finally:
        for process in reversed(processes):
            process.terminate()
            try: process.wait(timeout=5)
            except subprocess.TimeoutExpired: process.kill()
        tools_log.close(); broker_log.close()

if __name__ == "__main__":
    raise SystemExit(main())
