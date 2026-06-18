# session_store.py

import uuid
import numpy as np
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import faiss

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 5
ALPHA = 0.5

print("[SessionStore] Loading embedding model...")
_embedder = SentenceTransformer(EMBEDDING_MODEL)
print("[SessionStore] Embedding model ready.")


class DocumentSession:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.chunks: List[str] = []
        self.embeddings: List[np.ndarray] = []
        self.faiss_index = None
        self.bm25 = None
        self.doc_names: List[str] = []

    def add_document(self, chunks: List[str], doc_name: str):
        if not chunks:
            return

        self.doc_names.extend([doc_name] * len(chunks))
        self.chunks.extend(chunks)

        new_embeddings = _embedder.encode(
            chunks,
            show_progress_bar=False,
            convert_to_numpy=True
        )
        self.embeddings.extend(new_embeddings)

        all_embs = np.array(self.embeddings).astype("float32")
        faiss.normalize_L2(all_embs)

        dim = all_embs.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dim)
        self.faiss_index.add(all_embs)

        tokenized = [c.lower().split() for c in self.chunks]
        self.bm25 = BM25Okapi(tokenized)

        print(f"[Session {self.session_id}] Indexed {len(chunks)} chunks from {doc_name}")

    def retrieve(self, query: str, top_k: int = TOP_K, alpha: float = ALPHA):
        if not self.chunks:
            return []

        k = min(top_k, len(self.chunks))

        tokenized_query = query.lower().split()
        bm25_scores = np.array(self.bm25.get_scores(tokenized_query))

        bm25_max = bm25_scores.max()
        if bm25_max > 0:
            bm25_scores = bm25_scores / bm25_max

        query_emb = _embedder.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(query_emb)

        scores, indices = self.faiss_index.search(query_emb, k)

        faiss_scores = np.zeros(len(self.chunks))
        for idx, score in zip(indices[0], scores[0]):
            if idx != -1:
                faiss_scores[idx] = score

        faiss_max = faiss_scores.max()
        if faiss_max > 0:
            faiss_scores = faiss_scores / faiss_max

        hybrid = alpha * faiss_scores + (1 - alpha) * bm25_scores

        top_idx = np.argsort(hybrid)[::-1][:k]
        return [self.chunks[i] for i in top_idx if hybrid[i] > 0]

    def is_empty(self):
        return len(self.chunks) == 0

    def summary(self):
        return {
            "session_id": self.session_id,
            "total_chunks": len(self.chunks),
            "documents": list(dict.fromkeys(self.doc_names))
        }


# -------------------------
# GLOBAL SESSION STORAGE
# -------------------------

_sessions: Dict[str, DocumentSession] = {}


def create_session():
    sid = str(uuid.uuid4())
    _sessions[sid] = DocumentSession(sid)
    print(f"[SessionStore] Created session: {sid}")
    return sid


def get_session(session_id: str):
    if session_id not in _sessions:
        raise KeyError(f"Session '{session_id}' not found.")
    return _sessions[session_id]


def delete_session(session_id: str):
    if session_id in _sessions:
        del _sessions[session_id]
        print(f"[SessionStore] Deleted session: {session_id}")


# ✅ FIX: THIS WAS MISSING / BROKEN
def session_exists(session_id: str) -> bool:
    return session_id in _sessions