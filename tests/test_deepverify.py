"""Unit tests for DeepVerify offline rotating challenge & verification."""

import unittest

from deepverify_engine import TRUSTED_CIRCLE, generate_rotating_challenge, verify_rotating_challenge


class TestDeepVerifyEngine(unittest.TestCase):
    def test_totp_generation_and_verification(self) -> None:
        secret = TRUSTED_CIRCLE[0]["secret"]
        ch = generate_rotating_challenge(secret, timestamp=1700000000.0)
        self.assertEqual(len(ch["pin"]), 6)
        self.assertIn("-", ch["phrase"])

        ok_phrase = verify_rotating_challenge(secret, ch["phrase"], timestamp=1700000005.0)
        ok_pin = verify_rotating_challenge(secret, ch["pin"], timestamp=1700000005.0)
        bad = verify_rotating_challenge(secret, "FAKE-CODE-000", timestamp=1700000005.0)

        self.assertTrue(ok_phrase["verified"])
        self.assertTrue(ok_pin["verified"])
        self.assertFalse(bad["verified"])


if __name__ == "__main__":
    unittest.main()
