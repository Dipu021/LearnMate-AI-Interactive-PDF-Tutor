# 📚 LearnMate-AI-Interactive-PDF-Tutor

LearnMate is a **real-time AI-powered document Q&A system** that allows you to upload PDFs or images and instantly chat with them using an LLM (via Ollama). It supports semantic search, OCR, hybrid retrieval (BM25 + FAISS), and conversational memory for follow-up questions.

---

## 🚀 Features

- 📄 Upload PDFs and images (OCR supported)
- 🧠 AI-powered Q&A using local LLMs (Ollama)
- 🔍 Hybrid retrieval (FAISS + BM25)
- 💬 Conversational memory (follow-up questions supported)
- ⚡ Real-time FastAPI backend
- 🧩 Session-based document isolation
- 🖼 OCR support for scanned PDFs and images
- 🧠 Smart query classification (CASUAL / QUERY / FOLLOWUP)

---

## 🏗️ Architecture

User → FastAPI → Session Store → Document Ingestion → Chunking
↓
Embeddings (MiniLM)
↓
FAISS + BM25 Hybrid Retrieval
↓
Prompt Engineering (RAG)
↓
Ollama LLM Response


---

## 📁 Project Structure
LearnMate-AI-Interactive-PDF-Tutor/
│
├── app_realtime.py # FastAPI backend
├── realtime_qa_chain.py # RAG + conversation logic
├── session_store.py # FAISS + BM25 session memory
├── document_ingestion.py # PDF/Image parsing + OCR + chunking
├── system_prompts.py # Prompt templates
├── uploads/ # Temporary uploaded files
└── README.md


---

## ⚙️ Installation

### 1. Clone the repo
```bash
git clone https://github.com/your-username/LearnMate-AI-Interactive-PDF-Tutor.git
cd LearnMate-AI-Interactive-PDF-Tutor

---

2. Create virtual environment

    ```bash
    python -m venv venv

    # Linux / Mac
    source venv/bin/activate

    # Windows
    venv\Scripts\activate

3. Install dependencies
    pip install -r requirements.txt

4. Install Ollama

    Download and install Ollama:
    https://ollama.com

Run model:
    ollama run Qwen2.5-3B

▶Run the Project
    uvicorn app_realtime:app --reload --port 8000

    Server will start at:
    http://127.0.0.1:8000

📌 Notes
    . Make sure Ollama is running before querying
    . First embedding model download may take time
    . Works best with clean, text-based PDFs
    . Scanned PDFs rely on OCR quality

🧠 Tech Stack
        . FastAPI
        . Ollama (Local LLMs)
        . SentenceTransformers (MiniLM)
        . FAISS
        . BM25
        . PyMuPDF
        . Tesseract OCR

🧑‍💻 Authors

Built for learning RAG systems, document AI, and real-time LLM pipelines.

Developed by:
- DIPU THAKUR
- RAJEEV KUMAR SINGH