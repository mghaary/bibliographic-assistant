"""Tests de bout en bout hors-ligne : PDF synthetiques + embeddings 'dummy' + LLM 'echo'.

Si faiss n'est pas installe (environnement sans reseau), un remplacant numpy minimal
est injecte UNIQUEMENT pour tester la logique du projet. Avec faiss-cpu installe,
c'est la vraie bibliotheque qui est utilisee.
"""
import sys
import types
from pathlib import Path

import numpy as np

try:
    import faiss  # noqa: F401
    FAISS_REAL = True
except ImportError:
    FAISS_REAL = False
    shim = types.ModuleType("faiss")

    class IndexFlatIP:
        def __init__(self, dim):
            self.dim, self.vecs, self.ntotal = dim, np.zeros((0, dim), "float32"), 0

        def add(self, x):
            self.vecs = np.vstack([self.vecs, x]); self.ntotal = len(self.vecs)

        def search(self, q, k):
            sims = q @ self.vecs.T
            ids = np.argsort(-sims, axis=1)[:, :k]
            return np.take_along_axis(sims, ids, axis=1), ids

    def write_index(index, path):
        np.save(path, index.vecs, allow_pickle=False)
        Path(path + ".npy").rename(path)

    def read_index(path):
        vecs = np.load(open(path, "rb"), allow_pickle=False)
        idx = IndexFlatIP(vecs.shape[1]); idx.add(vecs); return idx

    shim.IndexFlatIP, shim.write_index, shim.read_index = IndexFlatIP, write_index, read_index
    sys.modules["faiss"] = shim

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from biblio import config, rag
from biblio.embeddings import DummyEmbedder
from biblio.llm import EchoLLM
from biblio.pdf_extract import clean_text, split_text

CORPUS = {
    "paper_nlp.pdf": [
        "Transformers use self-attention to model long range dependencies in natural language processing. "
        "BERT is pretrained with masked language modeling on large text corpora.",
        "Fine-tuning pretrained language models improves translation and question answering benchmarks.",
    ],
    "paper_climate.pdf": [
        "Rising sea surface temperatures accelerate glacier melting and increase global sea level. "
        "Greenhouse gas emissions remain the main driver of climate warming.",
        "Coastal cities face flooding risks because of sea level rise and stronger storms.",
    ],
    "paper_medicine.pdf": [
        "Randomized clinical trials show that the vaccine reduces hospitalization among elderly patients. "
        "Adverse effects were mild and resolved within two days.",
    ],
}


def make_pdfs(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    for name, pages in CORPUS.items():
        c = canvas.Canvas(str(folder / name), pagesize=A4)
        for text in pages:
            y = 800
            words, line = text.split(), ""
            for w in words:
                if len(line) + len(w) > 80:
                    c.drawString(50, y, line); y -= 16; line = ""
                line += w + " "
            c.drawString(50, y, line)
            c.showPage()
        c.save()


def test_clean_and_split():
    assert clean_text("trans-\nformer  model\nlearning") == "transformer model learning"
    parts = split_text("Phrase une. " * 200, 300, 50)
    assert all(len(p) <= 300 for p in parts) and len(parts) > 1


def test_end_to_end(tmp_path):
    pdf_dir, index_dir = tmp_path / "pdfs", tmp_path / "index"
    make_pdfs(pdf_dir)
    config.PDF_DIR, config.INDEX_DIR = pdf_dir, index_dir
    emb = DummyEmbedder()

    meta = rag.ingest(pdf_dir, index_dir, embedder=emb)
    assert meta["n_pdf"] == 3 and meta["n_chunks"] >= 5

    bot = rag.Assistant(index_dir, embedder=emb, llm=EchoLLM(), top_k=3)
    expected = {
        "How does self-attention work in BERT transformers?": "paper_nlp.pdf",
        "What causes glacier melting and sea level rise?": "paper_climate.pdf",
        "Did the vaccine trial reduce hospitalization?": "paper_medicine.pdf",
    }
    hits = 0
    for question, source in expected.items():
        res = bot.ask(question)
        assert res["sources"], "au moins une source citee"
        top = bot.index.search(emb.embed([question]), 1)[0][0]
        hits += top.source == source
        assert {"ref", "source", "page", "score"} <= set(res["sources"][0])
    assert hits == len(expected), f"top-1 correct : {hits}/{len(expected)}"
    print(f"\n[OK] top-1 retrieval {hits}/{len(expected)} | faiss reel : {FAISS_REAL}")


if __name__ == "__main__":
    import tempfile
    test_clean_and_split()
    test_end_to_end(Path(tempfile.mkdtemp()))
    print("Tous les tests passent.")
