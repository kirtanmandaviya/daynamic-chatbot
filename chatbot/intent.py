"""
chatbot/intent.py — Intent recognition via keyword pattern matching.

Supports multiple intents in a single message through priority scoring,
and provides a Named Entity Recognition (NER) utility for common entity types.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import config


# ── Intent priority order (higher index = higher priority) ───────────────────
INTENT_PRIORITY: list[str] = [
    "smalltalk", "greeting", "farewell", "thanks",
    "help", "complaint", "question",
]


@dataclass
class IntentResult:
    primary: str                     # Highest-priority intent
    all_intents: list[str]           # All matched intents
    entities: dict[str, list[str]]   # Extracted named entities
    confidence: float                # 0.0 – 1.0


@dataclass
class Entity:
    type: str
    value: str


# ── Simple regex-based NER ───────────────────────────────────────────────────
_NER_PATTERNS: dict[str, str] = {
    "EMAIL":   r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "PHONE":   r"\b(?:\+?\d[\d\s\-().]{7,}\d)\b",
    "DATE":    r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2},? \d{4})\b",
    "URL":     r"https?://[^\s]+",
    "NUMBER":  r"\b\d+(?:\.\d+)?\b",
}


def extract_entities(text: str) -> dict[str, list[str]]:
    """
    Extract named entities from text using regex patterns.

    Args:
        text: Raw input string.

    Returns:
        Dictionary mapping entity type → list of matched values.
    """
    entities: dict[str, list[str]] = {}
    for etype, pattern in _NER_PATTERNS.items():
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            entities[etype] = list(dict.fromkeys(matches))  # deduplicate, preserve order
    return entities


def recognise_intent(text: str) -> IntentResult:
    """
    Identify the intent(s) of a user message.

    Supports multiple intents and returns the highest-priority one as the
    primary intent, mirroring real-world chatbot intent prioritisation.

    Args:
        text: Raw user input.

    Returns:
        An IntentResult dataclass.
    """
    lower = text.lower()
    matched: list[str] = []

    for intent, patterns in config.INTENT_PATTERNS.items():
        if any(p in lower for p in patterns):
            matched.append(intent)

    if not matched:
        matched = ["general"]

    # Select primary intent by priority list (last match = highest priority)
    def priority(intent: str) -> int:
        try:
            return INTENT_PRIORITY.index(intent)
        except ValueError:
            return -1  # unknown intents get lowest priority

    matched_sorted = sorted(matched, key=priority)
    primary = matched_sorted[-1]

    # Confidence: ratio of matched patterns to total patterns checked
    confidence = round(min(len(matched) / max(len(config.INTENT_PATTERNS), 1), 1.0), 2)

    entities = extract_entities(text)

    return IntentResult(
        primary=primary,
        all_intents=matched_sorted,
        entities=entities,
        confidence=confidence,
    )
