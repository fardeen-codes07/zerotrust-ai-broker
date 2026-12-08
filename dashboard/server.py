"""Read-only loopback SOC view for broker audit JSONL records."""
from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from zerotrust_broker.audit import verify

ROOT = Path(__file__).resolve().parents[1]
INDEX = Path(__file__).with_name("index.html")


def safe_record(record: dict) -> dict:
    """Return audit metadata only; never expose arguments, outputs, or secret values."""
    signals = []
    for item in record.get("signals", []):
        if isinstance(item, dict):
            signals.append({
                "signal": item.get("signal", "none"),
                "score": item.get("score", 0),
                "taxonomy_id": item.get("taxonomy_id", ""),
                "evidence_count": len(item.get("evidence", [])),
            })
    return {
        key: record.get(key)
        for key in ("seq", "ts", "agent", "tool", "resource", "action", "classification", "decision", "reason", "executed", "approved")
    } | {"signals": signals}


def snapshot(path: Path) -> dict:
    events = []
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for raw in stream.readlines()[-500:]:
                try:
                    record = json.loads(raw)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
                if isinstance(record, dict):
                    events.append(safe_record(record))
    ok, message = verify(path)
    counts = {decision: sum(1 for event in events if event.get("decision") == decision) for decision in ("ALLOW", "MONITOR", "STEP_UP", "BLOCK")}
    return {"audit_file": path.name, "verification": {"ok": ok, "message": message}, "counts": counts, "events": list(reversed(events))}


def handler_for(path: Path):
    class Handler(BaseHTTPRequestHandler):
        def _respond(self, status: int, payload: bytes, content_type: str):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            route = urlsplit(self.path).path
            if route == "/":
                self._respond(200, INDEX.read_bytes(), "text/html; charset=utf-8")
            elif route == "/api/events":
                body = json.dumps(snapshot(path), ensure_ascii=False).encode("utf-8")
                self._respond(200, body, "application/json; charset=utf-8")
            else:
                self._respond(404, b"Not found", "text/plain; charset=utf-8")

        def log_message(self, format, *args):
            return

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", type=Path, default=Path(os.getenv("BROKER_AUDIT_PATH", "evidence/audit/demo-audit.jsonl")))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8300)
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("SOC dashboard binds to loopback only")
    audit_path = args.audit if args.audit.is_absolute() else ROOT / args.audit
    server = ThreadingHTTPServer((args.host, args.port), handler_for(audit_path))
    print(f"Read-only SOC dashboard: http://{args.host}:{args.port}/ (audit: {audit_path.name})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
