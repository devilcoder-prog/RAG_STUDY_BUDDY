# src/qa.py
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import GROQ_API_KEY, GROQ_MODEL

llm = ChatGroq(
    model=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY,
    temperature=0.2,
)

QA_PROMPT = ChatPromptTemplate.from_template(
    """You are a helpful study assistant. Answer the question using ONLY the context below.
If the answer is not contained in the context, say "I don't have enough information in the provided material to answer that" — do not make up an answer.

Context:
{context}

Question: {question}

Answer:"""
)


def _format_docs(docs) -> str:
    """Joins retrieved chunk texts into one context string for the prompt."""
    return "\n\n".join(doc.page_content for doc in docs)


def build_qa_chain(retriever):
    """
    Returns a simple callable object bundling the retriever + LLM chain.
    Avoids langchain.chains helpers entirely (removed/changed in LangChain 1.x) —
    uses direct LCEL composition (prompt | llm | parser) instead, which is
    stable across LangChain versions.
    """
    answer_chain = QA_PROMPT | llm | StrOutputParser()

    def run(question: str):
        docs = retriever.invoke(question)
        context = _format_docs(docs)
        answer = answer_chain.invoke({"context": context, "question": question})
        return {"answer": answer, "sources": docs}

    return run


def ask_question(qa_chain, question: str):
    """
    qa_chain here is the callable returned by build_qa_chain().
    """
    return qa_chain(question)