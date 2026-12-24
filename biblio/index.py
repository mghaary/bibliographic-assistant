"""Construction, sauvegarde et interrogation de l'index FAISS."""
import json
from dataclasses import asdict
from pathlib import Path

import faiss
import numpy as np

from .pdf_extract import Chunk


class VectorIndex:
    def __init__(self, index, chunks, meta):
        self.index = index
        self.chunks = chunks
        self.meta = meta

    @classmethod
    def build(cls, chunks, embeddings: np.ndarray, meta: dict):
        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)   # produit scalaire == cosinus (vecteurs normalises)
        index.add(np.ascontiguousarray(embeddings, dtype="float32"))
        return cls(index, chunks, meta)

    def save(self, directory: Path):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(directory / "faiss.index"))
        payload = {"meta": self.meta, "chunks": [asdict(c) for c in self.chunks]}
        (directory / "chunks.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, directory: Path):
        directory = Path(directory)
        index = faiss.read_index(str(directory / "faiss.index"))
        payload = json.loads((directory / "chunks.json").read_text(encoding="utf-8"))
        chunks = [Chunk(**c) for c in payload["chunks"]]
        return cls(index, chunks, payload["meta"])

    def search(self, query_vec: np.ndarray, k: int):
        k = min(k, self.index.ntotal)
        scores, ids = self.index.search(np.ascontiguousarray(query_vec, dtype="float32"), k)
        return [(self.chunks[i], float(s)) for s, i in zip(scores[0], ids[0]) if i != -1]
