"""
utils/ui.py
All Streamlit UI rendering logic for TalentScout.
"""

import streamlit as st
from datetime import datetime
from utils.session import REQUIRED_FIELDS


def get_timestamp() -> str:
    """Return current time as HH:MM AM/PM string."""
    return datetime.now().strftime("%I:%M %p")


def apply_custom_css() -> None:
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --bg-primary:   #0d0f14;
    --bg-secondary: #13161e;
    --bg-card:      #1a1d27;
    --accent:       #6c63ff;
    --accent-light: #8b84ff;
    --accent-glow:  rgba(108,99,255,0.25);
    --success:      #22d3a3;
    --warning:      #f59e0b;
    --text-primary: #f0f0f5;
    --text-muted:   #6b7280;
    --border:       rgba(108,99,255,0.18);
    --user-bubble:  #1e2235;
    --bot-bubble:   #13161e;
    --radius:       14px;
}

.stApp { background: var(--bg-primary); font-family: 'DM Sans', sans-serif; }
.main .block-container { padding: 1.5rem 2rem 6rem; max-width: 900px; margin: 0 auto; }

#MainMenu, footer { visibility: hidden; }
.stDeployButton { display: none !important; }

/* ── SIDEBAR ALWAYS VISIBLE TOGGLE ── */
[data-testid="collapsedControl"] {
    display:          flex !important;
    visibility:       visible !important;
    opacity:          1 !important;
    position:         fixed !important;
    top:              50% !important;
    left:             0px !important;
    transform:        translateY(-50%) !important;
    z-index:          999999 !important;
    background:       var(--accent) !important;
    border-radius:    0 50% 50% 0 !important;
    width:            32px !important;
    height:           48px !important;
    box-shadow:       3px 0 12px rgba(108,99,255,0.5) !important;
    cursor:           pointer !important;
    align-items:      center !important;
    justify-content:  center !important;
}

[data-testid="collapsedControl"]:hover {
    background: var(--accent-light) !important;
    width:      38px !important;
    transition: all 0.2s ease !important;
}

[data-testid="collapsedControl"] svg {
    color:      white !important;
    fill:       white !important;
    width:      16px !important;
    height:     16px !important;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background:   var(--bg-secondary) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem;
}

