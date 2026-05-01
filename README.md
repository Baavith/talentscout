# 🎯 TalentScout — AI-Powered Hiring Assistant

> An intelligent chatbot that conducts initial technical screening for technology candidates, built with Streamlit and Claude (Anthropic).

---

## Project Overview

TalentScout is a conversational AI hiring assistant for **TalentScout Recruitment Agency**, a fictional firm specialising in technology placements. The chatbot conducts a structured, multi-stage initial screening entirely through natural dialogue:

1. **Greeting** — welcomes the candidate and sets expectations
2. **Information Gathering** — collects 7 essential profile fields one at a time
3. **Technical Questioning** — generates 3–5 tailored questions *per technology* in the declared stack
4. **Graceful Closing** — thanks the candidate and explains next steps

Bonus features included: **sentiment analysis** (tracks candidate emotion per turn), **fallback handling**, **exit-keyword detection**, and a **real-time sidebar** showing collected profile, question tracker, and live sentiment badge.

---

## Features

| Feature | Description |
|---|---|
| Conversational info gathering | Collects Name, Email, Phone, Experience, Position, Location, Tech Stack |
| Dynamic question generation | 3–5 questions per technology via LLM (JSON-structured) |
| Sentiment analysis | Per-turn emotional tone tracking displayed in sidebar |
| Context-aware dialogue | Full conversation history sent to the LLM on every turn |
| Exit keywords | "exit", "quit", "bye", "goodbye", "done", "stop" gracefully end the session |
| Fallback mechanism | Redirects off-topic messages politely back to screening |
| Input validation | Email format and phone length checked before advancing |
| Premium dark UI | Custom CSS with Syne + DM Sans fonts, animated chat bubbles, live progress card |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend / UI | Streamlit ≥ 1.35 |
| LLM | Anthropic Claude (`claude-sonnet-4-20250514`) |
| Language | Python 3.10+ |
| Styling | Custom CSS injected via `st.markdown` |
| State management | Streamlit `session_state` |

---

## Installation

