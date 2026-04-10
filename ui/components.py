"""
ui/components.py — Reusable Streamlit UI components for the chatbot interface.
"""

from __future__ import annotations

import streamlit as st
from chatbot.sentiment import SentimentResult
from chatbot.intent import IntentResult


def render_page_config() -> None:
    """Set Streamlit page metadata and global CSS."""
    st.set_page_config(
        page_title="Dynamic AI Chatbot",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        :root {
            --primary:   #6C63FF;
            --accent:    #FF6584;
            --bg:        #0F0F1A;
            --surface:   #1A1A2E;
            --surface2:  #16213E;
            --text:      #E2E8F0;
            --muted:     #718096;
            --success:   #48BB78;
            --warning:   #F6AD55;
            --error:     #FC8181;
        }

        /* ── Base ── */
        html, body, [class*="css"] {
            font-family: 'Space Grotesk', sans-serif;
            background-color: var(--bg);
            color: var(--text);
        }

        /* ── Chat bubbles ── */
        .user-bubble {
            background: linear-gradient(135deg, var(--primary), #8B5CF6);
            border-radius: 18px 18px 4px 18px;
            padding: 12px 18px;
            margin: 6px 0 6px 60px;
            font-size: 0.95rem;
            box-shadow: 0 4px 15px rgba(108,99,255,0.3);
        }
        .bot-bubble {
            background: var(--surface);
            border: 1px solid rgba(108,99,255,0.25);
            border-radius: 18px 18px 18px 4px;
            padding: 12px 18px;
            margin: 6px 60px 6px 0;
            font-size: 0.95rem;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {
            background: var(--surface2);
            border-right: 1px solid rgba(255,255,255,0.05);
        }

        /* ── Metric cards ── */
        [data-testid="metric-container"] {
            background: var(--surface);
            border: 1px solid rgba(108,99,255,0.2);
            border-radius: 12px;
            padding: 16px;
        }

        /* ── Input area ── */
        textarea { font-family: 'Space Grotesk', sans-serif !important; }

        /* ── Scrollbar ── */
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-track { background: var(--bg); }
        ::-webkit-scrollbar-thumb { background: var(--primary); border-radius: 2px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render the top hero header."""
    st.markdown(
        """
        <div style="text-align:center; padding: 1.5rem 0 0.5rem;">
            <div style="font-size:3rem;">🤖</div>
            <h1 style="font-size:2.2rem; font-weight:700; margin:0;
                       background: linear-gradient(135deg,#6C63FF,#FF6584);
                       -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                Dynamic AI Chatbot
            </h1>
            <p style="color:#718096; margin:4px 0 0;">
                Powered by Gemini · Contextual · Sentiment-Aware
            </p>
        </div>
        <hr style="border-color:rgba(108,99,255,0.2); margin: 12px 0;">
        """,
        unsafe_allow_html=True,
    )


def render_sentiment_badge(result: SentimentResult) -> None:
    """Show a coloured sentiment badge below the user message."""
    color_map = {"positive": "#48BB78", "negative": "#FC8181", "neutral": "#F6AD55"}
    color = color_map.get(result.label, "#718096")
    st.markdown(
        f'<span style="font-size:0.72rem; color:{color}; '
        f'border:1px solid {color}; border-radius:20px; padding:2px 8px;">'
        f'{result.emoji} {result.label.capitalize()} · {result.emotion}</span>',
        unsafe_allow_html=True,
    )


def render_intent_badge(result: IntentResult) -> None:
    """Show the recognised intent as a subtle tag."""
    st.markdown(
        f'<span style="font-size:0.72rem; color:#718096; '
        f'border:1px solid #2D3748; border-radius:20px; padding:2px 8px;">'
        f'🎯 {result.primary}</span>',
        unsafe_allow_html=True,
    )


def render_sidebar_analytics(summary: dict, sentiment_trend: str) -> None:
    """Render the analytics dashboard in the sidebar."""
    st.sidebar.markdown("## 📊 Analytics Dashboard")
    st.sidebar.metric("Total Sessions",   summary["total_sessions"])
    st.sidebar.metric("Messages Sent",    summary["total_messages"])
    st.sidebar.metric("Bot Responses",    summary["total_bot_responses"])
    st.sidebar.metric("Avg Response Len", f"{summary['avg_response_length']} chars")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 😊 Sentiment Breakdown")
    sc = summary["sentiment_counts"]
    total = max(sum(sc.values()), 1)
    for label, count in sc.items():
        pct = round(count / total * 100)
        st.sidebar.progress(pct / 100, text=f"{label.capitalize()}: {count} ({pct}%)")

    if summary["intent_counts"]:
        st.sidebar.markdown("### 🎯 Top Intents")
        sorted_intents = sorted(summary["intent_counts"].items(), key=lambda x: -x[1])
        for intent, count in sorted_intents[:5]:
            st.sidebar.markdown(f"`{intent}` — {count}")

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Conversation Mood:** {sentiment_trend.capitalize()}")


def render_entities(entities: dict[str, list[str]]) -> None:
    """Render any extracted named entities."""
    if not entities:
        return
    labels = {"EMAIL": "📧", "PHONE": "📞", "DATE": "📅", "URL": "🔗", "NUMBER": "🔢"}
    parts = []
    for etype, values in entities.items():
        icon = labels.get(etype, "🏷️")
        parts.append(f"{icon} **{etype}**: {', '.join(values[:3])}")
    if parts:
        st.markdown(
            '<div style="font-size:0.78rem; color:#718096; margin-top:4px;">'
            + " &nbsp;|&nbsp; ".join(parts)
            + "</div>",
            unsafe_allow_html=True,
        )
