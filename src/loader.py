# src/loader.py
import os
import pytesseract
from pdf2image import convert_from_path
from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader, PyPDFLoader

# ---- UPDATE THESE TWO PATHS to match your actual install locations ----
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler\poppler-26.02.0\Library\bin"  # <-- replace with YOUR exact folder name
# -------------------------------------------------------------------


def load_pdf_with_ocr(filepath: str):
    """
    Fallback for image-based PDFs with no real text layer.
    Renders each page as an image, then runs OCR to extract text.
    dpi=150 keeps memory usage lower, and each page image is closed
    right after processing to avoid holding all pages in memory at once.
    """
    print(f"  No text layer found — running OCR on {os.path.basename(filepath)}...")
    pages = convert_from_path(filepath, poppler_path=POPPLER_PATH, dpi=150)

    documents = []
    for i, page_image in enumerate(pages):
        text = pytesseract.image_to_string(page_image)
        documents.append(
            Document(page_content=text, metadata={"source": filepath, "page": i})
        )
        page_image.close()

    return documents


def load_document(filepath: str):
    """
    Loads a single .txt/.md or .pdf file.
    For PDFs: tries normal text extraction first, falls back to OCR
    only if that extraction returns zero characters (i.e. image-based PDF).
    """
    if filepath.endswith(".txt") or filepath.endswith(".md"):
        return TextLoader(filepath, encoding="utf-8").load()

    elif filepath.endswith(".pdf"):
        docs = PyPDFLoader(filepath).load()
        total_chars = sum(len(d.page_content.strip()) for d in docs)

        if total_chars == 0:
            return load_pdf_with_ocr(filepath)
        return docs

    else:
        raise ValueError(f"Unsupported file type: {filepath}")


def load_directory(dir_path: str):
    """
    Loads all .txt/.md and .pdf files in a directory (recursively),
    routing every file through load_document() so OCR fallback
    applies consistently, not just for single-file loads.
    """
    all_documents = []

    for root, _, files in os.walk(dir_path):
        for filename in files:
            if filename.lower().endswith((".txt", ".md", ".pdf")):
                filepath = os.path.join(root, filename)
                print(f"Loading {filename}...")
                try:
                    docs = load_document(filepath)
                    all_documents.extend(docs)
                except Exception as e:
                    print(f"  Failed to load {filename}: {e}")

    return all_documents