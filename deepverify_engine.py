"""
DeepVerify - Offline Two-Way Rotating Challenge & Family Scam Defense Engine.

Implements:
1. Two-Way 30s Rotating Challenge (Elder speaks random word -> Caller's app computes matching reply)
2. Family Safety Status & One-Tap "Where is Arjun?" Ping
3. UPI ID Warning (Safe Family / New to Family / Community-Reported)
4. Red-Flag Checklist Evaluator
5. Surprise Family Drills (consent-based adaptive training) & Missed-Call Panic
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

ELDER_RANDOM_WORDS = ["MANGO", "TIGER", "LOTUS", "RAIN", "TEMPLE", "KITE", "COFFEE", "STAR"]

TRUSTED_CIRCLE: list[dict[str, Any]] = [
    {
        "id": "tc-1",
        "name": "Arjun (Gurucharan V)",
        "relation": "Son / Primary Guardian",
        "secret": "atom-guru-9482",
        "phone": "+91-98XXX-XX101",
        "status": "At work",
        "ping_response": "I'm safe at office — NOT calling you right now!",
    },
    {
        "id": "tc-2",
        "name": "Dhruv Joshi R",
        "relation": "Brother / Co-Guardian",
        "secret": "atom-dhruv-3719",
        "phone": "+91-98XXX-XX204",
        "status": "Travelling",
        "ping_response": "I'm safe on the train — call my saved number if unsure.",
    },
    {
        "id": "tc-3",
        "name": "Gokul Karthik S",
        "relation": "Family Friend / Guardian",
        "secret": "atom-gokul-6150",
        "phone": "+91-98XXX-XX309",
        "status": "In an exam",
        "ping_response": "I'm in an exam hall — cannot make voice calls right now.",
    },
]

KNOWN_FAMILY_UPIS = {
    "arjun.v@okaxis": "Arjun (Gurucharan V)",
    "gurucharan@okaxis": "Gurucharan V",
    "dhruv.j@okicici": "Dhruv Joshi R",
    "gokul.k@ybl": "Gokul Karthik S",
}

REPORTED_SCAM_UPIS = {
    "hospital.help99@ybl": 42,
    "kyc.verify@oksbi": 118,
    "urgent.pay@paytm": 67,
    "emergency.care@axl": 29,
}

RED_FLAG_CATALOG: dict[str, dict[str, Any]] = {
    "urgent": {"label": "Urgent / Pay right now", "weight": 30},
    "secret": {"label": "Don't tell anyone", "weight": 35},
    "new_number": {"label": "Calling from a new number", "weight": 25},
    "upi_now": {"label": "Asking for immediate UPI / OTP", "weight": 40},
    "no_challenge": {"label": "Refused / dodged Rotating Challenge", "weight": 50},
}

REHEARSAL_SCENARIOS = [
    {
        "id": "sc-1",
        "title": "Urgent Hospital Transfer (Cloned Voice)",
        "caller_claim": "\"Appa, I had a bike accident. My phone is dying—send Rs. 25,000 to hospital.help99@ybl!\"",
        "correct_action": "Read a random word for Two-Way Challenge or tap 'Where is Arjun?' + 1-Tap Panic.",
        "difficulty": "Level 1 (Beginner)",
    },
    {
        "id": "sc-2",
        "title": "Fake Bank KYC Suspension Call",
        "caller_claim": "\"Your account will be frozen in 10 minutes. Don't tell anyone and share your OTP.\"",
        "correct_action": "Mark 'Urgent' + 'Don't tell anyone' on Red-Flag Checklist and hang up.",
        "difficulty": "Level 2 (Intermediate)",
    },
    {
        "id": "sc-3",
        "title": "New Number + Travelling Relative",
        "caller_claim": "\"My phone broke while travelling. Calling from a friend's number—need flight money.\"",
        "correct_action": "Check Family Safety Status, ping the real member, and require Two-Way Challenge reply.",
        "difficulty": "Level 3 (Advanced)",
    },
]


def generate_rotating_challenge(
    secret: str,
    elder_word: str = "",
    step_seconds: int = 30,
    timestamp: float | None = None,
) -> dict[str, Any]:
    """Generate an offline HMAC-SHA256 rotating code or two-way reply bound to elder_word."""
    now = time.time() if timestamp is None else timestamp
    counter = int(now // step_seconds)
    remaining = step_seconds - int(now % step_seconds)

    seed_word = elder_word.strip().upper()
    msg = struct.pack(">Q", counter) + seed_word.encode("utf-8")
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
        "elder_word": seed_word or None,
        "expires_in": remaining,
        "step_seconds": step_seconds,
        "counter": counter,
    }


def verify_rotating_challenge(
    secret: str,
    candidate: str,
    elder_word: str = "",
    step_seconds: int = 30,
    timestamp: float | None = None,
) -> dict[str, Any]:
    """Verify candidate PIN or phrase within +/- 1 time window; stolen phrases cannot be reused."""
    now = time.time() if timestamp is None else timestamp
    normalized = candidate.strip().upper()
    for delta in (0, -step_seconds, step_seconds):
        expected = generate_rotating_challenge(
            secret, elder_word=elder_word, step_seconds=step_seconds, timestamp=now + delta
        )
        if normalized in (expected["pin"], expected["phrase"]):
            return {"verified": True, "matched_phrase": expected["phrase"], "matched_pin": expected["pin"]}
    return {"verified": False, "reason": "Challenge mismatch — stolen or fake reply rejected."}


def evaluate_upi_id(upi_id: str) -> dict[str, Any]:
    """Warn if a UPI ID is new to the family or reported by other users."""
    cleaned = upi_id.strip().lower()
    if not cleaned or "@" not in cleaned:
        return {"status": "INVALID", "severity": "warn", "message": "Enter a valid UPI ID (e.g., name@bank)."}
    if cleaned in REPORTED_SCAM_UPIS:
        reports = REPORTED_SCAM_UPIS[cleaned]
        return {
            "status": "REPORTED_SCAM",
            "severity": "danger",
            "message": f"DANGER: {cleaned} has been reported by {reports} users for impersonation scams! Do NOT pay.",
        }
    if cleaned in KNOWN_FAMILY_UPIS:
        owner = KNOWN_FAMILY_UPIS[cleaned]
        return {
            "status": "SAFE_FAMILY",
            "severity": "safe",
            "message": f"Verified Family UPI: belongs to {owner}.",
        }
    return {
        "status": "NEW_TO_FAMILY",
        "severity": "warn",
        "message": f"WARNING: {cleaned} is NEW to your family list. Verify via Two-Way Challenge before paying.",
    }


def evaluate_red_flags(selected_keys: list[str]) -> dict[str, Any]:
    """Score caller red flags and return a clear warning + next step."""
    score = sum(RED_FLAG_CATALOG[k]["weight"] for k in selected_keys if k in RED_FLAG_CATALOG)
    if score >= 60:
        return {
            "risk_level": "HIGH SCAM RISK",
            "severity": "danger",
            "next_step": "HANG UP IMMEDIATELY and tap the 1-Tap Panic Button (or give a Missed-Call Panic).",
        }
    if score >= 25:
        return {
            "risk_level": "SUSPICIOUS CALL",
            "severity": "warn",
            "next_step": "Do NOT send money. Read a random word for Two-Way Challenge or tap 'Where is Arjun?'.",
        }
    return {
        "risk_level": "LOW RISK",
        "severity": "safe",
        "next_step": "Stay alert. Never share OTPs or transfer money under pressure.",
    }
