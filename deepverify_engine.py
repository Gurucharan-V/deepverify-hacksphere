"""
DeepVerify - Offline Rotating Challenge (TOTP) & Trusted Circle Security Engine.

Provides cryptographic HMAC-SHA256 time-based rotating challenge codes
that work offline without fragile AI deepfake audio/video classifiers,
plus Scam Rehearsal scenarios and Trusted Circle Panic Alert dispatch.
"""

from __future__ import annotations

import hashlib
import hmac
import struct
import time
from typing import Any

WORD_BANK_A = [
    "SILVER", "AMBER", "CEDAR", "CORAL", "GRANITE", "LOTUS", "ORBIT", "PRISM",
    "RIVER", "SOLAR", "TIMBER", "VELVET", "ALPINE", "BRONZE", "COBALT", "EMBER",
]
WORD_BANK_B = [
    "FALCON", "BRIDGE", "HARBOR", "MEADOW", "BEACON", "CANYON", "GARDEN", "SUMMIT",
    "LANTERN", "COMPASS", "ANCHOR", "VALLEY", "SPARK", "SHIELD", "HORIZON", "PEBBLE",
]

TRUSTED_CIRCLE = [
    {"id": "tc-1", "name": "Gurucharan V", "relation": "Son / Primary Admin", "secret": "atom-guru-9482", "phone": "+91-98XXX-XX101"},
    {"id": "tc-2", "name": "Dhruv Joshi R", "relation": "Brother / Co-Guardian", "secret": "atom-dhruv-3719", "phone": "+91-98XXX-XX204"},
    {"id": "tc-3", "name": "Gokul Karthik S", "relation": "Trusted Family Friend", "secret": "atom-gokul-6150", "phone": "+91-98XXX-XX309"},
]

REHEARSAL_SCENARIOS = [
    {
        "id": "sc-1",
        "title": "Urgent Hospital Transfer (Cloned Voice)",
        "caller_claim": "\"Appa, I had a minor bike accident. My phone is dying—send Rs. 25,000 to this UPI right now!\"",
        "red_flags": ["Artificial urgency", "Unknown UPI ID", "Refusal to speak the Rotating Challenge phrase"],
        "correct_action": "Ask for the 30-second Rotating Challenge phrase or tap the 1-Tap Panic Button.",
    },
    {
        "id": "sc-2",
        "title": "Fake Bank KYC Suspension Call",
        "caller_claim": "\"Your account will be frozen in 10 minutes. Share your OTP to verify identity.\"",
        "red_flags": ["Threat of immediate freeze", "OTP solicitation", "Caller ID spoofing"],
        "correct_action": "Hang up immediately and verify via Trusted Circle Alert.",
    },
    {
        "id": "sc-3",
        "title": "AI Video Call from Relative Abroad",
        "caller_claim": "Slightly laggy video showing a relative asking for emergency flight money.",
        "red_flags": ["Lip-sync artifacts", "Background audio mismatch", "Bypassing family protocol"],
        "correct_action": "Trigger Rotating Challenge check—an AI clone cannot know the offline TOTP phrase.",
    },
]


def generate_rotating_challenge(secret: str, step_seconds: int = 30, timestamp: float | None = None) -> dict[str, Any]:
    """Generate an offline HMAC-SHA256 rotating code + human-readable challenge phrase."""
    now = time.time() if timestamp is None else timestamp
    counter = int(now // step_seconds)
    remaining = step_seconds - int(now % step_seconds)

    msg = struct.pack(">Q", counter)
    digest = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    pin = f"{code_int % 1000000:06d}"

    w1 = WORD_BANK_A[digest[0] % len(WORD_BANK_A)]
    w2 = WORD_BANK_B[digest[1] % len(WORD_BANK_B)]
    phrase = f"{w1}-{w2}-{pin[:3]}"

    return {
        "pin": pin,
        "phrase": phrase,
        "expires_in": remaining,
        "step_seconds": step_seconds,
        "counter": counter,
    }


def verify_rotating_challenge(secret: str, candidate: str, step_seconds: int = 30, timestamp: float | None = None) -> dict[str, Any]:
    """Verify candidate PIN or phrase within +/- 1 time window for clock drift tolerance."""
    now = time.time() if timestamp is None else timestamp
    normalized = candidate.strip().upper()
    for delta in (0, -step_seconds, step_seconds):
        expected = generate_rotating_challenge(secret, step_seconds=step_seconds, timestamp=now + delta)
        if normalized in (expected["pin"], expected["phrase"]):
            return {"verified": True, "matched_phrase": expected["phrase"], "matched_pin": expected["pin"]}
    return {"verified": False, "reason": "Challenge mismatch — potential impersonation or deepfake attempt."}
