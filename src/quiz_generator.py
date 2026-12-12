# src/quiz_generator.py
import json
import re
import time
from src.llm_client import generate

BATCH_QUIZ_PROMPT = """You are creating study flashcards from the passages below.
Each passage is numbered. For EACH passage, generate {num_questions} question-answer pairs
testing understanding of its key concepts. Keep answers concise (1-3 sentences).

Return ONLY a valid JSON array, no markdown, no extra text. Format:
[{{"question": "...", "answer": "...", "passage_index": 0}}, ...]

Passages:
{passages}
"""


def _extract_json(text: str):
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text)
    text = re.sub(r"```$", "", text)
    return text.strip()


def _call_with_retry(prompt: str, max_retries: int = 3, base_wait: int = 15):
    for attempt in range(max_retries):
        try:
            return generate(prompt)
        except Exception as e:
            wait_time = base_wait * (2 ** attempt)
            print(f"Call failed ({e}). Waiting {wait_time}s (retry {attempt+1}/{max_retries})...")
            time.sleep(wait_time)
    raise RuntimeError("Max retries exceeded.")


def generate_flashcards_for_chunks(chunks, num_questions_per_chunk: int = 2,
                                     batch_size: int = 5, delay_seconds: float = 5.0):
    all_flashcards = []

    for batch_start in range(0, len(chunks), batch_size):
        batch = chunks[batch_start: batch_start + batch_size]
        passages_text = "\n\n".join(
            f"[Passage {i}]\n{chunk.page_content}" for i, chunk in enumerate(batch)
        )
        prompt = BATCH_QUIZ_PROMPT.format(num_questions=num_questions_per_chunk, passages=passages_text)

        print(f"Generating flashcards for batch {batch_start // batch_size + 1}...")

        try:
            raw_text = _call_with_retry(prompt)
            cleaned = _extract_json(raw_text)
            cards = json.loads(cleaned)

            for card in cards:
                idx = card.pop("passage_index", 0)
                if idx < len(batch):
                    card["source_metadata"] = batch[idx].metadata
                all_flashcards.append(card)

        except Exception as e:
            print(f"Failed batch starting at chunk {batch_start}: {e}")

        time.sleep(delay_seconds)

    return all_flashcards