/* ── HEADER ── */
.ts-header {
    text-align:    center;
    padding:       1.5rem 0 1rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.5rem;
}
.ts-logo {
    font-family:              'Syne', sans-serif;
    font-size:                2rem;
    font-weight:              800;
    background:               linear-gradient(135deg, var(--accent-light) 0%, var(--success) 100%);
    -webkit-background-clip:  text;
    -webkit-text-fill-color:  transparent;
}
.ts-tagline {
    color:          var(--text-muted);
    font-size:      0.8rem;
    margin-top:     0.2rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

/* ── CHAT MESSAGES ── */
[data-testid="stChatMessage"] {
    border-radius: var(--radius);
    margin-bottom: 0.6rem;
    padding:       0.9rem 1.1rem;
    border:        1px solid var(--border);
    animation:     fadeUp 0.3s ease forwards;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: var(--user-bubble);
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background:   var(--bot-bubble);
    border-left:  3px solid var(--accent);
}
[data-testid="stChatMessage"] p {
    color:       var(--text-primary);
    font-size:   0.93rem;
    line-height: 1.65;
}

/* ── TIMESTAMP ── */
.ts-timestamp {
    font-size:   0.7rem;
    color:       var(--text-muted);
    margin-top:  0.3rem;
    text-align:  right;
}

/* ── CHAT INPUT ── */
[data-testid="stChatInputContainer"] {
    position:   fixed;
    bottom:     0;
    background: linear-gradient(to top, var(--bg-primary) 80%, transparent);
    padding:    1rem 0 1.5rem;
    width:      100%;
    max-width:  860px;
    z-index:    100;
}
[data-testid="stChatInputContainer"] textarea {
    background: var(--bg-card)    !important;
    border:     1px solid var(--border) !important;
    border-radius: var(--radius)  !important;
    color:      var(--text-primary) !important;
    font-size:  0.93rem           !important;
}
[data-testid="stChatInputContainer"] textarea:focus {
    border-color: var(--accent)         !important;
    box-shadow:   0 0 0 3px var(--accent-glow) !important;
}

/* ── PROGRESS CARD ── */
.ts-progress-card {
    background:    var(--bg-card);
    border:        1px solid var(--border);
    border-radius: var(--radius);
    padding:       1rem;
    margin-bottom: 0.8rem;
}
.ts-progress-title {
    font-family:    'Syne', sans-serif;
    font-weight:    700;
    font-size:      0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color:          var(--accent-light);
    margin-bottom:  0.6rem;
}
.ts-field-row {
    display:         flex;
    justify-content: space-between;
    align-items:     center;
    padding:         0.3rem 0;
    border-bottom:   1px solid rgba(255,255,255,0.04);
    font-size:       0.82rem;
}
.ts-field-row:last-child { border-bottom: none; }
.ts-field-label   { color: var(--text-muted); }
.ts-field-value   { color: var(--text-primary); font-weight: 500; max-width: 55%; text-align: right; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ts-field-pending { color: var(--text-muted); font-style: italic; font-size: 0.76rem; }

/* ── STAGE BADGE ── */
.ts-stage-badge {
    display:        inline-block;
    background:     var(--accent-glow);
    color:          var(--accent-light);
    border:         1px solid var(--accent);
    border-radius:  999px;
    padding:        3px 10px;
    font-size:      0.72rem;
    font-weight:    700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom:  0.8rem;
}

/* ── SENTIMENT ── */
.ts-sentiment {
    display:     inline-flex;
    align-items: center;
    gap:         0.35rem;
    padding:     0.3rem 0.75rem;
    border-radius: 999px;
    font-size:   0.76rem;
    font-weight: 500;
    margin-top:  0.4rem;
}
.ts-sentiment.positive { background: rgba(34,211,163,0.12); color: #22d3a3; border: 1px solid rgba(34,211,163,0.25); }
.ts-sentiment.neutral  { background: rgba(107,114,128,0.12); color: #9ca3af; border: 1px solid rgba(107,114,128,0.25); }
.ts-sentiment.negative { background: rgba(239,68,68,0.12);  color: #f87171; border: 1px solid rgba(239,68,68,0.25); }

/* ── QUESTION CARDS ── */
.ts-q-scroll {
    max-height:  260px;
    overflow-y:  auto;
    padding-right: 4px;
}
.ts-q-scroll::-webkit-scrollbar       { width: 4px; }
.ts-q-scroll::-webkit-scrollbar-track { background: transparent; }
.ts-q-scroll::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 4px; }

.ts-q-card {
    background:    var(--bg-card);
    border:        1px solid var(--border);
    border-radius: 8px;
    padding:       8px 10px;
    margin-bottom: 5px;
    font-size:     0.8rem;
}
.ts-q-tech  { font-size: 0.72rem; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase; color: var(--accent-light); margin-bottom: 3px; }
.ts-q-text  { color: var(--text-primary); line-height: 1.45; }
.ts-q-badge { display: inline-block; margin-top: 4px; padding: 2px 6px; border-radius: 4px; font-size: 0.68rem; }
.ts-q-badge.foundational { background: rgba(34,211,163,0.12); color: #22d3a3; }
.ts-q-badge.intermediate { background: rgba(245,158,11,0.12);  color: #f59e0b; }

/* ── ENDED BANNER ── */
.ts-ended {
    background:    rgba(34,211,163,0.1);
    border:        1px solid rgba(34,211,163,0.3);
    border-radius: var(--radius);
    padding:       1rem 1.25rem;
    color:         #22d3a3;
    font-size:     0.93rem;
    text-align:    center;
    margin-top:    1rem;
}

/* ── ANIMATIONS ── */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
</style>
    """, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown("""
        <div class="ts-header">
            <div class="ts-logo">🎯 TalentScout</div>
            <div class="ts-tagline">AI-Powered Technical Hiring Assistant</div>
        </div>
    """, unsafe_allow_html=True)


_STAGE_LABELS = {
    "greeting":       "Welcome",
    "collecting_info":"Gathering Info",
    "tech_stack":     "Tech Stack",
    "questioning":    "Technical Interview",
    "closing":        "Wrapping Up",
    "ended":          "Complete ✓",
}


def render_sidebar() -> None:
    with st.sidebar:

        # ── New Session button ────────────────────────────────────────────
        if st.button("🔄 New Session", use_container_width=True, type="primary"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

        st.markdown("---")

        # ── Stage badge ───────────────────────────────────────────────────
        stage = st.session_state.get("stage", "greeting")
        label = _STAGE_LABELS.get(stage, stage.replace("_", " ").title())
        st.markdown(f'<span class="ts-stage-badge">{label}</span>', unsafe_allow_html=True)

        # ── Overall progress bar ──────────────────────────────────────────
        stage_order = ["greeting", "collecting_info", "tech_stack", "questioning", "closing", "ended"]
        stage_idx   = stage_order.index(stage) if stage in stage_order else 0
        progress_pct = int((stage_idx / (len(stage_order) - 1)) * 100)
        st.progress(progress_pct / 100, text=f"Overall progress: {progress_pct}%")

        st.markdown("---")

        # ── Candidate profile card ────────────────────────────────────────
        candidate = st.session_state.get("candidate", {})
        collected = sum(1 for k, _ in REQUIRED_FIELDS if candidate.get(k))

        st.markdown(
            '<div class="ts-progress-title">📋 Candidate Profile</div>',
            unsafe_allow_html=True
        )
        st.caption(f"{collected} / {len(REQUIRED_FIELDS)} fields collected")

        rows_html = ""
        for key, lbl in REQUIRED_FIELDS:
            val = candidate.get(key)
            if val:
                display = val[:28] + "…" if len(val) > 28 else val
                val_html = f'<span class="ts-field-value">✓ {display}</span>'
            else:
                val_html = '<span class="ts-field-pending">pending</span>'
            rows_html += f'<div class="ts-field-row"><span class="ts-field-label">{lbl}</span>{val_html}</div>'

        st.markdown(
            f'<div class="ts-progress-card">{rows_html}</div>',
            unsafe_allow_html=True
        )

        # ── Sentiment ─────────────────────────────────────────────────────
        scores = st.session_state.get("sentiment_scores", [])
        if scores:
            last    = scores[-1]
            slabel  = last.get("label", "neutral")
            emotion = last.get("emotion", "—")
            emoji   = {"positive": "😊", "neutral": "😐", "negative": "😟"}.get(slabel, "😐")
            st.markdown(
                f'<div class="ts-sentiment {slabel}">{emoji} {emotion.capitalize()}</div>',
                unsafe_allow_html=True
            )
            st.caption(f"Sentiment: **{slabel}**")

        # ── Question tracker ──────────────────────────────────────────────
        questions = st.session_state.get("tech_questions", [])
        q_idx     = st.session_state.get("question_index", 0)

        if questions:
            st.markdown("---")
            st.markdown(
                '<div class="ts-progress-title">❓ Technical Questions</div>',
                unsafe_allow_html=True
            )
            answered = max(0, q_idx - 1)
            st.progress(
                min(answered / len(questions), 1.0),
                text=f"{answered} / {len(questions)} answered"
            )
            st.markdown('<div class="ts-q-scroll">', unsafe_allow_html=True)
            for i, q in enumerate(questions):
                if i < q_idx - 1:
                    prefix = "✅"
                elif i == q_idx - 1:
                    prefix = "▶"
                else:
                    prefix = "○"
                diff = q.get("difficulty", "foundational")
                st.markdown(f"""
                    <div class="ts-q-card">
                        <div class="ts-q-tech">{prefix} {q['technology']}</div>
                        <div class="ts-q-text">{q['question']}</div>
                        <span class="ts-q-badge {diff}">{diff}</span>
                    </div>""",
                    unsafe_allow_html=True
                )
            st.markdown('</div>', unsafe_allow_html=True)

        # ── Tips ──────────────────────────────────────────────────────────
        st.markdown("---")
        st.info("💡 Type **exit** or **bye** at any time to end the session.")


def render_chat_messages() -> None:
    for msg in st.session_state.get("messages", []):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("timestamp"):
                st.markdown(
                    f'<div class="ts-timestamp">{msg["timestamp"]}</div>',
                    unsafe_allow_html=True
                )