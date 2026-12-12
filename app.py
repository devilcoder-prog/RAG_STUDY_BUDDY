# app.py
import streamlit as st
from src import pipeline
from src.theme import inject_theme, hero, render_index_card, render_citation

st.set_page_config(page_title="Study Buddy — Card Catalog", layout="wide", page_icon="📇")
inject_theme()
pipeline.setup()

hero("Study Buddy", "Ask questions, drill flashcards, track recall — all grounded in your own material.")

tab_ask, tab_study, tab_progress = st.tabs(["ASK", "STUDY", "PROGRESS"])

# ---------------- SIDEBAR ----------------
from src.theme import inject_theme, hero, render_index_card, render_citation, drawer_label

with st.sidebar:
    drawer_label("Drawer 01 — Intake")
    st.markdown("### The Desk")
    st.caption("Upload material to build your catalog")


    uploaded_files = st.file_uploader("", type=["txt", "pdf"], accept_multiple_files=True, label_visibility="collapsed")

    if uploaded_files and st.button("Catalog these documents", use_container_width=True):
        with st.spinner("Filing pages into the catalog..."):
            pipeline.save_uploaded_files(uploaded_files)
        try:
            with st.spinner("Reading, indexing — OCR may take longer on scanned pages..."):
                chunks, vector_store = pipeline.process_documents()
                st.session_state["chunks"] = chunks
                st.session_state["vector_store"] = vector_store
            st.success(f"Filed {len(chunks)} entries.")
        except ValueError as e:
            st.error(str(e))

    if st.button("Draft flashcards from this material", use_container_width=True):
        if "chunks" not in st.session_state:
            st.warning("Catalog documents first.")
        else:
            with st.spinner("Drafting cards..."):
                flashcards = pipeline.generate_and_save_flashcards(st.session_state["chunks"])
            st.success(f"Drafted {len(flashcards)} cards.")

    st.divider()
    if st.button("🗑 Clear the catalog", use_container_width=True):
        pipeline.clear_raw_documents()
        pipeline.clear_vector_store()
        pipeline.clear_flashcards()
        for key in ["chunks", "vector_store", "current_card_index", "show_answer"]:
            st.session_state.pop(key, None)
        st.success("Catalog cleared.")

# ---------------- ASK ----------------
with tab_ask:
    if "vector_store" not in st.session_state:
        st.info("The catalog is empty. Add material from the desk on the left.")
    else:
        question = st.text_input("Ask the catalog", placeholder="What does this material say about…")
        if question:
            with st.spinner("Searching entries..."):
                result = pipeline.answer_question(st.session_state["vector_store"], question)

            st.markdown(f'<div class="answer-block">{result["answer"]}</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.caption("REFERENCED ENTRIES")
            for doc in result["sources"]:
                render_citation(
                    doc.metadata.get("source", "unknown").split("/")[-1].split("\\")[-1],
                    doc.metadata.get("page", "?"),
                    doc.page_content[:180] + "…"
                )

# ---------------- STUDY ----------------
with tab_study:
    due_cards = pipeline.get_todays_cards()
    st.caption(f"{len(due_cards)} CARD(S) DUE TODAY")

    if due_cards:
        if "current_card_index" not in st.session_state:
            st.session_state["current_card_index"] = 0
        idx = st.session_state["current_card_index"]

        if idx < len(due_cards):
            card = due_cards[idx]
            show = st.session_state.get("show_answer", False)

            render_index_card(
                label=f"Entry {idx+1} of {len(due_cards)}",
                question=card["question"],
                answer=card["answer"] if show else None,
                stamp="DUE TODAY"
            )

            if not show:
                if st.button("Reveal answer"):
                    st.session_state["show_answer"] = True
                    st.rerun()
            else:
                st.caption("HOW WELL DID YOU KNOW THIS?")
                cols = st.columns(5)
                labels = ["Blackout", "Wrong", "Hard", "Good", "Easy"]
                for i, col in enumerate(cols):
                    if col.button(labels[i], key=f"rate_{i}", use_container_width=True):
                        pipeline.review_card(card, i + 1)
                        st.session_state["current_card_index"] += 1
                        st.session_state["show_answer"] = False
                        st.rerun()
        else:
            st.success("Catalog cleared for today. Come back tomorrow.")
            if st.button("Restart session"):
                st.session_state["current_card_index"] = 0
                st.rerun()
    else:
        st.info("No cards due. Draft some from the desk on the left, or check back later.")

# ---------------- PROGRESS ----------------
with tab_progress:
    stats = pipeline.get_stats()
    col1, col2, col3 = st.columns(3)
    col1.metric("Cards in catalog", stats["total_cards"])
    col2.metric("Reviews logged", stats["total_reviews"])
    col3.metric("Recall accuracy", f"{stats['accuracy_percent']}%")