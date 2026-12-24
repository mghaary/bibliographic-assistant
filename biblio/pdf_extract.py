"""Extraction du texte des PDF avec pypdf + decoupage en chunks."""
import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class Chunk:
    text: str
    source: str   # nom du fichier PDF
    page: int     # numero de page (1-indexe)
    chunk_id: int


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"-\n(?=\w)", "", text)      # mots coupes en fin de ligne
    text = re.sub(r"\s*\n\s*", " ", text)      # retours a la ligne -> espace
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def extract_pages(pdf_path: Path):
    """Retourne une liste (numero_page, texte) pour un PDF."""
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            raw = page.extract_text() or ""
        except Exception:
            raw = ""
        txt = clean_text(raw)
        if txt:
            pages.append((i, txt))
    return pages


def split_text(text: str, size: int, overlap: int):
    """Decoupe en fenetres glissantes, en coupant de preference sur une fin de phrase."""
    if len(text) <= size:
        return [text]
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = max(text.rfind(". ", start, end), text.rfind("? ", start, end))
            if cut > start + size // 2:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [c for c in chunks if c]


def build_chunks(pdf_dir: Path, size: int, overlap: int):
    chunks, cid = [], 0
    pdfs = sorted(Path(pdf_dir).glob("*.pdf"))
    for pdf in pdfs:
        for page_no, text in extract_pages(pdf):
            for piece in split_text(text, size, overlap):
                chunks.append(Chunk(piece, pdf.name, page_no, cid))
                cid += 1
    return chunks, len(pdfs)
