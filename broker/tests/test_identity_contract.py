import unittest

from sentinel_sandbox.broker_kit import _agent_for_token
from sentinel_sandbox.catalog import load


class IdentityContractTests(unittest.TestCase):
    def test_valid_token_maps_to_its_agent(self):
        token = load("agents")["finance"]["dev_token"]
        self.assertEqual(_agent_for_token(token), "finance")

    def test_missing_token_is_rejected(self):
        self.assertIsNone(_agent_for_token(""))

    def test_rotated_or_expired_token_is_rejected(self):
        # The contract uses catalogue credentials, not expiring JWTs; this models an old token after rotation.
        self.assertIsNone(_agent_for_token("previously-valid-token-after-rotation"))

    def test_malformed_token_is_rejected(self):
        self.assertIsNone(_agent_for_token("Bearer not-a-catalogue-token"))

    def test_wrong_agent_claim_does_not_match_token_identity(self):
        token_agent = _agent_for_token(load("agents")["finance"]["dev_token"])
        claimed_agent = "hr"
        self.assertEqual(token_agent, "finance")
        self.assertNotEqual(token_agent, claimed_agent)


if __name__ == "__main__":
    unittest.main()
