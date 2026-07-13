import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

from . import session_store
from . import document_ingestion
from . import realtime_qa_chain
from fastapi.responses import FileResponse

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="Realtime RAG API",
    description="Upload PDFs or images and query them instantly via Ollama.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===========================================================
# MODELS
# ===========================================================

class QueryRequest(BaseModel):
    session_id: str
    query: str


class QueryResponse(BaseModel):
    session_id: str
    query: str
    answer: str


class SessionResponse(BaseModel):
    session_id: str
    message: str


class SessionInfoResponse(BaseModel):
    session_id: str
    total_chunks: int
    documents: List[str]


# App Interface
BASE_DIR = os.path.dirname(__file__)

@app.get("/")
async def home():
    return FileResponse(os.path.join(BASE_DIR, "frontend.html"))

# ===========================================================
# SESSION
# ===========================================================

@app.post("/session/create", response_model=SessionResponse)
def create_session():
    sid = session_store.create_session()
    return {
        "session_id": sid,
        "message": "Session created successfully"
    }


# ===========================================================
# UPLOAD
# ===========================================================

@app.post("/upload", response_model=SessionResponse)
async def upload_document(session_id: str, file: UploadFile = File(...)):

    # FIX 1: robust session validation
    if not session_store.session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail="Session not found. Create a session first using /session/create"
        )

    allowed = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp"}
    _, ext = os.path.splitext(file.filename.lower())

    if ext not in allowed:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    # save temp file
    temp_path = os.path.join(UPLOAD_DIR, f"{session_id}_{file.filename}")
    with open(temp_path, "wb") as f:
        f.write(file_bytes)

    try:
        chunks = document_ingestion.ingest_document(file_bytes, file.filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))

    session = session_store.get_session(session_id)
    session.add_document(chunks, file.filename)

    return {
        "session_id": session_id,
        "message": f"Uploaded {file.filename} ({len(chunks)} chunks indexed)"
    }


# ===========================================================
# QUERY
# ===========================================================

@app.post("/query", response_model=QueryResponse)
def query_document(req: QueryRequest):

    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Empty query")

    # FIX 2: safe session handling (no crashes)
    if not session_store.session_exists(req.session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    chain = realtime_qa_chain.get_chain(req.session_id)

    try:
        answer = chain.ask(req.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "session_id": req.session_id,
        "query": req.query,
        "answer": answer
    }


# ===========================================================
# CLEAR HISTORY
# ===========================================================

@app.post("/clear-history/{session_id}", response_model=SessionResponse)
def clear_history(session_id: str):

    if not session_store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    chain = realtime_qa_chain.get_chain(session_id)
    chain.clear_history()

    return {
        "session_id": session_id,
        "message": "History cleared"
    }


# ===========================================================
# SESSION INFO
# ===========================================================

@app.get("/session/{session_id}", response_model=SessionInfoResponse)
def session_info(session_id: str):

    if not session_store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    sess = session_store.get_session(session_id)
    return sess.summary()


# ===========================================================
# DELETE SESSION
# ===========================================================

@app.delete("/session/{session_id}", response_model=SessionResponse)
def delete_session(session_id: str):

    if not session_store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    # cleanup files
    for f in os.listdir(UPLOAD_DIR):
        if f.startswith(session_id):
            os.remove(os.path.join(UPLOAD_DIR, f))

    session_store.delete_session(session_id)
    realtime_qa_chain.remove_chain(session_id)

    return {
        "session_id": session_id,
        "message": "Session deleted"
    }


# ===========================================================
# HEALTH
# ===========================================================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "active_sessions": len(session_store._sessions)
    }


# ===========================================================
# RUN
# ===========================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app_realtime:app", host="0.0.0.0", port=8000, reload=True)