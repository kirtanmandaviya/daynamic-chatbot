"""
chatbot/memory.py — Conversation memory management.

Stores, retrieves, and summarises conversation history so the chatbot
maintains context across multi-turn interactions.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterator

import config


@dataclass
class Message:
    role: str        # "user" | "assistant"
    content: str
    timestamp: str   = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    intent: str      = "general"
    sentiment: str   = "neutral"


class ConversationMemory:
    """
    Sliding-window conversation memory with context-window awareness.

    Attributes:
        max_length: Maximum number of messages to retain.
    """

    def __init__(self, max_length: int = config.MAX_HISTORY_LENGTH) -> None:
        self.max_length = max_length
        self._buffer: deque[Message] = deque(maxlen=max_length)

    # ── Write ────────────────────────────────────────────────────────────────

    def add(
        self,
        role: str,
        content: str,
        intent: str = "general",
        sentiment: str = "neutral",
    ) -> None:
        """Append a message to memory."""
        self._buffer.append(
            Message(role=role, content=content, intent=intent, sentiment=sentiment)
        )

    # ── Read ─────────────────────────────────────────────────────────────────

    def get_history(self) -> list[dict]:
        """Return the conversation history as a list of dicts (for LangChain)."""
        return [{"role": m.role, "content": m.content} for m in self._buffer]

    def get_messages(self) -> list[Message]:
        """Return the full Message objects."""
        return list(self._buffer)

    def __iter__(self) -> Iterator[Message]:
        return iter(self._buffer)

    def __len__(self) -> int:
        return len(self._buffer)

    # ── Utilities ─────────────────────────────────────────────────────────────

    def clear(self) -> None:
        """Wipe all stored messages."""
        self._buffer.clear()

    def last_n(self, n: int) -> list[Message]:
        """Return the last n messages."""
        return list(self._buffer)[-n:]

    def sentiment_trend(self) -> str:
        """
        Return the dominant sentiment over the last 5 user messages.
        Useful for dashboard analytics.
        """
        sentiments = [
            m.sentiment for m in self._buffer if m.role == "user"
        ][-5:]
        if not sentiments:
            return "neutral"
        return max(set(sentiments), key=sentiments.count)

    def to_summary_string(self) -> str:
        """Build a short text summary of the conversation for debugging."""
        lines = [f"[{m.timestamp}] {m.role.upper()}: {m.content[:80]}" for m in self._buffer]
        return "\n".join(lines) if lines else "(empty)"
