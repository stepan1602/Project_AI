import streamlit as st
import requests
import os
import time
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    st.error("Немає GOOGLE_API_KEY у .env")
    st.stop()

def ask_gemini(prompt):
    models = [
        "models/gemini-2.5-flash",
        "models/gemini-2.0-flash",
        "models/gemini-2.5-pro",
        "models/gemini-pro-latest"
    ]

    data = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ]
    }

    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent?key={API_KEY}"

        for attempt in range(3):  # retry
            try:
                response = requests.post(url, json=data)

                if response.status_code == 200:
                    result = response.json()
                    return result["candidates"][0]["content"]["parts"][0]["text"]

                if response.status_code == 503:
                    time.sleep(2 ** attempt)
                    continue

                break

            except Exception:
                break

    return "Сервіс тимчасово недоступний. Спробуй ще раз."


st.title("Your Programming Assistant")

if "chat" not in st.session_state:
    st.session_state.chat = []

for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Напиши запит...")

if prompt:
    st.session_state.chat.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    answer = ask_gemini(prompt)

    st.session_state.chat.append({"role": "assistant", "content": answer})

    with st.chat_message("assistant"):
        st.markdown(answer)