from langgraph.graph import START,END,StateGraph
from typing import TypedDict
from exa_py import Exa
from state import State
import streamlit as st
from models import text_model


exa=Exa(api_key=st.secrets["EXA_API"])


def deepsearch(state:State):

    query = state["messages"][-1].content

    # Start Exa Deep Research
    run = exa.agent.runs.create(
        query=query,
        effort="high"
    )

    # Wait until research is completed
    finished = exa.agent.runs.poll_until_finished(
        run.id
    )

    # Check status
    if finished.status != "completed":
        raise RuntimeError(
            f"Exa research failed: {finished.status}"
        )

    # Get research answer
    research = finished.output

    return {
        "research": str(research)
    }




def llm(state: State):

    prompt = f"""
User question:
{state["text"]}

Deep Research result:
{state["research"]}

Based on the research above, give the user a
clear, accurate and well-structured final answer.
"""

    response = text_model.invoke(prompt)

    return {
        "output": response.content
    }

  
graph=StateGraph(State)

graph.add_node("websearch",deepsearch)
graph.add_node("llm",llm)

graph.add_edge(START,"websearch")
graph.add_edge("websearch","llm")
graph.add_edge("llm",END)

text_to_deep_reserach=graph.compile()

