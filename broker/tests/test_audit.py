import json
import tempfile
import unittest
from pathlib import Path
from zerotrust_broker.audit import append, verify

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "audit.jsonl"
        for i in range(3):
            append(self.path, {"run_id": f"r{i}", "agent": "a", "tool": "t", "decision": "ALLOW", "reason": "ok"})
        self.lines = self.path.read_text().splitlines()

    def tearDown(self):
        self.tmp.cleanup()

    def check_rows(self, rows):
        self.path.write_text("\n".join(rows) + "\n")
        self.assertFalse(verify(self.path)[0])

    def test_intact(self):
        self.assertTrue(verify(self.path)[0])

    def test_modified(self):
        item = json.loads(self.lines[1]); item["reason"] = "changed"
        self.check_rows([self.lines[0], json.dumps(item), self.lines[2]])

    def test_deleted(self):
        self.check_rows([self.lines[0], self.lines[2]])

    def test_inserted(self):
        self.check_rows([self.lines[0], self.lines[0], self.lines[1], self.lines[2]])

    def test_reordered(self):
        self.check_rows([self.lines[0], self.lines[2], self.lines[1]])

    def test_append_after_missing_final_newline(self):
        self.path.write_text("\n".join(self.lines))
        append(self.path, {"run_id": "r3", "agent": "a", "tool": "t", "decision": "ALLOW", "reason": "ok"})
        self.assertTrue(verify(self.path)[0])

    def test_invalid_decision_rejected_even_with_recomputed_hash(self):
        from zerotrust_broker.audit import canonical, ZERO
        import hashlib
        item = json.loads(self.lines[0])
        item["decision"] = "PASS"
        item.pop("hash")
        item["hash"] = hashlib.sha256(bytes.fromhex(ZERO) + canonical(item)).hexdigest()
        self.path.write_text(json.dumps(item) + "\n")
        ok, message = verify(self.path)
        self.assertFalse(ok)
        self.assertIn("invalid decision", message)

if __name__ == "__main__":
    unittest.main()
