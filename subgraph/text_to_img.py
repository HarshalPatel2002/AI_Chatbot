from huggingface_hub import InferenceClient
from typing import TypedDict
from langgraph.graph import START, END, StateGraph
import streamlit as st
import uuid
from state import State


# client = InferenceClient(
#     api_key=st.secrets["HF_TOKEN"]
# )


# def generate_img(state: State):

#     prompt = state["messages"][-1].content

#     image = client.text_to_image(
#         prompt=prompt,
#         model="black-forest-labs/FLUX.1-schnell"
#     )
   
#     path = f"output_{uuid.uuid4().hex}.png"

#     image.save(path)

#     return {
#         "img": path
#     }

import uuid
from models import img_model


def generate_img(state: State):
    prompt = state["messages"][-1].content

    img_bytes = img_model.generate(prompt=prompt)

    path = f"output_{uuid.uuid4().hex}.png"
    with open(path, "wb") as f:
        f.write(img_bytes)

    return {
        "img": path
    }


graph = StateGraph(State)

graph.add_node("generate_img", generate_img)

graph.add_edge(START, "generate_img")
graph.add_edge("generate_img", END)

text_to_img = graph.compile()
