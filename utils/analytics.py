"""
utils/analytics.py — Tracks chatbot usage metrics and persists them to disk.

Collected metrics:
  - Total messages sent / received
  - Sentiment distribution
  - Intent frequency
  - Average response length
  - Session duration
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import config


def _load() -> dict:
    path = Path(config.ANALYTICS_FILE)
    if path.exists():
        try:
            return json.loads(path.read_text())
        except json.JSONDecodeError:
            pass
    return _default_schema()


def _default_schema() -> dict:
    return {
        "total_sessions": 0,
        "total_messages": 0,
        "total_bot_responses": 0,
        "sentiment_counts": {"positive": 0, "negative": 0, "neutral": 0},
        "intent_counts": {},
        "response_lengths": [],
        "sessions": [],
    }


def _save(data: dict) -> None:
    path = Path(config.ANALYTICS_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))


class AnalyticsTracker:
    """
    Lightweight analytics tracker that persists metrics between sessions.

    Usage:
        tracker = AnalyticsTracker()
        tracker.start_session()
        tracker.record_message(sentiment="positive", intent="greeting")
        tracker.record_response(response_text)
        tracker.end_session()
    """

    def __init__(self) -> None:
        self._data = _load()
        self._session_start: datetime | None = None
        self._session_messages = 0

    # ── Session lifecycle ────────────────────────────────────────────────────

    def start_session(self) -> None:
        self._session_start = datetime.now()
        self._session_messages = 0
        self._data["total_sessions"] += 1
        _save(self._data)

    def end_session(self) -> None:
        if self._session_start is None:
            return
        duration_secs = (datetime.now() - self._session_start).seconds
        self._data["sessions"].append({
            "date": self._session_start.strftime("%Y-%m-%d %H:%M"),
            "messages": self._session_messages,
            "duration_secs": duration_secs,
        })
        # Keep only last 100 sessions
        self._data["sessions"] = self._data["sessions"][-100:]
        _save(self._data)

    # ── Event recording ──────────────────────────────────────────────────────

    def record_message(self, sentiment: str = "neutral", intent: str = "general") -> None:
        self._data["total_messages"] += 1
        self._session_messages += 1
        self._data["sentiment_counts"][sentiment] = (
            self._data["sentiment_counts"].get(sentiment, 0) + 1
        )
        self._data["intent_counts"][intent] = (
            self._data["intent_counts"].get(intent, 0) + 1
        )
        _save(self._data)

    def record_response(self, text: str) -> None:
        self._data["total_bot_responses"] += 1
        self._data["response_lengths"].append(len(text))
        # Keep only last 500 samples
        self._data["response_lengths"] = self._data["response_lengths"][-500:]
        _save(self._data)

    # ── Computed metrics ─────────────────────────────────────────────────────

    @property
    def avg_response_length(self) -> float:
        lengths = self._data["response_lengths"]
        return round(sum(lengths) / len(lengths), 1) if lengths else 0.0

    @property
    def summary(self) -> dict:
        return {
            "total_sessions":       self._data["total_sessions"],
            "total_messages":       self._data["total_messages"],
            "total_bot_responses":  self._data["total_bot_responses"],
            "sentiment_counts":     self._data["sentiment_counts"],
            "intent_counts":        self._data["intent_counts"],
            "avg_response_length":  self.avg_response_length,
            "recent_sessions":      self._data["sessions"][-10:],
        }

    def reset(self) -> None:
        """Wipe all analytics data."""
        self._data = _default_schema()
        _save(self._data)
