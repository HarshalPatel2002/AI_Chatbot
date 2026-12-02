import streamlit as st
from langchain_core.messages import HumanMessage

from main import chatbot

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.components.chat_display import render_user_message, render_assistant_message, render_welcome
# from ui.components.login import login_dialog  # Uncomment when enabling login later
from ui.components.sidebar import render_sidebar
from ui.components.voice_input import voice_mic
from ui.config.constants import ACCEPTED_FILE_TYPES, AI_TAG_HTML
from ui.services.chat_service import stream_reply
from ui.services.message_service import queue_message
from ui.state.chat_state import init_state, persist_history
from ui.styles.custom_css import inject_custom_css
from ui.utils.helpers import parse_submission

init_state()

inject_custom_css()

render_sidebar()

voice_value = voice_mic(disabled=st.session_state["is_generating"], key="voice_mic", default=None)

if st.session_state["message_history"]:
    for idx, msg in enumerate(st.session_state["message_history"]):
        if msg["role"] == "user":
            render_user_message(msg)
        else:
            render_assistant_message(msg, key=f"dl_{st.session_state['thread_id']}_{idx}")
else:
    render_welcome()

user_input = st.chat_input(
    "Thinking..." if st.session_state["is_generating"] else "Ask anything...",
    key="main_chat_input",
    accept_file="multiple",
    file_type=ACCEPTED_FILE_TYPES,
    disabled=st.session_state["is_generating"],
)

if user_input:
    text, files = parse_submission(user_input)
    if text or files:
        queue_message(text, files, [])

if isinstance(voice_value, dict) and voice_value.get("id"):
    if voice_value["id"] != st.session_state["last_voice_id"]:
        st.session_state["last_voice_id"] = voice_value["id"]
        if not st.session_state["is_generating"]:
            spoken_text = (voice_value.get("text") or "").strip()
            if spoken_text:
                queue_message(spoken_text, [], [])

if st.session_state["is_generating"]:
    pending = st.session_state.get("pending")
    if pending:
        for w in pending["warnings"]:
            st.toast(w, icon="⚠️")
        config = {"configurable": {"thread_id": pending["thread_id"]}}
        human_msg = HumanMessage(content=pending["content"], additional_kwargs=pending["kwargs"])

        with st.chat_message("assistant", avatar="🤖", width="stretch"):
            st.markdown(AI_TAG_HTML, unsafe_allow_html=True)
            stage_ph = st.empty()
            text_ph = st.empty()
            try:
                reply = stream_reply(human_msg, config, stage_ph, text_ph)
            except Exception as exc:
                stage_ph.empty()
                reply = {
                    "role": "assistant",
                    "type": "text",
                    "content": f"⚠️ `{type(exc).__name__}: {exc}`",
                    "image_src": None,
                    "files": [],
                }
            finally:
                st.session_state["is_generating"] = False
                st.session_state["pending"] = None

        st.session_state["thread_histories"].setdefault(pending["thread_id"], []).append(reply)
        persist_history()
    else:
        st.session_state["is_generating"] = False
    st.rerun()
