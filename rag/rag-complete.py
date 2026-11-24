import hashlib
import os
import tempfile

from dotenv import load_dotenv

load_dotenv()  # needs GROQ_API_KEY in .env

import streamlit as st
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

SYSTEM_PROMPT = (
    "You answer questions using only the provided context. "
    "Keep answers short and direct. "
    'If the answer is not in the context, reply exactly: "I don\'t know."'
)


# ---------- cached resources (loaded once, not on every rerun) ----------
@st.cache_resource(show_spinner="Loading embedding model...")
def get_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


@st.cache_resource
def get_llm():
    return ChatGroq(model="openai/gpt-oss-20b", temperature=0)


@st.cache_resource(show_spinner=False, max_entries=5)
def build_index(file_bytes: bytes):
    """Build a vector store from PDF bytes. Cached by file content."""
    # PyMuPDFLoader needs a path, so use a temp file instead of saving uploads permanently
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    try:
        docs = PyMuPDFLoader(file_path=tmp_path).load()
    finally:
        os.unlink(tmp_path)

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = [c for c in splitter.split_documents(docs) if c.page_content.strip()]
    if not chunks:
        return None, len(docs), 0  # likely a scanned PDF with no text layer

    store = InMemoryVectorStore.from_documents(
        documents=chunks, embedding=get_embeddings()
    )
    return store, len(docs), len(chunks)


# ---------- RAG logic ----------
def retrieve(store, query, k):
    return store.similarity_search(query, k=k)


def stream_answer(query, docs):
    context = "\n\n".join(d.page_content for d in docs)
    messages = [
        ("system", SYSTEM_PROMPT),
        ("human", f"Context:\n{context}\n\nQuestion: {query}"),
    ]
    for chunk in get_llm().stream(messages):
        if chunk.content:
            yield chunk.content


def render_sources(docs):
    with st.expander("Sources"):
        for d in docs:
            page = d.metadata.get("page", 0) + 1
            st.markdown(f"**Page {page}**")
            st.caption(
                d.page_content[:300] + ("..." if len(d.page_content) > 300 else "")
            )


# ---------- UI ----------
def main():
    st.set_page_config(page_title="RAG PDF QA", page_icon="📄")
    st.title("📄 RAG PDF QA")

    if not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is not set. Add it to your .env file and restart.")
        st.stop()

    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("file_id", None)

    with st.sidebar:
        uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
        k = st.slider("Chunks to retrieve", 2, 10, 4)
        if st.button("Clear chat"):
            st.session_state.messages = []
            st.rerun()

    if uploaded is None:
        st.info("Upload a PDF in the sidebar to get started.")
        st.stop()

    file_bytes = uploaded.getvalue()
    file_id = hashlib.sha256(file_bytes).hexdigest()

    # New file -> reset chat
    if st.session_state.file_id != file_id:
        st.session_state.file_id = file_id
        st.session_state.messages = []

    with st.spinner("Processing PDF..."):
        try:
            store, n_pages, n_chunks = build_index(file_bytes)
        except Exception as e:
            st.error(f"Could not read this PDF: {e}")
            st.stop()

    if store is None:
        st.error("No text found. This may be a scanned PDF that needs OCR.")
        st.stop()

    st.sidebar.success(f"{uploaded.name}\n\n{n_pages} pages, {n_chunks} chunks")

    # Replay history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    query = st.chat_input("Ask a question about the PDF")
    if query:
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            try:
                docs = retrieve(store, query, k)
                answer = st.write_stream(stream_answer(query, docs))
                render_sources(docs)
            except Exception as e:
                answer = f"Error: {e}"
                st.error(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    main()
