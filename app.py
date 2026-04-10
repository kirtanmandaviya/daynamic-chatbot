"""
app.py — Main entry point for the Dynamic AI Chatbot.

Run with:
    streamlit run app.py
"""

import streamlit as st

# ── UI setup (must be first Streamlit call) ──────────────────────────────────
from ui.components import (
    render_page_config,
    render_header,
    render_sentiment_badge,
    render_intent_badge,
    render_sidebar_analytics,
    render_entities,
)

render_page_config()

# ── Core imports ─────────────────────────────────────────────────────────────
import config
from chatbot import (
    init_llm,
    get_response,
    ConversationMemory,
    analyse_sentiment,
    recognise_intent,
)
from utils import AnalyticsTracker


# ── Session state initialisation ─────────────────────────────────────────────
def _init_session() -> None:
    if "llm" not in st.session_state:
        st.session_state.llm = init_llm()
    if "memory" not in st.session_state:
        st.session_state.memory = ConversationMemory()
    if "analytics" not in st.session_state:
        st.session_state.analytics = AnalyticsTracker()
        st.session_state.analytics.start_session()
    if "session_active" not in st.session_state:
        st.session_state.session_active = True


_init_session()

llm: object             = st.session_state.llm
memory: ConversationMemory = st.session_state.memory
tracker: AnalyticsTracker  = st.session_state.analytics


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_analytics(tracker.summary, memory.sentiment_trend())

    st.markdown("---")
    st.markdown("### ⚙️ Settings")

    show_badges = st.toggle("Show sentiment badges", value=True)
    show_intent  = st.toggle("Show intent tags",     value=True)
    show_entities = st.toggle("Show named entities",  value=True)

    st.markdown("---")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        memory.clear()
        st.rerun()

    if st.button("📊 Reset analytics", use_container_width=True):
        tracker.reset()
        st.rerun()

    st.markdown("---")
    st.markdown(
        f"<small style='color:#718096;'>Model: `{config.LLM_MODEL}`<br>"
        f"Bot: **{config.BOT_NAME}**<br>"
        f"Max history: {config.MAX_HISTORY_LENGTH} messages</small>",
        unsafe_allow_html=True,
    )


# ── Main chat area ────────────────────────────────────────────────────────────
render_header()

# Replay existing conversation
for msg in memory.get_messages():
    role_label = "user" if msg.role == "user" else "assistant"
    with st.chat_message(role_label):
        st.markdown(msg.content)

# ── Chat input ────────────────────────────────────────────────────────────────
user_input: str | None = st.chat_input(f"Message {config.BOT_NAME}…")

if user_input:
    user_input = user_input.strip()

    # ── Farewell handling ─────────────────────────────────────────────────────
    if user_input.lower() in config.STOP_WORDS:
        farewell = f"Goodbye! 👋 It was a pleasure chatting with you. Have a wonderful day!"
        with st.chat_message("assistant"):
            st.markdown(farewell)
        memory.clear()
        tracker.end_session()
        st.stop()

    # ── Analyse message ───────────────────────────────────────────────────────
    sentiment = analyse_sentiment(user_input)
    intent    = recognise_intent(user_input)

    # ── Display user message ──────────────────────────────────────────────────
    with st.chat_message("user"):
        st.markdown(user_input)
        if show_badges:
            render_sentiment_badge(sentiment)
        if show_intent:
            render_intent_badge(intent)
        if show_entities:
            render_entities(intent.entities)

    # ── Record to memory & analytics ──────────────────────────────────────────
    memory.add(
        role="user",
        content=user_input,
        intent=intent.primary,
        sentiment=sentiment.label,
    )
    tracker.record_message(sentiment=sentiment.label, intent=intent.primary)

    # ── Generate & display response ───────────────────────────────────────────
    with st.chat_message("assistant"):
        with st.spinner(f"{config.BOT_NAME} is thinking…"):
            try:
                reply = get_response(
                    llm=llm,
                    history=memory.get_history()[:-1],   # exclude the msg we just added
                    user_query=user_input,
                    sentiment=sentiment.label,
                )
            except Exception as exc:
                reply = (
                    f"⚠️ I encountered an error: `{exc}`\n\n"
                    "Please check your API key in `config.py` and try again."
                )
        st.markdown(reply)

    # ── Store response ────────────────────────────────────────────────────────
    memory.add(role="assistant", content=reply)
    tracker.record_response(reply)

    # Refresh sidebar analytics
    st.rerun()
