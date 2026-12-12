# src/db.py
import sqlite3
import os
from datetime import date

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "storage", "study_buddy.db")


def get_connection():
    """
    Returns a new SQLite connection.
    We open/close per operation rather than keeping one global
    connection open — safer for a Streamlit app where multiple
    reruns can happen.
    """
    return sqlite3.connect(DB_PATH)


def init_db():
    """
    Creates the tables if they don't already exist.
    Safe to call every time the app starts - CREATE TABLE IF NOT EXISTS
    is a no-op if the table already exists.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS flashcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            source TEXT,
            page INTEGER,
            repetitions INTEGER DEFAULT 0,
            ease_factor REAL DEFAULT 2.5,
            interval INTEGER DEFAULT 0,
            next_review_date TEXT DEFAULT (date('now')),
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS review_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_id INTEGER NOT NULL,
            quality INTEGER NOT NULL,
            reviewed_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (card_id) REFERENCES flashcards (id)
        )
    """)

    conn.commit()
    conn.close()


def add_flashcards(flashcards: list[dict]):
    """
    Inserts a batch of flashcards (from quiz_generator output) into the DB.
    Each flashcard dict is expected to have: question, answer, source_metadata
    """
    conn = get_connection()
    cur = conn.cursor()

    for card in flashcards:
        source = card.get("source_metadata", {}).get("source", "unknown")
        page = card.get("source_metadata", {}).get("page", None)
        cur.execute("""
            INSERT INTO flashcards (question, answer, source, page)
            VALUES (?, ?, ?, ?)
        """, (card["question"], card["answer"], source, page))

    conn.commit()
    conn.close()


def get_due_cards():
    """
    Returns all flashcards due for review today or earlier.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, question, answer, repetitions, ease_factor, interval, next_review_date
        FROM flashcards
        WHERE next_review_date <= date('now')
    """)
    rows = cur.fetchall()
    conn.close()

    columns = ["id", "question", "answer", "repetitions", "ease_factor", "interval", "next_review_date"]
    return [dict(zip(columns, row)) for row in rows]


def update_card_after_review(card_id: int, quality: int, sm2_result: dict):
    """
    Updates a flashcard's SM-2 state after a review, and logs the review event.
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE flashcards
        SET repetitions = ?, ease_factor = ?, interval = ?, next_review_date = ?
        WHERE id = ?
    """, (
        sm2_result["repetitions"],
        sm2_result["ease_factor"],
        sm2_result["interval"],
        sm2_result["next_review_date"],
        card_id,
    ))

    cur.execute("""
        INSERT INTO review_history (card_id, quality)
        VALUES (?, ?)
    """, (card_id, quality))

    conn.commit()
    conn.close()


def clear_all_flashcards():
    """
    Deletes all flashcards and their review history.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM review_history")
    cur.execute("DELETE FROM flashcards")
    conn.commit()
    conn.close()

def get_progress_stats():
    """
    Returns basic stats for the Progress dashboard:
    total cards, total reviews, overall accuracy (quality >= 3 counts as correct).
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM flashcards")
    total_cards = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM review_history")
    total_reviews = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM review_history WHERE quality >= 3")
    correct_reviews = cur.fetchone()[0]

    conn.close()

    accuracy = (correct_reviews / total_reviews * 100) if total_reviews > 0 else 0

    return {
        "total_cards": total_cards,
        "total_reviews": total_reviews,
        "accuracy_percent": round(accuracy, 1),
    }