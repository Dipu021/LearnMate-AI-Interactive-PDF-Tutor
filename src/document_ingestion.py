# document_ingestion.py

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import os
from typing import List

# --- Config ---
CHUNK_SIZE = 500        # characters per chunk
CHUNK_OVERLAP = 100     # overlap between chunks


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file. Uses OCR for scanned/image pages."""
    text_parts = []

    doc = fitz.open(stream=file_bytes, filetype="pdf")
    for page_num, page in enumerate(doc):
        # Try direct text extraction first
        text = page.get_text().strip()

        if text:
            text_parts.append(text)
        else:
            # Fallback: render page as image and run OCR
            pix = page.get_pixmap(dpi=200)
            img_bytes = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_bytes))
            ocr_text = pytesseract.image_to_string(img).strip()
            if ocr_text:
                text_parts.append(ocr_text)

    doc.close()
    return "\n\n".join(text_parts)


def extract_text_from_image(file_bytes: bytes) -> str:
    """Extract text from an image using Tesseract OCR."""
    img = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(img).strip()
    return text


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Route to the correct extractor based on file extension.
    Supports: .pdf, .png, .jpg, .jpeg, .webp, .tiff, .bmp
    """
    ext = os.path.splitext(filename.lower())[1]

    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp"}:
        return extract_text_from_image(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping chunks by character count.
    Tries to split at sentence boundaries where possible.
    """
    if not text.strip():
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            # Last chunk — take whatever remains
            chunks.append(text[start:].strip())
            break

        # Try to find a sentence boundary (. ! ?) near the end
        boundary = -1
        for sep in [". ", "! ", "? ", "\n\n", "\n"]:
            pos = text.rfind(sep, start + chunk_size // 2, end)
            if pos != -1:
                boundary = pos + len(sep)
                break

        if boundary != -1:
            chunks.append(text[start:boundary].strip())
            start = boundary - overlap
        else:
            # No boundary found — hard split
            chunks.append(text[start:end].strip())
            start = end - overlap

    return [c for c in chunks if c]  # remove empty chunks


def ingest_document(file_bytes: bytes, filename: str) -> List[str]:
    """
    Full pipeline: extract text → chunk → return list of chunk strings.
    This is the single entry point called by session_store.py.
    """
    print(f"[Ingestion] Processing: {filename}")

    text = extract_text(file_bytes, filename)
    if not text.strip():
        raise ValueError(f"No text could be extracted from {filename}. File may be empty or unreadable.")

    print(f"[Ingestion] Extracted {len(text)} characters from {filename}")

    chunks = chunk_text(text)
    print(f"[Ingestion] Created {len(chunks)} chunks from {filename}")

    return chunks
