from langgraph.graph import StateGraph, START, END
import streamlit as st
from state import State
from models import text_model


def chat_node(state: State):
 
    # user_input = state["messages"][-1].content
    
    response = text_model.invoke(state["messages"])

    return {"messages": [response]}


graph = StateGraph(State)

graph.add_node("chat_node", chat_node)

graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

Text_to_text = graph.compile()