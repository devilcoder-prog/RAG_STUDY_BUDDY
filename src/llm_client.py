# src/llm_client.py
from langchain_groq import ChatGroq
from config import GROQ_API_KEY, GROQ_MODEL

groq_llm = ChatGroq(
    model=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY,
    temperature=0.4,
)


def generate(prompt: str) -> str:
    """
    Sends a prompt to Groq and returns plain text.
    Used by quiz_generator.py so flashcard generation goes through
    one shared function rather than each file instantiating its own LLM.
    """
    response = groq_llm.invoke(prompt)
    return response.content