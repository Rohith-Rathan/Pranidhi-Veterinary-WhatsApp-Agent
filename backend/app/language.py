"""Deterministic language detection for English, Hindi, Telugu and Bengali.

Script based: a Telugu sentence that contains English veterinary terms
("PBFD test") stays Telugu (FR-012). Very short or ambiguous messages
("ok", "3 years", a phone number) keep the conversation's current language.
"""
from __future__ import annotations

import re

SUPPORTED = ("en", "hi", "te", "bn")
LANGUAGE_NAMES = {"en": "English", "hi": "Hindi", "te": "Telugu", "bn": "Bengali"}

_RANGES = {
    "hi": (0x0900, 0x097F),  # Devanagari
    "bn": (0x0980, 0x09FF),  # Bengali
    "te": (0x0C00, 0x0C7F),  # Telugu
}
# Common romanised-Hindi words ("mera kutta ulti kar raha hai").
_HINGLISH = {
    "mera", "meri", "mere", "hai", "hain", "nahi", "nahin", "kya", "kyu", "kyun", "raha", "rahi",
    "kutta", "kutte", "billi", "kar", "karta", "karti", "khana", "kha", "bahut", "kaise", "kab",
    "mujhe", "aap", "hum", "tha", "thi", "ulti", "dast", "bimar", "dard",
}


def detect_language(text: str, previous: str | None = None) -> str:
    previous = previous if previous in SUPPORTED else "en"
    counts = {lang: 0 for lang in _RANGES}
    latin = 0
    for ch in text:
        cp = ord(ch)
        for lang, (lo, hi) in _RANGES.items():
            if lo <= cp <= hi:
                counts[lang] += 1
                break
        else:
            if ch.isascii() and ch.isalpha():
                latin += 1
    best = max(counts, key=counts.get)
    if counts[best] >= 2:
        return best
    words = re.findall(r"[a-z]+", text.lower())
    if sum(w in _HINGLISH for w in words) >= 2 and sum(w in _HINGLISH for w in words) / max(len(words), 1) >= 0.25:
        return "hi"
    # Short / ambiguous Latin text ("ok", "yes", "2 yrs") keeps the current language.
    if latin < 12 or len(words) < 3:
        return previous
    return "en"
