"""Fournisseurs d'embeddings : local (sentence-transformers), OpenAI, ou dummy (tests)."""
import hashlib
import re

import numpy as np

from . import config


class Embedder:
    def embed(self, texts): 
        raise NotImplementedError


def _normalize(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype="float32")
    norms = np.linalg.norm(m, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return m / norms


class LocalEmbedder(Embedder):
    def __init__(self, model_name):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def embed(self, texts):
        return _normalize(self.model.encode(list(texts), show_progress_bar=False))


class OpenAIEmbedder(Embedder):
    def __init__(self, model_name="text-embedding-3-small"):
        from openai import OpenAI
        self.client = OpenAI()
        self.model = model_name

    def embed(self, texts):
        out, texts = [], list(texts)
        for i in range(0, len(texts), 100):
            resp = self.client.embeddings.create(model=self.model, input=texts[i:i + 100])
            out.extend(d.embedding for d in resp.data)
        return _normalize(np.array(out))


class DummyEmbedder(Embedder):
    """Sac de mots hache (dim 512). Sert uniquement aux tests hors-ligne."""
    DIM = 512

    def embed(self, texts):
        texts = list(texts)
        m = np.zeros((len(texts), self.DIM), dtype="float32")
        for i, t in enumerate(texts):
            for w in re.findall(r"\w+", t.lower()):
                h = int(hashlib.md5(w.encode()).hexdigest(), 16)
                m[i, h % self.DIM] += 1.0
        return _normalize(m)


def get_embedder(provider=None, model=None) -> Embedder:
    provider = provider or config.EMBED_PROVIDER
    model = model or config.EMBED_MODEL
    if provider == "local":
        return LocalEmbedder(model)
    if provider == "openai":
        return OpenAIEmbedder(model if model.startswith("text-embedding") else "text-embedding-3-small")
    if provider == "dummy":
        return DummyEmbedder()
    raise ValueError(f"EMBED_PROVIDER inconnu : {provider}")
