from __future__ import annotations

from pathlib import Path

import fitz
import pytesseract
from PIL import Image
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".png", ".jpg", ".jpeg", ".webp"}


def extract_text_from_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")

    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        text = _extract_pdf_text(path)
        return text.strip()

    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        return _extract_image_text(path).strip()

    return ""


def _extract_pdf_text(path: Path) -> str:
    chunks: list[str] = []

    try:
        reader = PdfReader(str(path))
        for page in reader.pages:
            chunks.append(page.extract_text() or "")
    except Exception:
        pass

    text = "\n".join(chunks).strip()
    if text:
        return text

    # OCR fallback for image-based PDFs
    doc = fitz.open(str(path))
    ocr_chunks: list[str] = []
    try:
        for page in doc:
            pix = page.get_pixmap()
            temp_image = path.with_suffix(f".{page.number}.png")
            pix.save(temp_image)
            try:
                ocr_chunks.append(_extract_image_text(temp_image))
            finally:
                if temp_image.exists():
                    temp_image.unlink()
    finally:
        doc.close()

    return "\n".join(ocr_chunks)


def _extract_image_text(path: Path) -> str:
    image = Image.open(path)
    return pytesseract.image_to_string(image, lang="deu+eng")


def detect_language(text: str) -> str:
    sample = text.lower()
    german_markers = [" der ", " die ", " und ", " ist ", "nicht", "mit "]
    english_markers = [" the ", " and ", " is ", " are ", "with ", "not "]

    de_score = sum(marker in f" {sample} " for marker in german_markers)
    en_score = sum(marker in f" {sample} " for marker in english_markers)

    if de_score > en_score:
        return "de"
    if en_score > de_score:
        return "en"
    return "unknown"
