import streamlit as st
import requests

API_URL = "http://supervisor:8000/chat"

st.set_page_config(page_title="MDBank - Assistente Virtual", page_icon=":bank:", layout="wide")

st.title("MDBank - Assistente")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Digite sua pergunta aqui...")

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    payload = {
        "message": user_input,
        "session_id": st.session_state.get("session_id", ""),
        "client_id": st.session_state.get("client_id", "")
    }

    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            response = requests.post(API_URL, json=payload)

            if response.status_code == 200:
                data = response.json()
                resposta = data.get("response", "Desculpe, não consegui entender sua solicitação.")
            else:
                resposta = "Erro ao chamar a API"

        st.markdown(resposta)

    st.session_state.messages.append({"role": "assistant", "content": resposta})
    