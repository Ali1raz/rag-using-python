import os
from dotenv import load_dotenv

load_dotenv()

from agent import process_pdf, get_agent
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "uploads")


def ask(query, agent):
    res = agent.invoke({"messages": [{"role": "user", "content": query}]})
    return res["messages"][-1].content


st.subheader("My Agent")

if "is_uploaded" not in st.session_state:
    st.session_state.is_uploaded = False
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "agent" not in st.session_state:
    st.session_state.agent = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "file_name" not in st.session_state:
    st.session_state.file_name = None

if not st.session_state.is_uploaded:
    file = st.file_uploader("upload your pdf", type="pdf", accept_multiple_files=False)

    if file:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, file.name)

        with open(file_path, "wb") as f:
            f.write(file.getvalue())

        vector_store = process_pdf(file_path)

        st.session_state.vector_store = vector_store
        st.session_state.is_uploaded = True
        st.session_state.file_name = file.name
        st.session_state.agent = get_agent(vector_store=vector_store)

        st.rerun()

if st.session_state.is_uploaded and st.session_state.vector_store:
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).markdown(msg["content"])

    query = st.chat_input(f"Ask anything related to {st.session_state.file_name}")

    if query:
        st.chat_message("user").markdown(query)
        st.session_state.messages.append({"role": "user", "content": query})

        answer = ask(query=query, agent=st.session_state.agent)
        st.chat_message("ai").markdown(answer)
        st.session_state.messages.append({"role": "ai", "content": answer})
