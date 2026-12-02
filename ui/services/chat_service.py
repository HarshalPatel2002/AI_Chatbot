from langchain_core.messages import AIMessage, HumanMessage

from ui.config.constants import ROUTER_NODE_NAMES, STAGES
from main import chatbot
from ui.utils.helpers import stage_html, extract_generated_files, extract_image_src, is_router_token, content_to_text

def stream_reply(human_message, config, stage_placeholder, text_placeholder):
    text_chunks = []
    image_src = None
    files = []
    stage = None

    def show_stage(key):
        nonlocal stage
        if key in STAGES and key != stage:
            stage = key
            stage_placeholder.markdown(stage_html(key), unsafe_allow_html=True)

    show_stage("text_to_text")

    for mode, payload in chatbot.stream(
        {"messages": [human_message]},
        config=config,
        stream_mode=["messages", "updates"],
    ):
        if mode == "updates" and isinstance(payload, dict):
            for node_name, update in payload.items():
                if str(node_name).lower() in ROUTER_NODE_NAMES and isinstance(update, dict):
                    route = str(update.get("route", "")).strip().lower()
                    if route in STAGES:
                        show_stage(route)
            continue

        if mode != "messages":
            continue

        chunk, metadata = payload
        inner = str(metadata.get("langgraph_node", "")).lower()
        if inner in ROUTER_NODE_NAMES:
            continue
        if inner in STAGES:
            show_stage(inner)

        if not isinstance(chunk, AIMessage):
            continue

        files.extend(extract_generated_files(chunk))
        src = extract_image_src(chunk)
        if src:
            image_src = src
            continue

        text = content_to_text(chunk.content)
        if not text or (not text_chunks and is_router_token(text)):
            continue

        if not text_chunks and stage == "text_to_text":
            stage_placeholder.empty()
            stage = None

        text_chunks.append(text)
        text_placeholder.markdown("".join(text_chunks) + "▌")

    full_text = "".join(text_chunks)
    if is_router_token(full_text):
        full_text = ""

    if not image_src and not files and not full_text.strip():
        state = chatbot.get_state(config)
        for message in reversed(state.values.get("messages", [])):
            if isinstance(message, HumanMessage):
                break
            if isinstance(message, AIMessage):
                files.extend(extract_generated_files(message))
                src = extract_image_src(message)
                if src:
                    image_src = src
                    break
                text = content_to_text(message.content)
                if text.strip() and not is_router_token(text):
                    full_text = text
                    break

    stage_placeholder.empty()
    text_placeholder.markdown(full_text) if full_text else text_placeholder.empty()

    return {
        "role": "assistant",
        "type": "image" if image_src else "text",
        "content": full_text,
        "image_src": image_src,
        "files": files,
    }