### Prerequisites
- Python 3.10 or higher
- An [Anthropic API key](https://console.anthropic.com/)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/your-username/talentscout.git
cd talentscout

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API key
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Open .streamlit/secrets.toml and replace the placeholder with your real key
```

Your `.streamlit/secrets.toml` should look like:
```toml
ANTHROPIC_API_KEY = "sk-ant-api03-..."
```

Alternatively, export the key as an environment variable:
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-..."
```

### Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Project Structure

```
talentscout/
├── app.py                    # Streamlit entry point — page config, layout, input loop
├── requirements.txt
├── README.md
├── .streamlit/
│   ├── config.toml           # Dark theme configuration
│   └── secrets.toml.example  # API key template (do NOT commit real key)
└── utils/
    ├── __init__.py
    ├── session.py            # Session state bootstrap, stage constants, field helpers
    ├── prompts.py            # All prompt templates (system prompt + per-stage builders)
    ├── chat.py               # LLM client, conversation state machine, sentiment analysis
    └── ui.py                 # Custom CSS, header, sidebar, chat rendering
```

---

## Usage Guide

1. Launch the app with `streamlit run app.py`.
2. TalentScout greets you automatically — no action required.
3. Answer each question naturally in the chat input at the bottom.
4. After your tech stack is collected, the assistant generates tailored technical questions and walks through them one by one.
5. After the final question, the session closes gracefully.
6. The **sidebar** (left panel) shows your collected profile, current stage badge, live sentiment, and a question progress tracker.
7. Type **exit** (or bye / quit / done) at any point to end the session early.

---

## Prompt Design

### System Prompt (`SYSTEM_PROMPT`)
A single, detailed system prompt establishes the persona ("TalentScout AI recruiter"), the four-stage task, hard constraints (stay on-topic, never reveal implementation), tone guidelines, and response length targets. This anchors every turn.

### Information Gathering (`build_field_prompt`)
Each field is collected with a contextual prompt that: (a) acknowledges the previous answer briefly, (b) asks for the specific next field by name, and (c) includes a summary of fields collected so far so the model never loses track of state.

### Tech Question Generation (`build_tech_questions_prompt`)
A separate, one-shot prompt (not sent through conversation history, to avoid polluting the dialogue) instructs the model to return **only a raw JSON array** of `{technology, question, difficulty}` objects. This separation keeps the question generation deterministic and parseable. Fallback logic handles rare JSON parse failures.

### Question Delivery (`build_question_delivery_prompt`)
Each question is delivered conversationally via a small prompt that carries the question text, the candidate's previous answer (for acknowledgement), and positional context (e.g., "Question 3 of 12").

### Sentiment Analysis (`build_sentiment_prompt`)
A zero-temperature, one-shot call (separate from the conversation history) returns a tiny JSON object with `score`, `label`, and `emotion`. This is fire-and-forget — failures are silently swallowed so sentiment never blocks the main flow.

---

## Architectural Decisions

**Full history threading**: Every user/assistant turn is appended to `st.session_state.llm_history` and sent in full to the API. This gives the model genuine multi-turn context without any summarisation overhead, which is acceptable at screening-session lengths (~20–30 turns).

**Stage machine in session state**: Rather than asking the LLM to decide what to do next, a Python state machine (`STAGE_*` constants) drives the conversation. The LLM only generates text; Python controls flow. This prevents hallucinated skipped fields or premature endings.

**Separate question-generation call**: Questions are generated in a single dedicated API call with JSON output, then stored in session state. This decouples "what to ask" from "how to say it", making both independently tuneable.

**Modular prompt file**: All prompts live in `utils/prompts.py`. This makes prompt iteration fast and keeps `chat.py` free of long strings.

---

## Data Handling & Privacy

- **No persistent storage** — all candidate data lives exclusively in Streamlit `session_state` (browser memory) and is destroyed when the tab is closed or the session expires.
- **No logging** — the app does not write candidate answers to disk or any external service.
- **API transmission** — conversation turns are sent to the Anthropic API for inference. Refer to [Anthropic's privacy policy](https://www.anthropic.com/privacy) for data handling details.
- **GDPR alignment** — for production deployment, add an explicit consent banner before data collection and implement a data-deletion endpoint.
- **Secrets management** — API keys are read from `.streamlit/secrets.toml` (local) or environment variables. The example file is committed; the real file is `.gitignore`d.

---

## Challenges & Solutions

| Challenge | Solution |
|---|---|
| LLM sometimes returns markdown-fenced JSON for questions | Strip ` ```json ` fences with a regex before `json.loads()`. Fallback to a simpler question set if parsing still fails. |
| Maintaining context across Streamlit reruns | Store the full `llm_history` list in `session_state`; append each turn immediately after the API call. |
| Preventing off-topic drift | Strong system prompt + a fallback handler that detects when the response should redirect rather than answer. |
| Email / phone validation without a validation library | Lightweight inline checks (@ presence, digit count) before accepting a field value; re-prompt gracefully if invalid. |
| Sentiment adding latency | Sentiment calls use a separate non-streaming API call at low temperature; they run synchronously but are wrapped in a try/except so a failure never blocks the main conversation. |

---

## Optional Enhancements Implemented

- ✅ **Sentiment analysis** — per-turn emotional tone with emoji badge in sidebar
- ✅ **Input validation** — email and phone format checks
- ✅ **Exit keywords** — graceful early termination
- ✅ **Premium custom UI** — Syne + DM Sans typography, animated chat bubbles, dark gradient theme, real-time sidebar with progress card and question tracker

---

## Deployment (Bonus)

### Streamlit Community Cloud (free)
1. Push the repo to GitHub (ensure `.streamlit/secrets.toml` is in `.gitignore`).
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app → select the repo.
3. Under **Advanced settings → Secrets**, paste `ANTHROPIC_API_KEY = "sk-ant-..."`.
4. Click **Deploy**.

### AWS / GCP / Azure
Containerise with Docker:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```
Deploy the image to ECS / Cloud Run / App Service and set `ANTHROPIC_API_KEY` as an environment secret.

---

## License
MIT — free to use, modify, and distribute.
