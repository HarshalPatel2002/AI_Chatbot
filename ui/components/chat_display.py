import html
import inspect

import streamlit as st

from ui.config.constants import AI_TAG_HTML, FILE_ICONS
from ui.utils.helpers import decode_data_uri, file_ext, format_size

DOWNLOAD_IGNORE_SUPPORTED = "on_click" in inspect.signature(st.download_button).parameters

def download_button(label, data, file_name, mime, key):
    kwargs = {"label": label, "data": data, "file_name": file_name, "mime": mime, "key": key}
    if DOWNLOAD_IGNORE_SUPPORTED:
        kwargs["on_click"] = "ignore"
    st.download_button(**kwargs)

def render_user_message(message):
    with st.chat_message("user", avatar="👤", width="stretch"):
        attachments = message.get("attachments") or []
        if attachments:
            cards = []
            for a in attachments:
                if a.get("kind") == "image":
                    data_uri = a.get("data_uri")
                    if not data_uri and a.get("bytes"):
                        import base64
                        mime = a.get("mime") or "image/png"
                        data_uri = f"data:{mime};base64,{base64.b64encode(a['bytes']).decode('ascii')}"
                    if data_uri:
                        cards.append(
                            f'<div class="user-media-card" title="{html.escape(a.get("name", ""))}">'
                            f'<img src="{data_uri}" alt="{html.escape(a.get("name", "image"))}" /></div>'
                        )
                else:
                    ext = html.escape((a.get("ext") or "FILE").upper())
                    icon = FILE_ICONS.get(a.get("ext", ""), "📎")
                    name = html.escape(a.get("name", "File"))
                    cards.append(
                        f'<div class="user-doc-card" title="{name} ({format_size(a.get("size", 0))})">'
                        f'<div class="user-doc-ext">{icon} {ext}</div>'
                        f'<div class="user-doc-name">{name}</div></div>'
                    )
            if cards:
                st.markdown(f'<div class="user-media-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
        if message.get("content"):
            st.markdown(message["content"])

def render_assistant_message(message, key):
    with st.chat_message("assistant", avatar="🤖", width="stretch"):
        st.markdown(AI_TAG_HTML, unsafe_allow_html=True)
        if message.get("content"):
            st.markdown(message["content"])
        if message.get("image_src"):
            data, mime = decode_data_uri(message["image_src"])
            st.markdown('<div class="generated-image-container">', unsafe_allow_html=True)
            st.image(data if data else message["image_src"], caption="FLUX.1-schnell Render", width=540)
            st.markdown("</div>", unsafe_allow_html=True)
            if data:
                ext = (mime or "image/png").split("/")[-1].replace("jpeg", "jpg")
                download_button("⬇ Download Image", data, f"generated-image.{ext}", mime or "image/png", f"{key}_img")
        for idx, item in enumerate(message.get("files") or []):
            ext = file_ext(item["name"])
            icon = FILE_ICONS.get(ext, "📁")
            st.markdown(
                f'<div class="ai-file-card"><span>{icon}</span>'
                f'<span><strong>{html.escape(item["name"])}</strong> '
                f'<span class="chip-size">({ext.upper() or "FILE"} · {format_size(len(item["bytes"]))})</span></span></div>',
                unsafe_allow_html=True,
            )
            download_button(f"⬇ Download {item['name']}", item["bytes"], item["name"], item["mime"], f"{key}_f_{idx}")

def render_welcome():
    st.markdown(
        """
        <div class="empty-container">
            <div class="orb-wrapper">
                <div class="orb-ring"></div>
                <div class="orb-core"></div>
            </div>
            <div class="welcome-heading">
                Welcome to <span class="welcome-brand">Chatbot</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
