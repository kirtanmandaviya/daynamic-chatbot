"""
chatbot/sentiment.py — Lightweight rule-based sentiment & emotion detection.

Uses keyword matching as the primary layer (zero external dependencies),
with an optional upgrade path to a transformer-based model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import config


@dataclass
class SentimentResult:
    label: str          # "positive" | "negative" | "neutral"
    score: float        # 0.0 – 1.0 confidence
    emotion: str        # fine-grained emotion label
    emoji: str          # visual indicator for the UI


def _tokenise(text: str) -> list[str]:
    """Lower-case and split text into word tokens."""
    return re.findall(r"\b\w+\b", text.lower())


def _count_matches(tokens: list[str], keywords: list[str]) -> int:
    return sum(1 for t in tokens if t in keywords)


def _detect_emotion(tokens: list[str], label: str) -> str:
    """Map keyword clusters to a fine-grained emotion label."""
    emotion_map: dict[str, list[str]] = {
        "joy":        ["happy", "great", "love", "wonderful", "amazing", "fantastic"],
        "gratitude":  ["thank", "thanks", "appreciate", "grateful", "helpful"],
        "excitement": ["awesome", "excellent", "wow", "incredible", "perfect"],
        "frustration":["frustrated", "annoying", "stupid", "hate", "ugh"],
        "sadness":    ["sad", "disappointed", "unhappy", "sorry", "miss"],
        "anger":      ["angry", "furious", "terrible", "awful", "worst"],
        "confusion":  ["confused", "lost", "unsure", "don't understand", "unclear"],
    }
    for emotion, words in emotion_map.items():
        if any(t in words for t in tokens):
            return emotion
    return "neutral" if label == "neutral" else ("positive_general" if label == "positive" else "negative_general")


def analyse(text: str) -> SentimentResult:
    """
    Analyse the sentiment of a user message.

    Args:
        text: Raw user input string.

    Returns:
        A SentimentResult dataclass instance.
    """
    tokens = _tokenise(text)
    pos_count = _count_matches(tokens, config.POSITIVE_KEYWORDS)
    neg_count = _count_matches(tokens, config.NEGATIVE_KEYWORDS)
    total = pos_count + neg_count or 1  # avoid zero-division

    if pos_count > neg_count:
        label = "positive"
        score = round(pos_count / total, 2)
        emoji = "😊"
    elif neg_count > pos_count:
        label = "negative"
        score = round(neg_count / total, 2)
        emoji = "😟"
    else:
        label = "neutral"
        score = 0.5
        emoji = "😐"

    emotion = _detect_emotion(tokens, label)
    return SentimentResult(label=label, score=score, emotion=emotion, emoji=emoji)
