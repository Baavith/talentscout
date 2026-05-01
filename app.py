"""
TalentScout - AI-Powered Hiring Assistant Chatbot
Main Streamlit application entry point.
"""

import streamlit as st
from utils.session import initialize_session, is_conversation_ended
from utils.ui import apply_custom_css, render_header, render_sidebar, render_chat_messages, get_timestamp
from utils.chat import process_user_input, get_greeting_message

st.set_page_config(
    page_title="TalentScout | AI Hiring Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_css()
initialize_session()

if not st.session_state.greeted:
    greeting = get_greeting_message()
    st.session_state.messages.append({
        "role": "assistant",
        "content": greeting,
        "timestamp": get_timestamp(),
    })
    st.session_state.greeted = True

render_header()
render_sidebar()

chat_col, _ = st.columns([3, 1])

with chat_col:
    render_chat_messages()

    ended = is_conversation_ended()

    if ended:
        st.markdown(
            '<div class="ts-ended">✅ Screening complete! '
            'Click <b>🔄 New Session</b> in the sidebar to start again.</div>',
            unsafe_allow_html=True,
        )
    else:
        user_input = st.chat_input("Type your response here…", key="chat_input")

        if user_input:
            st.session_state.messages.append({
                "role": "user",
                "content": user_input,
                "timestamp": get_timestamp(),
            })
            with st.spinner("TalentScout is thinking…"):
                response = process_user_input(user_input)
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "timestamp": get_timestamp(),
            })
            st.rerun()