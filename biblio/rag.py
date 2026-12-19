"""Pipeline RAG : ingestion et question/reponse avec citations."""
import re

from . import config
from .embeddings import get_embedder
from .index import VectorIndex
from .llm import get_llm
from .pdf_extract import build_chunks

SYSTEM_PROMPT = (
    "Tu es un assistant de recherche bibliographique. Reponds UNIQUEMENT a partir des extraits "
    "numerotes fournis. Cite chaque affirmation avec le numero de l'extrait entre crochets, "
    "par exemple [1] ou [2][3]. Si les extraits ne contiennent pas la reponse, dis clairement "
    "que le corpus ne permet pas de repondre. N'invente aucune reference. "
    "Reponds dans la langue de la question."
)


def ingest(pdf_dir=None, index_dir=None, embedder=None):
    pdf_dir = pdf_dir or config.PDF_DIR
    index_dir = index_dir or config.INDEX_DIR
    chunks, n_pdf = build_chunks(pdf_dir, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
    if not chunks:
        raise RuntimeError(f"Aucun texte extrait dans {pdf_dir} (PDF absents ou scannes sans OCR).")
    embedder = embedder or get_embedder()
    vectors = embedder.embed([c.text for c in chunks])
    meta = {"n_pdf": n_pdf, "n_chunks": len(chunks), "embed_provider": config.EMBED_PROVIDER,
            "embed_model": config.EMBED_MODEL, "dim": int(vectors.shape[1])}
    VectorIndex.build(chunks, vectors, meta).save(index_dir)
    return meta


def build_prompt(question, hits):
    blocs = []
    for n, (chunk, _score) in enumerate(hits, start=1):
        blocs.append(f"[{n}] ({chunk.source}, p.{chunk.page})\n{chunk.text}")
    return "EXTRAITS :\n\n" + "\n\n".join(blocs) + f"\n\nQUESTION : {question}"


def cited_numbers(answer: str):
    return sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})


class Assistant:
    def __init__(self, index_dir=None, embedder=None, llm=None, top_k=None):
        self.index = VectorIndex.load(index_dir or config.INDEX_DIR)
        self.embedder = embedder or get_embedder()
        self.llm = llm or get_llm()
        self.top_k = top_k or config.TOP_K

    def ask(self, question: str):
        qvec = self.embedder.embed([question])
        hits = self.index.search(qvec, self.top_k)
        answer = self.llm.generate(SYSTEM_PROMPT, build_prompt(question, hits))
        used = cited_numbers(answer)
        sources = [
            {"ref": n, "source": c.source, "page": c.page, "score": round(s, 3), "extrait": c.text[:200]}
            for n, (c, s) in enumerate(hits, start=1) if n in used or not used
        ]
        return {"answer": answer, "sources": sources}
