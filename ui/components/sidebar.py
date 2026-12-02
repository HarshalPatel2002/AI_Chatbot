import streamlit as st

# from ui.components.login import login_dialog  # Uncomment when enabling login later
from ui.state.chat_state import reset_chat, activate_thread, delete_thread


def render_sidebar():
    generating = st.session_state["is_generating"]

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-core"></div>
            <div>
                <div class="brand-text-title">Chatbot</div>
                <div class="brand-text-sub">AI Assistant</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.button("+ New Conversation", key="new_chat", on_click=reset_chat, disabled=generating)

    st.sidebar.markdown(
        "<div style='margin-top: 22px; margin-bottom: 10px; font-size: 0.72rem; font-weight: 700; color: #64748B; letter-spacing: 0.1em; text-transform: uppercase;'>Conversation History</div>",
        unsafe_allow_html=True,
    )

    for thread_id in reversed(st.session_state["chat_threads"]):
        title = st.session_state["chat_titles"].get(thread_id, "New Chat")
        prefix = "🔹 " if thread_id == st.session_state["thread_id"] else "💬 "
        col_thread, col_del = st.sidebar.columns([0.82, 0.18], gap="small")
        with col_thread:
            st.button(
                f"{prefix}{title}",
                key=f"thread_{thread_id}",
                on_click=activate_thread,
                args=(thread_id,),
                disabled=generating,
            )
        with col_del:
            st.button(
                "",
                icon=":material/delete:",
                key=f"del_{thread_id}",
                help="Delete conversation",
                on_click=delete_thread,
                args=(thread_id,),
                disabled=generating,
            )

    # --- Login Dock (Commented out so you can re-enable it later without deleting login.py) ---
    # user = st.session_state.get("user")
    # login_label = f"👤 {user['email']}" if user else "🔐 Login"
    # with st.sidebar.container(key="login_dock"):
    #     if st.button(login_label, key="login_btn", disabled=generating):
    #         login_dialog()
