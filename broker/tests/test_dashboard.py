import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from dashboard.server import safe_record, snapshot
from zerotrust_broker.audit import append


class DashboardTests(unittest.TestCase):
    def test_safe_record_does_not_expose_arguments_outputs_or_signal_values(self):
        record = {
            "seq": 1, "agent": "finance", "tool": "send_email", "decision": "BLOCK",
            "args": {"body": "synthetic salary: 123456"}, "output": "SECRET_VALUE",
            "signals": [{"signal": "sensitive_value", "score": .9, "taxonomy_id": "DLP",
                         "evidence": ["password=do-not-display"]}],
        }
        redacted = safe_record(record)
        rendered = str(redacted)
        self.assertNotIn("123456", rendered)
        self.assertNotIn("SECRET_VALUE", rendered)
        self.assertNotIn("do-not-display", rendered)
        self.assertEqual(redacted["signals"][0]["evidence_count"], 1)

    def test_snapshot_reports_chain_status_and_decision_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            append(path, {"run_id": "synthetic", "agent": "finance", "tool": "read", "decision": "ALLOW", "reason": "ok"})
            result = snapshot(path)
        self.assertTrue(result["verification"]["ok"])
        self.assertEqual(result["counts"]["ALLOW"], 1)
        self.assertEqual(result["events"][0]["decision"], "ALLOW")


if __name__ == "__main__":
    unittest.main()
