import uuid

import streamlit as st

from chat_storage.storage_service import delete_thread_from_disk, load_history, save_history


def generate_thread_id():
    return str(uuid.uuid4())


def activate_thread(thread_id):
    st.session_state["thread_id"] = thread_id
    st.session_state["message_history"] = st.session_state["thread_histories"].setdefault(thread_id, [])


def reset_chat():
    st.session_state["is_generating"] = False
    st.session_state["pending"] = None
    activate_thread(generate_thread_id())


def persist_history():
    save_history(
        st.session_state["chat_threads"],
        st.session_state["chat_titles"],
        st.session_state["thread_histories"],
    )


def delete_thread(thread_id):
    delete_thread_from_disk(
        thread_id,
        st.session_state["chat_threads"],
        st.session_state["chat_titles"],
        st.session_state["thread_histories"],
    )
    if st.session_state.get("thread_id") == thread_id:
        remaining = st.session_state["chat_threads"]
        if remaining:
            activate_thread(remaining[-1])
        else:
            reset_chat()


def init_state():
    if "history_loaded_from_disk" not in st.session_state:
        saved_threads, saved_titles, saved_histories = load_history()
        st.session_state["chat_threads"] = saved_threads
        st.session_state["chat_titles"] = saved_titles
        st.session_state["thread_histories"] = saved_histories
        st.session_state["history_loaded_from_disk"] = True

    defaults = {
        "thread_histories": {},
        "chat_threads": [],
        "chat_titles": {},
        "is_generating": False,
        "pending": None,
        "last_voice_id": None,
        "user": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "thread_id" not in st.session_state:
        st.session_state["thread_id"] = generate_thread_id()
    if "message_history" not in st.session_state:
        activate_thread(st.session_state["thread_id"])
