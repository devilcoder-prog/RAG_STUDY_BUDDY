# src/vector_store.py
import os
from langchain_community.vectorstores import FAISS
from src.embedder import embedding_model

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_PATH = os.path.join(BASE_DIR, "storage", "faiss_index")


def build_vector_store(chunks):
    """
    Builds a FAISS index from a list of Document chunks and saves it to disk.
    """
    vector_store = FAISS.from_documents(chunks, embedding_model)
    vector_store.save_local(INDEX_PATH)
    return vector_store


def load_vector_store():
    """
    Loads a previously saved FAISS index from disk.
    """
    return FAISS.load_local(
        INDEX_PATH,
        embedding_model,
        allow_dangerous_deserialization=True,
    )


def get_retriever(vector_store, k: int = 4):
    """
    Returns a LangChain retriever object — the standard interface
    used later in the Q&A chain to fetch relevant chunks for a query.
    """
    return vector_store.as_retriever(search_kwargs={"k": k})