"""
config.py — Central configuration for the Dynamic AI Chatbot.
Set your API key here OR export it as an environment variable:
    export GOOGLE_API_KEY="your_key_here"
"""

import os

# ── LLM Settings ────────────────────────────────────────────────────────────
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "YOUR_GOOGLE_API_KEY_HERE")
LLM_MODEL: str = "gemini-2.5-flash"
MAX_TOKENS: int = 2048
TEMPERATURE: float = 0.7

# ── Chatbot Persona ──────────────────────────────────────────────────────────
BOT_NAME: str = "Aria"
BOT_PERSONA: str = (
    f"You are {BOT_NAME}, a friendly, intelligent, and empathetic AI assistant. "
    "You understand the user's emotional tone and adapt your responses accordingly. "
    "You maintain conversational context and provide concise, helpful, and accurate answers. "
    "When users seem frustrated or upset, show empathy first before answering."
)

# ── Conversation Settings ────────────────────────────────────────────────────
MAX_HISTORY_LENGTH: int = 20          # Max messages kept in memory
STOP_WORDS: list[str] = ["quit", "exit", "bye", "goodbye", "see you"]

# ── Sentiment Thresholds ─────────────────────────────────────────────────────
POSITIVE_KEYWORDS: list[str] = [
    "good", "great", "awesome", "happy", "love", "excellent", "wonderful",
    "fantastic", "perfect", "thanks", "thank", "nice", "cool", "amazing",
]
NEGATIVE_KEYWORDS: list[str] = [
    "bad", "terrible", "awful", "hate", "angry", "frustrated", "sad",
    "wrong", "useless", "annoying", "horrible", "worst", "disappointed",
]

# ── Intent Patterns ──────────────────────────────────────────────────────────
INTENT_PATTERNS: dict[str, list[str]] = {
    "greeting":     ["hello", "hi", "hey", "good morning", "good evening", "howdy"],
    "farewell":     ["bye", "goodbye", "see you", "quit", "exit", "take care"],
    "help":         ["help", "support", "assist", "how do i", "can you help"],
    "thanks":       ["thank", "thanks", "appreciate", "grateful"],
    "complaint":    ["not working", "broken", "issue", "problem", "error", "bug", "fail"],
    "question":     ["what", "how", "why", "when", "where", "who", "which", "?"],
    "smalltalk":    ["how are you", "what's up", "whats up", "sup", "how's it going"],
}

# ── Analytics ────────────────────────────────────────────────────────────────
ANALYTICS_FILE: str = "data/analytics.json"
