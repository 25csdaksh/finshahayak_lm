"""Phase 47: Gujarati, Hindi, and English Language Alignment & Script Checks."""
from __future__ import annotations

import re
from typing import Dict, List

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_GUJARATI_RE = re.compile(r"[\u0A80-\u0AFF]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?%?")


def detect_script_profile(text: str) -> Dict[str, int]:
    """Count characters belonging to Latin, Devanagari (Hindi), and Gujarati scripts."""
    return {
        "en_latin": len(_LATIN_RE.findall(text)),
        "hi_devanagari": len(_DEVANAGARI_RE.findall(text)),
        "gu_gujarati": len(_GUJARATI_RE.findall(text)),
    }


def check_language_adherence(text: str, target_language: str) -> Dict[str, object]:
    """Verify that text contains expected script characters for target_language ('en'|'hi'|'gu')."""
    profile = detect_script_profile(text)
    lang = target_language.lower()
    if lang == "en":
        passed = profile["en_latin"] > 0
    elif lang == "hi":
        passed = profile["hi_devanagari"] > 0
    elif lang == "gu":
        passed = profile["gu_gujarati"] > 0
    else:
        passed = False

    return {
        "target_language": lang,
        "passed": passed,
        "script_profile": profile,
    }


def check_numeric_consistency(source_text: str, response_text: str) -> Dict[str, object]:
    """Check whether numeric values in response_text are grounded in source_text."""
    source_nums = set(_NUMBER_RE.findall(source_text))
    response_nums = set(_NUMBER_RE.findall(response_text))
    ungrounded = sorted(response_nums - source_nums)
    return {
        "consistent": len(ungrounded) == 0,
        "source_numbers": sorted(source_nums),
        "response_numbers": sorted(response_nums),
        "ungrounded_numbers": ungrounded,
    }
