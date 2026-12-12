# src/pipeline.py
import os
from src.loader import load_directory
from src.chunker import chunk_documents
from src.vector_store import build_vector_store, load_vector_store, get_retriever
from src.qa import build_qa_chain, ask_question
from src.quiz_generator import generate_flashcards_for_chunks
from src.spaced_repetition import sm2
from src.db import (
    init_db,
    add_flashcards,
    get_due_cards,
    update_card_after_review,
    get_progress_stats,
    clear_all_flashcards,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")


def setup():
    """
    Call once at app startup. Ensures DB tables exist.
    """
    init_db()


def save_uploaded_files(uploaded_files):
    """
    Saves uploaded file objects (from Streamlit's file_uploader) to data/raw/.
    Kept here, not in app.py, so app.py doesn't need to know the raw folder path.
    """
    for file in uploaded_files:
        save_path = os.path.join(RAW_DIR, file.name)
        with open(save_path, "wb") as f:
            f.write(file.getbuffer())


def process_documents():
    """
    Full ingestion pipeline: load everything in data/raw -> chunk -> embed -> index.
    Returns (chunks, vector_store) so the caller can hold onto them.
    """
    docs = load_directory(RAW_DIR)
    chunks = chunk_documents(docs)
    vector_store = build_vector_store(chunks)
    return chunks, vector_store


def answer_question(vector_store, question: str, k: int = 4):
    """
    Runs a question through the RAG pipeline.
    Returns {"answer": ..., "sources": [...]}
    """
    retriever = get_retriever(vector_store, k=k)
    qa_chain = build_qa_chain(retriever)
    return ask_question(qa_chain, question)


def generate_and_save_flashcards(chunks, num_questions_per_chunk: int = 2):
    """
    Generates flashcards for the given chunks and saves them to the DB.
    Returns the flashcards generated (for immediate UI feedback).
    """
    flashcards = generate_flashcards_for_chunks(chunks, num_questions_per_chunk)
    add_flashcards(flashcards)
    return flashcards


def get_todays_cards():
    """
    Returns flashcards due for review today.
    """
    return get_due_cards()


def review_card(card: dict, quality: int):
    """
    Applies a review rating to a card: runs SM-2, saves the updated
    schedule + logs the review event.
    """
    result = sm2(
        quality=quality,
        repetitions=card["repetitions"],
        ease_factor=card["ease_factor"],
        interval=card["interval"],
    )
    update_card_after_review(card["id"], quality, result)
    return result

def clear_flashcards():
    """
    Deletes all flashcards and review history from the database.
    """
    clear_all_flashcards()


def get_stats():
    """
    Returns progress dashboard stats.
    """
    return get_progress_stats()

# src/pipeline.py
import shutil

def clear_raw_documents():
    """
    Deletes all files currently in data/raw, so a new upload
    starts from a clean slate instead of accumulating old test files.
    """
    for filename in os.listdir(RAW_DIR):
        filepath = os.path.join(RAW_DIR, filename)
        if os.path.isfile(filepath):
            os.remove(filepath)


def clear_vector_store():
    """
    Deletes the saved FAISS index so a stale index can't be
    accidentally loaded after documents change.
    """
    index_dir = os.path.join(BASE_DIR, "storage", "faiss_index")
    if os.path.exists(index_dir):
        shutil.rmtree(index_dir)