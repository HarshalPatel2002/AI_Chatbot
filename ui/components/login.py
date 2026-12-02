import html

import streamlit as st

@st.dialog("Account Login")
def login_dialog():
    user = st.session_state.get("user")
    if user:
        st.markdown(f"Signed in as **{html.escape(str(user.get('email', 'user')))}**")
        if st.button("Log out", key="logout_btn"):
            st.session_state["user"] = None
            st.rerun()
        return

    email = st.text_input("Email", key="login_email", placeholder="you@example.com")
    password = st.text_input("Password", key="login_password", type="password")
    if st.button("Sign in", key="login_submit", type="primary"):
        if email and password:
            st.session_state["user"] = {"email": email}
            st.rerun()
        else:
            st.warning("Enter your email and password.")
