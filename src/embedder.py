# src/embedder.py
from langchain_huggingface import HuggingFaceEmbeddings

# Loaded once, reused everywhere. Same underlying model as before
# (all-MiniLM-L6-v2), just wrapped in LangChain's expected interface.
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Converts a list of text strings into a list of embedding vectors.
    """
    embeddings = _model.encode(texts, show_progress_bar=True)
    return embeddings.tolist()


def embed_query(query: str) -> list[float]:
    """
    Embeds a single query string (same model, same vector space
    as the document chunks, so they're directly comparable).
    """
    return _model.encode([query])[0].tolist()