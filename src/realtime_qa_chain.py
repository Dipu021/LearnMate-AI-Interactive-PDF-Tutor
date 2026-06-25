import os
import requests
from collections import deque

from session_store import get_session
from system_prompts import *
from system_prompts import (
    RAG_PROMPT,
    CASUAL_RESPONSE_PROMPT,
    FALLBACK_PROMPT,
    CASUAL_CHECK_PROMPT,
    CONTEXT_CHECK_PROMPT,
)


OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

_history_store = {}
MAX_HISTORY = 6


def call_llm(prompt):
    r = requests.post(
        f"{OLLAMA}/api/generate",
        json={"model": MODEL, "prompt": prompt, "stream": False},
        timeout=120,
    )
    return r.json().get("response", "").strip()


def is_casual(query: str) -> bool:
    # FAST RULE-BASED FIRST (IMPORTANT FIX)
    q = query.lower().strip()
    casual_keywords = ["hi", "hello", "hey", "thanks", "thank you", "how are you", "bye"]
    if any(k in q for k in casual_keywords):
        return True

    prompt = CASUAL_CHECK_PROMPT.format(query=query)
    res = call_llm(prompt).upper()
    return "CASUAL" in res


def get_history(session_id):
    return _history_store.get(session_id, deque(maxlen=MAX_HISTORY))


def save_history(session_id, user, assistant):
    if session_id not in _history_store:
        _history_store[session_id] = deque(maxlen=MAX_HISTORY)
    _history_store[session_id].append((user, assistant))


class RealtimeQAChain:

    def __init__(self, session_id):
        self.session_id = session_id

    def ask(self, query: str):

        session = get_session(self.session_id)
        history = get_history(self.session_id)

        # 1. CASUAL FIX (FAST PATH)
        if is_casual(query):
            answer = call_llm(CASUAL_RESPONSE_PROMPT.format(query=query))
            save_history(self.session_id, query, answer)
            return answer

        # 2. SAFETY: session empty
        if session.is_empty():
            return "Please upload a document first."

        # 3. retrieval
        chunks = session.retrieve(query)

        if not chunks:
            return "No relevant information found in documents."

        context = "\n\n".join(chunks)

        hist_txt = "\n".join([f"User:{u}\nAssistant:{a}" for u, a in history])

        prompt = RAG_PROMPT.format(
            context=context,
            history=hist_txt,
            question=query,
        )

        answer = call_llm(prompt)

        if "CONTEXT_INSUFFICIENT" in answer:
            answer = call_llm(FALLBACK_PROMPT.format(question=query))

        save_history(self.session_id, query, answer)
        return answer


_chains = {}

def get_chain(session_id):
    if session_id not in _chains:
        _chains[session_id] = RealtimeQAChain(session_id)
    return _chains[session_id]