"""Persistent FAISS retrieval for FitFusion AI (local, single process)."""
from pathlib import Path
import logging
import time

log = logging.getLogger("fitfusion.performance")
from functools import lru_cache
from threading import RLock
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings
import faiss

BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DIR = BASE_DIR / 'faiss_index'
MODEL_NAME = 'sentence-transformers/all-MiniLM-L6-v2'
index_lock = RLock()
model_lock = RLock()

def get_embeddings():
    with model_lock:
        return _get_embeddings()

@lru_cache(maxsize=1)
def _get_embeddings():
    started = time.perf_counter()
    options = dict(model_name=MODEL_NAME, encode_kwargs={'normalize_embeddings': True})
    try:
        model = HuggingFaceEmbeddings(**options, model_kwargs={'device': 'cpu', 'local_files_only': True})
        log.warning("Embedding model loaded from local cache in %.3fs", time.perf_counter() - started)
    except (OSError, ValueError):
        log.warning("Local embedding model unavailable; trying normal Hugging Face loading")
        model = HuggingFaceEmbeddings(**options, model_kwargs={'device': 'cpu'})
        log.warning("Embedding model loaded in %.3fs", time.perf_counter() - started)
    return model

class LazyEmbeddings(Embeddings):
    def embed_documents(self, texts):
        with model_lock:
            return get_embeddings().embed_documents(texts)
    def embed_query(self, text):
        with model_lock:
            return get_embeddings().embed_query(text)

embeddings = LazyEmbeddings()

@lru_cache(maxsize=1)
def _load_vectorstore(signature):
    # Only load index files created locally by this project. FAISS metadata uses pickle.
    with index_lock:
        a, b = VECTOR_DIR / 'index.faiss', VECTOR_DIR / 'index.pkl'
        if a.exists() and b.exists():
            return FAISS.load_local(str(VECTOR_DIR), embeddings, allow_dangerous_deserialization=True)
        if a.exists() or b.exists():
            raise RuntimeError('Incomplete FAISS index. Rebuild with python src/ingest.py.')
        return FAISS(embeddings, faiss.IndexFlatL2(384), InMemoryDocstore(), {})

def get_vectorstore():
    with index_lock:
        files = [VECTOR_DIR / name for name in ("index.faiss", "index.pkl")]
        signature = tuple((p.stat().st_mtime_ns, p.stat().st_size) if p.exists() else None for p in files)
        return _load_vectorstore(signature)

def save_vectorstore(store):
    with index_lock:
        VECTOR_DIR.mkdir(parents=True, exist_ok=True)
        store.save_local(str(VECTOR_DIR))
        _load_vectorstore.cache_clear()

def search_documents_with_scores(query, k=4, metadata_filter=None):
    if not query or not query.strip():
        return []
    started = time.perf_counter()
    store = get_vectorstore()
    log.warning("FAISS index access %.3fs", time.perf_counter() - started)
    with index_lock:
        if not store.index.ntotal:
            return []
        kwargs = {'k': max(1, min(int(k), 10))}
        if metadata_filter:
            kwargs.update(filter=metadata_filter, fetch_k=store.index.ntotal)
    started = time.perf_counter()
    vector = embeddings.embed_query(query.strip())
    log.warning("Query embedding (including any initialization wait) %.3fs", time.perf_counter() - started)
    started = time.perf_counter()
    with index_lock:
        results = store.similarity_search_with_score_by_vector(vector, **kwargs)
    log.warning("FAISS search %.3fs", time.perf_counter() - started)
    return results

def search_documents(query, k=4, metadata_filter=None):
    return [doc for doc, _ in search_documents_with_scores(query, k, metadata_filter)]


def warm_up_retrieval():
    """Load the same index and encoder used by live requests."""
    started = time.perf_counter()
    store = get_vectorstore()
    if store.index.ntotal:
        embeddings.embed_query("fitness warm up")
    log.warning("Retrieval warm-up complete in %.3fs", time.perf_counter() - started)
