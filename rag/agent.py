import streamlit as st
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore, VectorStore
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain.tools import tool
from langchain.agents import create_agent

SYSTEM_PROMPT = """
            always get context using get_context tool from the user uploaded document for user question.
            give short answers, If you could not find any information from context,
            simply say i don\'nt know.
        """


def process_pdf(path) -> VectorStore:
    print("Process Started")
    docs = PyMuPDFLoader(file_path=path).load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=150)

    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = InMemoryVectorStore.from_documents(
        documents=chunks, embedding=embeddings
    )

    return vector_store


def get_agent(vector_store: VectorStore):
    llm = ChatGroq(model="openai/gpt-oss-20b")

    @tool
    def get_context(query) -> dict:
        """get context from uploaded pdf document"""
        documents = vector_store.similarity_search(query, k=4)

        context = ""
        for doc in documents:
            context += doc.page_content + "\n"

        return {"context": context, "question": query}

    agent = create_agent(model=llm, tools=[get_context], system_prompt=SYSTEM_PROMPT)
    return agent
