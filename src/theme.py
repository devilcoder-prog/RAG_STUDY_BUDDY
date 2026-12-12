# src/theme.py
import streamlit as st

def inject_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ---- Desk texture background ---- */
    [data-testid="stAppViewContainer"] {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255,255,255,0.012) 0px,
                rgba(255,255,255,0.012) 1px,
                transparent 1px,
                transparent 3px
            ),
            radial-gradient(ellipse at top left, #1A2333 0%, #0F1620 55%, #0B1017 100%);
    }

    /* ---- Hero ---- */
    .sb-hero { padding: 2rem 0 1.4rem 0; border-bottom: 1px solid rgba(232,225,206,0.14); margin-bottom: 1.6rem; }
    .sb-hero .eyebrow {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: #C68A2E;
        text-transform: uppercase; letter-spacing: 0.18em; margin-bottom: 0.5rem;
    }
    .sb-hero h1 {
        font-family: 'Fraunces', serif; font-weight: 600; font-size: 2.6rem;
        color: #EFE8D6; margin: 0; letter-spacing: -0.01em;
    }
    .sb-hero p {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.8rem; color: #8B93A3;
        margin-top: 0.5rem;
    }

    /* ---- Stacked-cards flashcard ---- */
    .card-stack { position: relative; margin: 1.4rem 0 2rem 0; }
    .card-stack::before, .card-stack::after {
        content: ""; position: absolute; left: 0; right: 0; border-radius: 4px;
        background: #E4DBC4;
    }
    .card-stack::before { top: 14px; height: 100%; transform: rotate(-1.2deg); opacity: 0.55; z-index: 0; }
    .card-stack::after  { top: 7px;  height: 100%; transform: rotate(0.8deg);  opacity: 0.75; z-index: 1; }

    .index-card {
        background: #F3ECDA; color: #1E2A38; border-radius: 4px;
        padding: 2rem 2.2rem 1.6rem 2.2rem; position: relative; z-index: 2;
        box-shadow: 0 14px 30px rgba(0,0,0,0.45);
        border-left: 4px solid #C68A2E;
    }
    .index-card .card-label {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; text-transform: uppercase;
        letter-spacing: 0.1em; color: #8A7F5F; margin-bottom: 0.7rem;
    }
    .index-card .card-question {
        font-family: 'Fraunces', serif; font-size: 1.4rem; font-weight: 500; line-height: 1.4; color: #1E2A38;
    }
    .index-card .card-answer {
        font-family: 'Inter', sans-serif; font-size: 1rem; line-height: 1.65; margin-top: 1.1rem;
        padding-top: 1.1rem; border-top: 1px dashed #C4B99E; color: #33301F;
    }
    .stamp {
        position: absolute; top: -10px; right: 1.8rem; font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.06em; color: #F3ECDA;
        background: #C68A2E; border-radius: 3px; padding: 0.3rem 0.6rem;
        transform: rotate(4deg); box-shadow: 0 4px 10px rgba(198,138,46,0.4); z-index: 3;
    }

    /* ---- Citations ---- */
    .citation {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; color: #A79F87;
        background: rgba(198,138,46,0.07); border-left: 2px solid #C68A2E;
        padding: 0.65rem 1rem; margin: 0.45rem 0; border-radius: 2px;
    }

    .answer-block {
        font-family: 'Inter', sans-serif; font-size: 1.05rem; line-height: 1.75; color: #EFE8D6;
        background: linear-gradient(155deg, #1D2739, #171F2E);
        border-radius: 8px; padding: 1.6rem 1.8rem; border: 1px solid rgba(232,225,206,0.1);
        border-left: 3px solid #C68A2E;
    }

    /* ---- Stat tiles ---- */
    div[data-testid="stMetric"] {
        background: linear-gradient(155deg, #1D2739, #161E2C);
        border: 1px solid rgba(232,225,206,0.1); border-radius: 8px; padding: 1.1rem 1.3rem;
    }
    div[data-testid="stMetricLabel"] {
        font-family: 'IBM Plex Mono', monospace; text-transform: uppercase; font-size: 0.7rem;
        letter-spacing: 0.09em; color: #8B93A3;
    }
    div[data-testid="stMetricValue"] { font-family: 'Fraunces', serif; color: #EFE8D6; }

    /* ---- Buttons ---- */
    .stButton button {
        font-family: 'Inter', sans-serif; font-weight: 500; border-radius: 5px;
        border: 1px solid rgba(198,138,46,0.35); background: rgba(198,138,46,0.06);
        color: #EFE8D6; transition: all 0.15s ease;
    }
    .stButton button:hover {
        border-color: #C68A2E; background: rgba(198,138,46,0.16); color: #F3ECDA;
    }

    /* ---- Sidebar as a drawer front ---- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10151F 0%, #0C1119 100%);
        border-right: 1px solid rgba(232,225,206,0.08);
    }
    .drawer-label {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; letter-spacing: 0.14em;
        color: #10151F; background: linear-gradient(155deg, #D9A441, #B8792A);
        display: inline-block; padding: 0.3rem 0.7rem; border-radius: 3px;
        text-transform: uppercase; margin-bottom: 0.9rem; box-shadow: 0 3px 8px rgba(0,0,0,0.3);
    }
    section[data-testid="stSidebar"] h3 { font-family: 'Fraunces', serif; color: #EFE8D6; }

    /* ---- File uploader restyle (kills the default white box) ---- */
    [data-testid="stFileUploaderDropzone"] {
        background: #161E2C !important;
        border: 1.5px dashed rgba(198,138,46,0.4) !important;
        border-radius: 6px !important;
    }
    [data-testid="stFileUploaderDropzone"] * { color: #A79F87 !important; }
    [data-testid="stFileUploaderDropzone"] button {
        background: rgba(198,138,46,0.15) !important; color: #EFE8D6 !important;
        border: 1px solid rgba(198,138,46,0.4) !important;
    }

    /* ---- Tabs ---- */
    button[data-baseweb="tab"] {
        font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem;
        text-transform: uppercase; letter-spacing: 0.07em; color: #8B93A3;
    }
    button[data-baseweb="tab"][aria-selected="true"] { color: #C68A2E; }

    /* ---- Info/success/warning boxes ---- */
    div[data-testid="stAlert"] { border-radius: 6px; font-family: 'Inter', sans-serif; }
    </style>
    """, unsafe_allow_html=True)


def hero(title: str, subtitle: str, eyebrow: str = "A CATALOG FOR YOUR OWN NOTES"):
    st.markdown(f"""
    <div class="sb-hero">
        <div class="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def drawer_label(text: str):
    st.markdown(f'<div class="drawer-label">{text}</div>', unsafe_allow_html=True)


def render_index_card(label: str, question: str, answer: str = None, stamp: str = None):
    answer_html = f'<div class="card-answer">{answer}</div>' if answer else ""
    stamp_html = f'<div class="stamp">{stamp}</div>' if stamp else ""
    st.markdown(f"""
    <div class="card-stack">
        <div class="index-card">
            {stamp_html}
            <div class="card-label">{label}</div>
            <div class="card-question">{question}</div>
            {answer_html}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_citation(source: str, page, preview: str):
    st.markdown(f"""
    <div class="citation"><strong>{source}</strong> — page {page}<br>{preview}</div>
    """, unsafe_allow_html=True)