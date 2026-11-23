from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_groq import ChatGroq

from pathlib import Path

def process_pdf(path):
    docs = PyMuPDFLoader(file_path=path).load()

    print(f"Loaded PDF ${len(docs)} pages")

    splitter = RecursiveCharacterTextSplitter(chunk_size=60, chunk_overlap=10)
    chunks = splitter.split_documents(docs)

    print("Created chunks")

    embeddings = HuggingFaceEmbeddings(
        model_name = "sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = InMemoryVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    print("Created vector store")

    return vector_store


PDF_PATH = Path(__file__).resolve().parent / "handbook.pdf"

vector_store = process_pdf(str(PDF_PATH))

llm = ChatGroq(model="openai/gpt-oss-20b")


def ask(query):
    docs = vector_store.similarity_search(query)

    context = ''

    for doc in docs:
        context += doc.page_content + "\n"

    prompt = f"""
        Always generate short answer for user question based on the context, if no context say i dont know.

        Question: ${query}

        Context: ${context}
    """

    res = llm.invoke(prompt)

    return res.content

while True:
    query = input("User: ")
    if query.lower() == "quit":
        break

    res = ask(query)
    print(f"AI: ${res}")
