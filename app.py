"""Interface web Streamlit.   Lancer :  streamlit run app.py"""
import hashlib
import html
import os
from pathlib import Path

import streamlit as st

from biblio import config, rag

st.set_page_config(page_title="Assistant bibliographique", page_icon="📚", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 980px;}
.hero {background: linear-gradient(120deg, #1F3A5F 0%, #1B7F8C 100%); color: #fff;
       padding: 1.4rem 1.6rem; border-radius: 14px; margin-bottom: 1.2rem;}
.hero h1 {margin: 0; font-size: 1.7rem; color: #fff;}
.hero p {margin: .3rem 0 0 0; opacity: .9; font-size: .98rem;}
.src {border-left: 4px solid #1B7F8C; background: rgba(27,127,140,.08);
      padding: .55rem .8rem; border-radius: 6px; margin-bottom: .55rem; font-size: .9rem;}
.src .score {float: right; opacity: .65; font-size: .8rem;}
.src i {opacity: .8;}
</style>
""", unsafe_allow_html=True)


def index_ready() -> bool:
    return (config.INDEX_DIR / "faiss.index").exists() and (config.INDEX_DIR / "chunks.json").exists()


def index_stamp() -> float:
    return (config.INDEX_DIR / "faiss.index").stat().st_mtime if index_ready() else 0.0


KEY_VARS = {"groq": ["GROQ_API_KEY", "OPENAI_API_KEY"], "openai": ["OPENAI_API_KEY"], "anthropic": ["ANTHROPIC_API_KEY"]}


def key_var() -> str:
    return KEY_VARS.get(config.LLM_PROVIDER, ["API_KEY"])[0]


def has_key() -> bool:
    return config.LLM_PROVIDER == "echo" or any(os.getenv(v) for v in KEY_VARS.get(config.LLM_PROVIDER, []))


def key_id() -> str:
    raw = "|".join(os.getenv(v, "") for v in KEY_VARS.get(config.LLM_PROVIDER, []))
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


@st.cache_resource(show_spinner="Chargement du modèle d'embeddings et de l'index...")
def load_assistant(stamp: float, key_fingerprint: str):
    return rag.Assistant()


def render_sources(sources):
    if not sources:
        return
    with st.expander(f"📎 Sources ({len(sources)})", expanded=False):
        for s in sources:
            st.markdown(
                f"<div class='src'><b>[{s['ref']}]</b> {html.escape(s['source'])} · page {s['page']}"
                f"<span class='score'>similarité {s['score']}</span><br>"
                f"<i>{html.escape(s['extrait'])}…</i></div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- barre latérale
with st.sidebar:
    st.header("📁 Corpus")
    config.PDF_DIR.mkdir(parents=True, exist_ok=True)
    uploads = st.file_uploader("Ajouter des articles PDF", type="pdf", accept_multiple_files=True)
    if uploads:
        for f in uploads:
            (config.PDF_DIR / Path(f.name).name).write_bytes(f.getbuffer())
        st.caption(f"{len(uploads)} fichier(s) enregistré(s) dans data/pdfs")

    pdfs = sorted(config.PDF_DIR.glob("*.pdf"))
    st.write(f"**{len(pdfs)}** PDF dans le corpus")
    if pdfs:
        with st.expander("Voir les fichiers"):
            for p in pdfs:
                st.caption(f"• {p.name}")

    if st.button("⚙️ Indexer / réindexer", use_container_width=True, disabled=not pdfs, type="primary"):
        with st.spinner("Extraction, embeddings, index FAISS..."):
            try:
                meta = rag.ingest()
                load_assistant.clear()
                st.success(f"Index créé : {meta['n_pdf']} PDF, {meta['n_chunks']} passages")
            except Exception as e:
                st.error(f"Échec de l'indexation : {e}")

    st.divider()
    st.header("🔑 Clé API")
    if has_key():
        st.caption(f"✅ Clé détectée pour « {config.LLM_PROVIDER} »")
    else:
        st.warning(f"Aucune clé trouvée pour « {config.LLM_PROVIDER} ». Colle-la ci-dessous ou ajoute {key_var()} dans le fichier .env.")
    typed = st.text_input("Coller une clé API (gardée en mémoire, jamais enregistrée)", type="password")
    if typed:
        os.environ[key_var()] = typed.strip()

    st.divider()
    st.header("🔧 Réglages")
    top_k = st.slider("Passages utilisés (top-k)", 1, 10, config.TOP_K)
    st.caption(f"LLM : {config.LLM_PROVIDER} / {config.LLM_MODEL}")
    st.caption(f"Embeddings : {config.EMBED_PROVIDER} / {config.EMBED_MODEL}")
    if st.button("🗑️ Effacer la conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------------- page principale
st.markdown("""<div class='hero'><h1>📚 Assistant de recherche bibliographique</h1>
<p>Pose une question en langage naturel sur tes articles scientifiques : chaque réponse cite ses sources (fichier et page).</p></div>""",
            unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

if not index_ready():
    st.info("1️⃣ Ajoute tes PDF dans la barre latérale (ou dans `data/pdfs/`)  \n2️⃣ Clique sur **Indexer / réindexer**  \n3️⃣ Pose ta question ici.")
    st.stop()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        render_sources(m.get("sources"))

question = st.chat_input("Ex. : Quelle méthode les auteurs utilisent-ils ?")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        if not has_key():
            st.error(f"Clé API manquante ({key_var()}). Ajoute-la dans la barre latérale ou dans le fichier .env.")
            st.stop()
        try:
            bot = load_assistant(index_stamp(), key_id())
            bot.top_k = top_k
            with st.spinner("Recherche dans le corpus et génération de la réponse..."):
                res = bot.ask(question)
            st.markdown(res["answer"])
            render_sources(res["sources"])
            st.session_state.messages.append({"role": "assistant", "content": res["answer"], "sources": res["sources"]})
        except Exception as e:
            st.error(f"Erreur : {e}")
