"""
utils/session.py
Manages Streamlit session state for TalentScout chatbot.
"""

import streamlit as st

STAGE_GREETING    = "greeting"
STAGE_COLLECTING  = "collecting_info"
STAGE_TECH_STACK  = "tech_stack"
STAGE_QUESTIONING = "questioning"
STAGE_CLOSING     = "closing"
STAGE_ENDED       = "ended"

REQUIRED_FIELDS = [
    ("full_name",        "Full Name"),
    ("email",            "Email Address"),
    ("phone",            "Phone Number"),
    ("experience",       "Years of Experience"),
    ("desired_position", "Desired Position(s)"),
    ("location",         "Current Location"),
    ("tech_stack",       "Tech Stack"),
]

EXIT_KEYWORDS = {"exit", "quit", "bye", "goodbye", "end", "stop", "done", "close"}


def initialize_session() -> None:
    defaults = {
        "messages":         [],
        "greeted":          False,
        "stage":            STAGE_GREETING,
        "field_index":      0,
        "candidate":        {},
        "tech_questions":   [],
        "question_index":   0,
        "tech_answers":     [],
        "llm_history":      [],
        "sentiment_scores": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_conversation_ended() -> bool:
    return st.session_state.get("stage") == STAGE_ENDED

def advance_field() -> None:
    st.session_state.field_index += 1

def current_field():
    idx = st.session_state.field_index
    if idx < len(REQUIRED_FIELDS):
        return REQUIRED_FIELDS[idx]
    return None

def store_field_value(value: str) -> None:
    field = current_field()
    if field:
        key, _ = field
        st.session_state.candidate[key] = value.strip()
        advance_field()

def all_fields_collected() -> bool:
    return st.session_state.field_index >= len(REQUIRED_FIELDS)