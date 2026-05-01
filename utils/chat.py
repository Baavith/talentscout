"""
utils/chat.py
Core chatbot logic — LLM calls and conversation state machine.
Uses Groq (free tier) — llama-3.3-70b-versatile model.
"""

import json
import os
import re
import streamlit as st

from utils.session import (
    STAGE_GREETING, STAGE_COLLECTING, STAGE_TECH_STACK,
    STAGE_QUESTIONING, STAGE_CLOSING, STAGE_ENDED,
    EXIT_KEYWORDS, all_fields_collected, current_field, store_field_value,
)
from utils.prompts import (
    SYSTEM_PROMPT, GREETING_PROMPT,
    build_field_prompt, build_tech_questions_prompt,
    build_question_delivery_prompt, build_fallback_prompt,
    build_closing_prompt, build_sentiment_prompt,
)


def _get_client():
    """Return a configured Groq client."""
    try:
        from groq import Groq
    except ImportError:
        st.error("Run: pip install groq")
        st.stop()

    api_key = (
        st.secrets.get("GROQ_API_KEY")
        or os.environ.get("GROQ_API_KEY")
    )
    if not api_key:
        st.error("No Groq API key found. Add GROQ_API_KEY to .streamlit/secrets.toml")
        st.stop()

    from groq import Groq
    return Groq(api_key=api_key)


def _call_llm(user_message: str, temperature: float = 0.7) -> str:
    """Send a message to Groq and return the response text."""
    client   = _get_client()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += st.session_state.llm_history
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=temperature,
        max_tokens=1024,
    )

    assistant_text = response.choices[0].message.content
    st.session_state.llm_history.append({"role": "user",      "content": user_message})
    st.session_state.llm_history.append({"role": "assistant", "content": assistant_text})
    return assistant_text


def _analyse_sentiment(text: str) -> dict:
    """Lightweight sentiment analysis. Falls back gracefully."""
    try:
        client   = _get_client()
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": build_sentiment_prompt(text)}],
            temperature=0.0,
            max_tokens=100,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"^```[a-z]*\n?", "", raw, flags=re.IGNORECASE)
        raw = re.sub(r"\n?```$",       "", raw, flags=re.IGNORECASE)
        return json.loads(raw)
    except Exception:
        return {"score": 0.0, "label": "neutral", "emotion": "unknown"}


def get_greeting_message() -> str:
    """Generate and return the opening greeting."""
    st.session_state.stage = STAGE_GREETING
    greeting = _call_llm(GREETING_PROMPT, temperature=0.8)
    st.session_state.stage = STAGE_COLLECTING
    return greeting


def _generate_tech_questions(tech_stack: str) -> list[dict]:
    """Ask Groq to produce structured JSON technical questions."""
    client   = _get_client()
    name     = st.session_state.candidate.get("full_name", "the candidate")
    prompt   = build_tech_questions_prompt(tech_stack, name)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=2048,
    )
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```[a-z]*\n?", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\n?```$",       "", raw, flags=re.IGNORECASE)
    return json.loads(raw)


def _contains_exit_keyword(text: str) -> bool:
    words = set(re.findall(r"\w+", text.lower()))
    return bool(words & EXIT_KEYWORDS)


def process_user_input(user_input: str) -> str:
    """Route user input through the state machine and return assistant response."""
    sentiment = _analyse_sentiment(user_input)
    st.session_state.sentiment_scores.append(sentiment)

    if _contains_exit_keyword(user_input):
        return _handle_exit()

    stage = st.session_state.stage

    if stage == STAGE_COLLECTING:
        return _handle_collecting(user_input)
    elif stage == STAGE_TECH_STACK:
        return _handle_tech_stack(user_input)
    elif stage == STAGE_QUESTIONING:
        return _handle_questioning(user_input)
    elif stage == STAGE_CLOSING:
        st.session_state.stage = STAGE_ENDED
        return _call_llm(build_closing_prompt(st.session_state.candidate))
    else:
        return _call_llm(build_fallback_prompt(user_input, stage))


