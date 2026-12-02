import streamlit as st

from ui.config.constants import DEFAULT_FILE_PROMPT
from ui.services.file_service import process_uploads, build_message_parts
from ui.state.chat_state import persist_history
from ui.utils.helpers import clean_title


def queue_message(text, upload_files, warnings):
    attachments, doc_blocks, image_uris, file_warnings = process_uploads(upload_files)
    warnings = list(warnings) + file_warnings
    clean_msg = text.strip()

    if not clean_msg and not attachments:
        for w in warnings:
            st.toast(w, icon="⚠️")
        return

    prompt_text = clean_msg or DEFAULT_FILE_PROMPT
    content, kwargs = build_message_parts(prompt_text, doc_blocks, image_uris, attachments)

    thread_id = st.session_state["thread_id"]
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)
    if thread_id not in st.session_state["chat_titles"]:
        fallback = attachments[0]["name"] if attachments else "Voice question"
        st.session_state["chat_titles"][thread_id] = clean_title(clean_msg or fallback)

    st.session_state["message_history"].append(
        {"role": "user", "type": "text", "content": clean_msg, "attachments": list(attachments)}
    )
    persist_history()

    st.session_state["pending"] = {
        "thread_id": thread_id,
        "content": content,
        "kwargs": kwargs,
        "warnings": warnings,
    }
    st.session_state["is_generating"] = True
    st.rerun()
