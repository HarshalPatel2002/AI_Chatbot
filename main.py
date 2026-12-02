# import streamlit as st
# from langgraph.checkpoint.memory import MemorySaver
# from langgraph.graph import END, START, StateGraph

# from models import text_model
# from state import State
# from subgraph.deep_research import text_to_deep_reserach
# from subgraph.text_to_img import text_to_img
# from subgraph.text_to_text import Text_to_text
# from subgraph.websearch import text_to_websearch


# def router(state: State):
#     last_message = state["messages"][-1]
#     text = (
#         last_message.content
#         if hasattr(last_message, "content")
#         else str(last_message)
#     )

#     prompt = f"""
# You are a request router.

# Choose exactly ONE of these categories:

# normal
# text_to_text
# text_to_image
# web_search
# deep_research

# User request:
# {text}

# Rules:

# normal:
# - Casual conversation
# - Greetings
# - Simple questions

# text_to_text:
# - Rewrite
# - Translate
# - Summarize
# - Explain
# - Generate or modify text

# text_to_image:
# - User wants to create, generate, draw,
#   or visualize an image

# web_search:
# - User needs current information
# - User asks to search the web
# - User asks about recent events

# deep_research:
# - User wants detailed research
# - Comparison requiring multiple sources
# - Complex investigation
# - Comprehensive analysis

# Return ONLY the category name.
# """

#     response = text_model.invoke(prompt)
#     route = response.content.strip().lower()

#     return {"route": route}


# def route_to_graph(state: State):
#     # Safely get route from state, defaulting to "text_to_text"
#     route = state.get("route", "text_to_text")

#     # Normalize category fallback
#     if route == "normal":
#         return "text_to_text"

#     # Map directly to the graph node string names
#     valid_routes = ["text_to_text", "text_to_image", "web_search", "deep_research"]
#     return route if route in valid_routes else "text_to_text"


# # Main graph
# graph = StateGraph(State)

# graph.add_node("router", router)
# graph.add_node("text_to_text", Text_to_text)
# graph.add_node("text_to_image", text_to_img)
# graph.add_node("web_search", text_to_websearch)
# graph.add_node("deep_research", text_to_deep_reserach)

# graph.add_edge(START, "router")

# graph.add_conditional_edges(
#     "router",
#     route_to_graph,
#     {
#         "text_to_text": "text_to_text",
#         "text_to_image": "text_to_image",
#         "web_search": "web_search",
#         "deep_research": "deep_research",
#     },
# )

# graph.add_edge("text_to_text", END)
# graph.add_edge("text_to_image", END)
# graph.add_edge("web_search", END)
# graph.add_edge("deep_research", END)

# # Checkpointer
# checkpointer = MemorySaver()

# chatbot = graph.compile(checkpointer=checkpointer)


import re

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from models import text_model
from state import State
from subgraph.deep_research import text_to_deep_reserach
from subgraph.text_to_img import text_to_img
from subgraph.text_to_text import Text_to_text
from subgraph.websearch import text_to_websearch

VALID_ROUTES = ("normal", "text_to_text", "text_to_image", "web_search", "deep_research")

# Only the beginning of the message is shown to the router. The user's own
# instruction always comes first; attached document text is appended after it.
ROUTER_CONTEXT_CHARS = 1500


def _message_text(content) -> str:
    """Flatten str / multimodal list content into plain text (images become a short note)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        has_image = False
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                if part.get("type") == "text":
                    parts.append(part.get("text", ""))
                elif part.get("type") in ("image_url", "image"):
                    has_image = True
        text = "\n".join(p for p in parts if p)
        if has_image:
            text += "\n[The user attached an image.]"
        return text
    return str(content)


def _parse_route(raw: str) -> str:
    """Extract a valid category from the model output, defaulting to text_to_text."""
    match = re.search(
        r"text_to_image|text_to_text|web_search|deep_research|normal",
        (raw or "").strip().lower(),
    )
    return match.group(0) if match else "text_to_text"


def router(state: State):
    last_message = state["messages"][-1]
    content = last_message.content if hasattr(last_message, "content") else last_message
    full_text = _message_text(content)

    additional_kwargs = getattr(last_message, "additional_kwargs", {}) or {}
    has_attachments = bool(additional_kwargs.get("attachments")) or (
        "[Attached File:" in full_text
    )
    text = full_text[:ROUTER_CONTEXT_CHARS]

    attachment_rule = ""
    if has_attachments:
        attachment_rule = """
Attachment rule:
- The user attached file(s). Unless the request explicitly asks to generate or
  draw a NEW image, or explicitly asks to search the web, choose text_to_text.
"""

    prompt = f"""
You are a request router.

Choose exactly ONE of these categories:

normal
text_to_text
text_to_image
web_search
deep_research

User request:
{text}

Rules:

normal:
- Casual conversation
- Greetings
- Simple questions

text_to_text:
- Rewrite
- Translate
- Summarize
- Explain
- Generate or modify text
- Analyze attached documents or images

text_to_image:
- User wants to create, generate, draw,
  or visualize an image

web_search:
- User needs current information
- User asks to search the web
- User asks about recent events

deep_research:
- User wants detailed research
- Comparison requiring multiple sources
- Complex investigation
- Comprehensive analysis
{attachment_rule}
Return ONLY the category name.
"""

    response = text_model.invoke(prompt)
    route = _parse_route(_message_text(response.content))

    # Attached file/image context lives in the message itself, which only the
    # text node (or an explicit image/web request) will use correctly.
    if has_attachments and route not in ("text_to_image", "web_search"):
        route = "text_to_text"

    return {"route": route}


def route_to_graph(state: State):
    # Safely get route from state, defaulting to "text_to_text"
    route = state.get("route", "text_to_text")

    # Normalize category fallback
    if route == "normal":
        return "text_to_text"

    # Map directly to the graph node string names
    valid_routes = ["text_to_text", "text_to_image", "web_search", "deep_research"]
    return route if route in valid_routes else "text_to_text"


# Main graph
graph = StateGraph(State)

graph.add_node("router", router)
graph.add_node("text_to_text", Text_to_text)
graph.add_node("text_to_image", text_to_img)
graph.add_node("web_search", text_to_websearch)
graph.add_node("deep_research", text_to_deep_reserach)

graph.add_edge(START, "router")

graph.add_conditional_edges(
    "router",
    route_to_graph,
    {
        "text_to_text": "text_to_text",
        "text_to_image": "text_to_image",
        "web_search": "web_search",
        "deep_research": "deep_research",
    },
)

graph.add_edge("text_to_text", END)
graph.add_edge("text_to_image", END)
graph.add_edge("web_search", END)
graph.add_edge("deep_research", END)

# Checkpointer
checkpointer = MemorySaver()

chatbot = graph.compile(checkpointer=checkpointer)