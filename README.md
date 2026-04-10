# 🤖 Dynamic AI Chatbot

A modular, production-ready conversational AI system powered by **Google Gemini** and **LangChain**, with a polished **Streamlit** web interface and a lightweight **CLI** runner.

---

## ✨ Features

| Feature | Details |
|---|---|
| **NLP Understanding** | Intent recognition, Named Entity Recognition (NER), contextual memory |
| **Sentiment Analysis** | Real-time positive / negative / neutral detection with emotion labels |
| **Contextual Memory** | Sliding-window conversation history for multi-turn coherence |
| **Adaptive Responses** | System prompt adapts based on detected user sentiment |
| **Analytics Dashboard** | Session metrics, sentiment breakdown, intent frequency — persisted to disk |
| **Web UI** | Beautiful Streamlit interface with chat bubbles, badges, and sidebar dashboard |
| **CLI Mode** | Terminal runner for quick testing without a browser |

---

## 📁 Project Structure

```
dynamic_chatbot/
├── app.py                  ← Streamlit web app entry point
├── cli.py                  ← Terminal CLI runner
├── config.py               ← All settings in one place
├── requirements.txt
│
├── chatbot/
│   ├── __init__.py
│   ├── llm_handler.py      ← Gemini LLM setup & response generation
│   ├── memory.py           ← Conversation history management
│   ├── sentiment.py        ← Sentiment & emotion detection
│   └── intent.py           ← Intent recognition & NER
│
├── utils/
│   ├── __init__.py
│   └── analytics.py        ← Metrics tracking & persistence
│
├── ui/
│   ├── __init__.py
│   └── components.py       ← Reusable Streamlit UI components
│
└── data/
    └── analytics.json      ← Auto-generated analytics store
```

---

## 🚀 Setup & Installation

### 1. Clone / download the project
```bash
cd dynamic_chatbot
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your Google Gemini API key

**Option A — Edit `config.py`** (simplest):
```python
GOOGLE_API_KEY = "your_actual_key_here"
```

**Option B — Environment variable** (recommended for production):
```bash
export GOOGLE_API_KEY="your_actual_key_here"   # Linux / macOS
set GOOGLE_API_KEY=your_actual_key_here         # Windows CMD
```

> Get a free API key at [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)

---

## ▶️ Running the App

### Web UI (Streamlit)
```bash
streamlit run app.py
```
Opens at `http://localhost:8501` in your browser.

### CLI (Terminal)
```bash
python cli.py
```

---

## ⚙️ Configuration (`config.py`)

| Variable | Default | Description |
|---|---|---|
| `GOOGLE_API_KEY` | `"YOUR_KEY"` | Gemini API key |
| `LLM_MODEL` | `"gemini-2.5-flash"` | Model to use |
| `TEMPERATURE` | `0.7` | Response creativity (0–1) |
| `BOT_NAME` | `"Aria"` | Chatbot persona name |
| `MAX_HISTORY_LENGTH` | `20` | Messages kept in context window |
| `STOP_WORDS` | `["bye", "exit", …]` | Words that end the session |

---

## 🧩 Module Overview

### `chatbot/llm_handler.py`
- `init_llm()` — Creates and returns the Gemini LLM client
- `get_response(llm, history, query, sentiment)` — Sends the full context to the LLM and returns a string

### `chatbot/memory.py`
- `ConversationMemory` — Deque-based sliding window with sentiment trend tracking

### `chatbot/sentiment.py`
- `analyse(text)` → `SentimentResult(label, score, emotion, emoji)`

### `chatbot/intent.py`
- `recognise_intent(text)` → `IntentResult(primary, all_intents, entities, confidence)`
- `extract_entities(text)` — Regex NER for emails, phones, dates, URLs, numbers

### `utils/analytics.py`
- `AnalyticsTracker` — Persists session/message/sentiment/intent metrics to `data/analytics.json`

### `ui/components.py`
- Modular Streamlit components: page config, header, sentiment badges, intent tags, entity display, sidebar dashboard

---

## 🔮 Future Enhancements

- [ ] Voice input / speech-to-text (Whisper API)
- [ ] Multilingual support
- [ ] Transformer-based sentiment model (HuggingFace)
- [ ] WhatsApp / Telegram / Slack integration via webhook
- [ ] Redis-based response caching for low-latency replies
- [ ] User authentication & personalised conversation profiles

---

## 📄 License
MIT — Free to use and extend.
