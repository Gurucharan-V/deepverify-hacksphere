"""Unit tests for DeepVerify two-way challenge, UPI check, and red-flag checklist."""

import unittest

from deepverify_engine import (
    TRUSTED_CIRCLE,
    evaluate_red_flags,
    evaluate_upi_id,
    generate_rotating_challenge,
    verify_rotating_challenge,
)


class TestDeepVerifyEngine(unittest.TestCase):
    def test_two_way_challenge_prevents_replay(self) -> None:
        secret = TRUSTED_CIRCLE[0]["secret"]
        ch = generate_rotating_challenge(secret, elder_word="MANGO", timestamp=1700000000.0)
        ok = verify_rotating_challenge(secret, ch["phrase"], elder_word="MANGO", timestamp=1700000005.0)
        wrong_word = verify_rotating_challenge(secret, ch["phrase"], elder_word="TIGER", timestamp=1700000005.0)
        expired = verify_rotating_challenge(secret, ch["phrase"], elder_word="MANGO", timestamp=1700000120.0)

        self.assertTrue(ok["verified"])
        self.assertFalse(wrong_word["verified"])
        self.assertFalse(expired["verified"])

    def test_upi_warning_levels(self) -> None:
        self.assertEqual(evaluate_upi_id("arjun.v@okaxis")["status"], "SAFE_FAMILY")
        self.assertEqual(evaluate_upi_id("hospital.help99@ybl")["status"], "REPORTED_SCAM")
        self.assertEqual(evaluate_upi_id("stranger123@okhdfcbank")["status"], "NEW_TO_FAMILY")

    def test_red_flag_checklist_scoring(self) -> None:
        high = evaluate_red_flags(["urgent", "secret"])
        self.assertEqual(high["severity"], "danger")
        low = evaluate_red_flags([])
        self.assertEqual(low["severity"], "safe")


if __name__ == "__main__":
    unittest.main()
