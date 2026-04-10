"""
chatbot/llm_handler.py — Manages LLM initialisation and response generation.
"""

from __future__ import annotations

import os
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage

import config


def init_llm() -> ChatGoogleGenerativeAI:
    """Initialise and return the Gemini LLM client."""
    os.environ["GOOGLE_API_KEY"] = config.GOOGLE_API_KEY
    return ChatGoogleGenerativeAI(
        model=config.LLM_MODEL,
        temperature=config.TEMPERATURE,
        max_output_tokens=config.MAX_TOKENS,
    )


def build_messages(
    history: list[dict],
    user_query: str,
    sentiment: str,
) -> list:
    """
    Convert session history + current query into LangChain message objects.

    Args:
        history:    List of {"role": str, "content": str} dicts.
        user_query: The latest user message.
        sentiment:  Detected sentiment label ("positive" | "negative" | "neutral").

    Returns:
        A list of LangChain message objects ready for LLM invocation.
    """
    # Build a dynamic system prompt that adapts to sentiment
    sentiment_addendum = {
        "positive": "The user seems to be in a positive mood — match their energy and be enthusiastic.",
        "negative": "The user seems frustrated or upset — prioritise empathy and a calm, supportive tone.",
        "neutral":  "The user has a neutral tone — be professional, clear, and concise.",
    }.get(sentiment, "")

    system_content = f"{config.BOT_PERSONA}\n\n{sentiment_addendum}"
    messages: list = [SystemMessage(content=system_content)]

    # Replay conversation history (trim to last N turns)
    for msg in history[-(config.MAX_HISTORY_LENGTH):]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] in ("assistant", "Bot"):
            messages.append(AIMessage(content=msg["content"]))

    # Add current user message
    messages.append(HumanMessage(content=user_query))
    return messages


def get_response(
    llm: ChatGoogleGenerativeAI,
    history: list[dict],
    user_query: str,
    sentiment: str = "neutral",
) -> str:
    """
    Send messages to the LLM and return the text response.

    Args:
        llm:        Initialised LLM client.
        history:    Conversation history list.
        user_query: Current user input.
        sentiment:  Sentiment label for tone adjustment.

    Returns:
        The assistant's response as a plain string.
    """
    messages = build_messages(history, user_query, sentiment)
    response = llm.invoke(messages)
    return response.content.strip()
