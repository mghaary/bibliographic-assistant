import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv optionnel
    pass

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = Path(os.getenv("PDF_DIR", ROOT / "data" / "pdfs"))
INDEX_DIR = Path(os.getenv("INDEX_DIR", ROOT / "index"))

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 900))        # caracteres
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 150))  # caracteres
TOP_K = int(os.getenv("TOP_K", 5))

EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "local")
EMBED_MODEL = os.getenv("EMBED_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-4-6")
