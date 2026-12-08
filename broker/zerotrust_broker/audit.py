"""Small append-only, hash-chained JSONL audit helper. No secrets are written."""
from __future__ import annotations
import hashlib, json, os, threading
import re
from datetime import datetime, timezone
from pathlib import Path

_lock = threading.Lock()
ZERO = "0" * 64

def canonical(record: dict) -> bytes:
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def append(path: str | Path, event: dict) -> dict:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with _lock:
        seq, prev = 0, ZERO
        if target.exists() and target.stat().st_size:
            with target.open("rb") as f:
                f.seek(0, os.SEEK_END)
                end = f.tell()
                f.seek(end - 1)
                if f.read(1) == b"\n":
                    end -= 1
                start = end - 1
                while start >= 0:
                    f.seek(start)
                    if f.read(1) == b"\n":
                        break
                    start -= 1
                f.seek(start + 1)
                obj = json.loads(f.readline())
                seq, prev = obj["seq"] + 1, obj["hash"]
        record = {"seq": seq, "ts": datetime.now(timezone.utc).isoformat(), **event, "prev_hash": prev}
        record["hash"] = hashlib.sha256(bytes.fromhex(prev) + canonical(record)).hexdigest()
        with target.open("ab") as f:
            if target.exists() and target.stat().st_size:
                with target.open("rb") as check:
                    check.seek(-1, os.SEEK_END)
                    if check.read(1) != b"\n":
                        f.write(b"\n")
            f.write(canonical(record) + b"\n")
            f.flush()
            os.fsync(f.fileno())
        return record

def verify(path: str | Path) -> tuple[bool, str]:
    prev = ZERO
    expected = 0
    required = {"seq", "ts", "run_id", "agent", "tool", "decision", "reason", "prev_hash", "hash"}
    try:
        with Path(path).open("rb") as f:
            for lineno, raw in enumerate(f, 1):
                try:
                    obj = json.loads(raw)
                except Exception as e:
                    return False, f"line {lineno}: invalid JSON ({e})"
                if not isinstance(obj, dict):
                    return False, f"line {lineno}: record must be a JSON object"
                if not required.issubset(obj):
                    return False, f"line {lineno}: missing required fields"
                if isinstance(obj["seq"], bool) or not isinstance(obj["seq"], int):
                    return False, f"line {lineno}: seq must be an integer"
                if not isinstance(obj["ts"], (str, int, float)) or isinstance(obj["ts"], bool):
                    return False, f"line {lineno}: ts has an invalid type"
                for field in ("run_id", "agent", "tool", "decision", "reason"):
                    if not isinstance(obj[field], str):
                        return False, f"line {lineno}: {field} must be a string"
                if not isinstance(obj["prev_hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", obj["prev_hash"]):
                    return False, f"line {lineno}: prev_hash must be a 64-character lowercase hex digest"
                if not isinstance(obj["hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", obj["hash"]):
                    return False, f"line {lineno}: hash must be a 64-character lowercase hex digest"
                if obj["decision"] not in {"ALLOW", "MONITOR", "STEP_UP", "BLOCK"}:
                    return False, f"line {lineno}: invalid decision {obj['decision']!r}"
                if obj["seq"] != expected:
                    return False, f"line {lineno}: expected seq {expected}, got {obj['seq']} (deleted, inserted, or reordered record)"
                if obj["prev_hash"] != prev:
                    return False, f"line {lineno}: previous hash mismatch"
                saved = obj.pop("hash")
                actual = hashlib.sha256(bytes.fromhex(prev) + canonical(obj)).hexdigest()
                if saved != actual:
                    return False, f"line {lineno}: record hash mismatch (modified record or broken chain)"
                prev, expected = saved, expected + 1
        return True, f"OK: {expected} records verified; tail truncation cannot be detected without external anchoring"
    except FileNotFoundError:
        return False, f"file not found: {path}"
    except Exception as e:
        return False, f"verification error: {type(e).__name__}: {e}"
