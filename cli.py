"""
cli.py — Terminal-based runner for the Dynamic AI Chatbot.

Use this to test the chatbot without spinning up Streamlit:
    python cli.py
"""

import sys
import os

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(__file__))

import config
from chatbot import (
    init_llm,
    get_response,
    ConversationMemory,
    analyse_sentiment,
    recognise_intent,
)
from utils import AnalyticsTracker


BANNER = f"""
╔══════════════════════════════════════════════╗
║          Dynamic AI Chatbot — CLI            ║
║   Bot: {config.BOT_NAME:<10}  Model: {config.LLM_MODEL:<16}║
║   Type 'bye' / 'exit' / 'quit' to stop      ║
╚══════════════════════════════════════════════╝
"""

COLORS = {
    "user":      "\033[94m",   # blue
    "bot":       "\033[92m",   # green
    "positive":  "\033[32m",
    "negative":  "\033[31m",
    "neutral":   "\033[33m",
    "reset":     "\033[0m",
    "dim":       "\033[90m",
    "bold":      "\033[1m",
}


def _colorise(text: str, color: str) -> str:
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"


def run() -> None:
    print(BANNER)

    llm     = init_llm()
    memory  = ConversationMemory()
    tracker = AnalyticsTracker()
    tracker.start_session()

    while True:
        try:
            user_input = input(_colorise("You: ", "user")).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n" + _colorise("Session interrupted. Goodbye!", "bot"))
            break

        if not user_input:
            continue

        # ── Farewell ─────────────────────────────────────────────────────────
        if user_input.lower() in config.STOP_WORDS:
            print(_colorise(f"\n{config.BOT_NAME}: Goodbye! 👋 Have a wonderful day!\n", "bot"))
            tracker.end_session()
            break

        # ── Analyse ──────────────────────────────────────────────────────────
        sentiment = analyse_sentiment(user_input)
        intent    = recognise_intent(user_input)

        print(
            _colorise(
                f"  [sentiment: {sentiment.label} {sentiment.emoji}  "
                f"| intent: {intent.primary}]",
                "dim",
            )
        )

        # ── Memory & analytics ────────────────────────────────────────────────
        memory.add("user", user_input, intent=intent.primary, sentiment=sentiment.label)
        tracker.record_message(sentiment=sentiment.label, intent=intent.primary)

        # ── LLM response ─────────────────────────────────────────────────────
        try:
            reply = get_response(
                llm=llm,
                history=memory.get_history()[:-1],
                user_query=user_input,
                sentiment=sentiment.label,
            )
        except Exception as exc:
            reply = f"[Error: {exc}]"

        print(_colorise(f"\n{config.BOT_NAME}: ", "bot") + reply + "\n")

        memory.add("assistant", reply)
        tracker.record_response(reply)

    # ── Session summary ───────────────────────────────────────────────────────
    summary = tracker.summary
    print(_colorise("\n── Session Summary ──", "dim"))
    print(_colorise(f"  Messages: {summary['total_messages']}", "dim"))
    print(_colorise(f"  Sentiments: {summary['sentiment_counts']}", "dim"))
    print(_colorise(f"  Top intents: {dict(list(summary['intent_counts'].items())[:3])}", "dim"))
    print()


if __name__ == "__main__":
    run()
