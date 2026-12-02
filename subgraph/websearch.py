from langgraph.graph import START, END, StateGraph
from langchain_core.messages import HumanMessage, AIMessage
from exa_py import Exa
import streamlit as st

from state import State
from models import text_model


exa = Exa(api_key=st.secrets["EXA_API"])


def websearch(state: State):

    query = state["messages"][-1].content

    response = exa.search(
        query,
        num_results=5
    )

    results = []

    for result in response.results:
        results.append(
            f"Title: {result.title}\n"
            f"URL: {result.url}\n"
            f"Text: {result.text}"
        )

    search_results = "\n\n".join(results)

    return {
        "messages": [
            AIMessage(content=search_results)
        ]
    }


def llm(state: State):

    question = state["messages"][0].content
    search_results = state["messages"][-1].content

    prompt = f"""
You are a helpful research assistant.

Answer the user's question using the web search results provided below.

User question:
{question}

Web search results:
{search_results}

Instructions:
- Give a clear and accurate answer.
- Use the information from the search results.
- Do not make up information.
- Explain the answer in simple language.
- If possible, mention the relevant sources.
"""

    response = text_model.invoke(prompt)

    return {
        "messages": [
            response
        ]
    }


graph = StateGraph(State)

graph.add_node("websearch", websearch)
graph.add_node("llm", llm)

graph.add_edge(START, "websearch")
graph.add_edge("websearch", "llm")
graph.add_edge("llm", END)

text_to_websearch = graph.compile()
