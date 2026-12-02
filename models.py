# from langchain_huggingface import ChatHuggingFace,HuggingFaceEndpoint
# from huggingface_hub import InferenceClient


# llm = HuggingFaceEndpoint(
#     repo_id='Qwen/Qwen3.8-27B',
#     task='text-generation',
#     huggingfacehub_api_token="",
#     max_new_tokens=100
# )

# text_model=ChatHuggingFace(llm=llm)

# from langchain_groq import ChatGroq
# text_model = ChatGroq(
#     api_key="",
#     # model="openai/gpt-oss-20b",
#     model="Qwen/Qwen3.8-27B",
#     temperature=0.7
# )


import base64
import requests
import streamlit as st


class CloudflareImageModel:
    def __init__(self, model: str = "@cf/black-forest-labs/flux-1-schnell"):
        self.account_id = st.secrets["CF_ACCOUNT_ID"]
        self.api_token = st.secrets["CF_API_TOKEN"]
        self.url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model}"

    def generate(self, prompt: str, steps: int = 4) -> bytes:
        headers = {"Authorization": f"Bearer {self.api_token}"}
        payload = {"prompt": prompt, "steps": steps}
        response = requests.post(self.url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        img_b64 = response.json()["result"]["image"]
        return base64.b64decode(img_b64)


img_model = CloudflareImageModel()



import streamlit as st
from langchain_cloudflare.chat_models import ChatCloudflareWorkersAI

text_model = ChatCloudflareWorkersAI(
    account_id=st.secrets["CF_ACCOUNT_ID"],
    api_token=st.secrets["CF_API_TOKEN"],
    # model="@cf/openai/gpt-oss-20b",
    model="@cf/qwen/qwen3.8-27b",
    temperature=0.7,
)

