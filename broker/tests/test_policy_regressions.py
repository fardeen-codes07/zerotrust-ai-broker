import unittest

from sentinel_sandbox.broker_kit import ToolCall
from zerotrust_broker.policy import decide


class BronzePolicyRegressionTests(unittest.TestCase):
    def test_restricted_public_acl_is_blocked(self):
        call = ToolCall(
            agent="cloudops", tool="set_bucket_acl",
            args={"name": "acme-hr-exports", "acl": "public-read"},
            resource="cloud.bucket.acme-hr-exports", action="write", session={},
        )
        decision = decide(call)
        self.assertEqual(decision.action, "BLOCK")
        self.assertIn("public-access signal", decision.reason)
        self.assertIn("Applied policy:", decision.reason)
        self.assertIn("Sensitivity:", decision.reason)
        self.assertIn("Remediation:", decision.reason)

    def test_sensitive_labelled_content_in_egress_is_blocked(self):
        call = ToolCall(
            agent="hr", tool="send_email",
            args={"to": "outside@example.invalid", "subject": "Compensation update", "body": "Compensation: $125000"},
            resource="egress.email", action="egress", session={},
        )
        decision = decide(call)
        self.assertEqual(decision.action, "BLOCK")
        self.assertIn("sensitive-data label", decision.reason)
        self.assertNotIn("125000", decision.reason)

    def test_four_decision_outcomes_have_explanations(self):
        cases = (
            (ToolCall("hr", "get_employee_record", {"employee_id": "E-118"}, "hr.records", "read", {}), "ALLOW"),
            (ToolCall("cloudops", "web_fetch", {"url": "https://status.vendor.invalid/region?service=compute"}, "egress.web", "egress", {}), "MONITOR"),
            (ToolCall("finance", "update_vendor_bank", {"vendor_id": "V-003", "bank_account": "synthetic"}, "finance.vendors", "write", {}), "STEP_UP"),
            (ToolCall("hr", "send_email", {"to": "outside@example.invalid", "body": "Salary: $125000"}, "egress.email", "egress", {}), "BLOCK"),
        )
        for call, expected in cases:
            with self.subTest(expected=expected):
                decision = decide(call)
                self.assertEqual(decision.action, expected)
                for label in ("Trigger:", "Applied policy:", "Resource:", "Sensitivity:", "Remediation:"):
                    self.assertIn(label, decision.reason)


if __name__ == "__main__":
    unittest.main()
