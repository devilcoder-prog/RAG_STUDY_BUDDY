# src/chunker.py
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_documents(documents, chunk_size: int = 1500, chunk_overlap: int = 200):
    """
    Splits a list of LangChain Documents into smaller Document chunks,
    preserving metadata (source, page) on each resulting chunk.

    chunk_size / chunk_overlap are measured in CHARACTERS, not words.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],  # tries these in priority order
    )
    return splitter.split_documents(documents)