def _handle_collecting(user_input: str) -> str:
    field = current_field()
    if field is None:
        st.session_state.stage = STAGE_TECH_STACK
        return _start_tech_stack_phase()

    key, label = field

    if key == "email" and "@" not in user_input:
        return _call_llm(
            f'The candidate provided "{user_input}" as their email but it does not look valid. '
            "Politely ask them to provide a valid email address."
        )
    if key == "phone" and len(re.sub(r"\D", "", user_input)) < 7:
        return _call_llm(
            f'The candidate provided "{user_input}" as their phone number but it seems too short. '
            "Politely ask for a valid phone number."
        )

    store_field_value(user_input)

    if all_fields_collected():
        tech_stack = st.session_state.candidate.get("tech_stack", "")
        if not tech_stack or len(tech_stack.strip()) < 3:
            st.session_state.stage = STAGE_TECH_STACK
            return _call_llm(
                "The candidate provided a very brief tech stack. Ask them to elaborate — "
                "list specific programming languages, frameworks, databases, and tools they use."
            )
        else:
            return _transition_to_questioning()
    else:
        next_field = current_field()
        if next_field is None:
            return _transition_to_questioning()
        _, next_label = next_field
        return _call_llm(build_field_prompt(next_label, st.session_state.candidate, user_input))


def _handle_tech_stack(user_input: str) -> str:
    st.session_state.candidate["tech_stack"] = user_input.strip()
    return _transition_to_questioning()


def _handle_questioning(user_input: str) -> str:
    questions = st.session_state.tech_questions
    idx       = st.session_state.question_index

    if idx > 0:
        st.session_state.tech_answers.append({
            "question":   questions[idx - 1]["question"],
            "technology": questions[idx - 1]["technology"],
            "answer":     user_input,
        })

    if idx >= len(questions):
        st.session_state.stage = STAGE_CLOSING
        return _call_llm(build_closing_prompt(st.session_state.candidate))

    question = questions[idx]
    st.session_state.question_index += 1
    return _call_llm(build_question_delivery_prompt(
        question=question,
        question_number=idx + 1,
        total_questions=len(questions),
        previous_answer=user_input if idx > 0 else None,
    ))


def _start_tech_stack_phase() -> str:
    st.session_state.stage = STAGE_TECH_STACK
    return _call_llm(
        "All basic information has been collected. Now ask the candidate to describe their "
        "complete tech stack — programming languages, frameworks, databases, DevOps tools, "
        "and any other technologies they work with. Encourage them to be specific."
    )


def _transition_to_questioning() -> str:
    tech_stack = st.session_state.candidate.get("tech_stack", "")
    name       = st.session_state.candidate.get("full_name", "there")

    try:
        questions = _generate_tech_questions(tech_stack)
    except Exception:
        questions = _fallback_questions(tech_stack)

    st.session_state.tech_questions = questions
    st.session_state.question_index = 1
    st.session_state.stage          = STAGE_QUESTIONING

    total = len(questions)
    return _call_llm(
        f"Thank {name} for sharing their details. Inform them you will now ask "
        f"{total} technical questions about their tech stack ({tech_stack}). "
        f"Then ask the first question: \"{questions[0]['question']}\" "
        f"(Technology: {questions[0]['technology']}). Be encouraging and professional."
    )


def _handle_exit() -> str:
    st.session_state.stage = STAGE_ENDED
    name = st.session_state.candidate.get("full_name", "there")
    return _call_llm(
        f"The candidate ({name}) wants to end the conversation early. "
        "Acknowledge this warmly, thank them for their time, and let them know "
        "they can restart the session anytime. Keep it to 2-3 sentences."
    )


def _fallback_questions(tech_stack: str) -> list[dict]:
    technologies = [t.strip() for t in re.split(r"[,;/\n]", tech_stack) if t.strip()][:5]
    questions = []
    for tech in technologies:
        questions.append({"technology": tech, "question": f"Can you explain what {tech} is and how you have used it in a project?", "difficulty": "foundational"})
        questions.append({"technology": tech, "question": f"Describe a challenging problem you solved using {tech}.", "difficulty": "intermediate"})
    return questions or [
        {"technology": "General", "question": "Tell me about your most recent technical project.", "difficulty": "foundational"},
        {"technology": "General", "question": "What programming paradigms are you most comfortable with?", "difficulty": "foundational"},
    ]