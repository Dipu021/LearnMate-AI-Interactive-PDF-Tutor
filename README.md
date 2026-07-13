# 📚 LearnMate AI – Interactive PDF Tutor

<div align="center">

**AI-Powered Document Question Answering System**

Upload PDFs or images and chat with your documents using Hybrid Retrieval (FAISS + BM25), OCR, Conversational Memory, and Groq-powered Large Language Models.

</div>

---

## 🚀 Overview

LearnMate AI is a real-time document intelligence system that enables users to upload PDFs or images and interact with their content through natural language conversations.

The system combines:

• Semantic Search
• Hybrid Retrieval (FAISS + BM25)
• OCR for scanned documents
• Conversational Memory
• High-speed LLM inference using the Groq API

This allows users to ask questions, request summaries, and perform follow-up queries while maintaining conversational context.

---

## ✨ Features

### 📄 Document Processing

* Upload PDF documents
* Upload image files
* OCR support for scanned documents
* Automatic text extraction

### 🧠 AI-Powered Question Answering

* Real-time document chat
* Context-aware responses
* Follow-up question support
* Prompt-engineered RAG pipeline
* Powered by Groq-hosted LLMs for low-latency responses

### 🔍 Hybrid Retrieval

* Dense vector search using FAISS
* Sparse keyword search using BM25
* Improved retrieval accuracy through hybrid ranking

### 💬 Conversational Memory

* Maintains chat history
* Understands contextual follow-up questions
* Session-based conversation management

### ⚡ Backend Infrastructure

* FastAPI-based REST API
* Session isolation for multiple users
* Efficient document indexing and retrieval

---

## 🏗️ System Architecture

```text
                    ┌─────────────────┐
                    │      User       │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │    FastAPI API  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Session Manager │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Document Loader │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ OCR + Chunking  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Embedding Model │
                    │   MiniLM        │
                    └────────┬────────┘
                             │
            ┌────────────────┴────────────────┐
            ▼                                 ▼
    ┌───────────────┐                 ┌───────────────┐
    │     FAISS     │                 │     BM25      │
    └───────┬───────┘                 └───────┬───────┘
            └───────────┬─────────────────────┘
                        ▼
              Hybrid Retrieval Layer
                        │
                        ▼
                  Prompt Engineering
                        │
                        ▼
                  Groq API
                        │
                        ▼
                  Large Language Model
                        │
                        ▼
                  Response
```

---

## 📂 Project Structure

```text
LearnMate-AI-Interactive-PDF-Tutor/
│
├── app_realtime.py
│   └── FastAPI application entry point
│
├── realtime_qa_chain.py
│   └── RAG pipeline and conversation workflow
│
├── session_store.py
│   └── Session management and retrieval storage
│
├── document_ingestion.py
│   └── PDF parsing, OCR, and chunk generation
│
├── system_prompts.py
│   └── Prompt templates and instructions
│
├── uploads/
│   └── Temporary uploaded files
│
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/LearnMate-AI-Interactive-PDF-Tutor.git

cd LearnMate-AI-Interactive-PDF-Tutor
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

#### Linux / macOS

```bash
source venv/bin/activate
```

#### Windows

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
```

## ▶️ Running the Application

Start the FastAPI server:

```bash
uvicorn app_realtime:app --reload --port 8000
```

Application will be available at:

```text
http://127.0.0.1:8000
```

---

## 🔄 RAG Workflow

```text
Document Upload
      │
      ▼
Text Extraction / OCR
      │
      ▼
Chunk Creation
      │
      ▼
Embedding Generation
      │
      ▼
FAISS Indexing + BM25 Indexing
      │
      ▼
User Query
      │
      ▼
Hybrid Retrieval
      │
      ▼
Prompt Construction
      │
      ▼
Groq API
      │
      ▼
LLM Response
```

---

## 🛠️ Tech Stack

| Category        | Technology                     |
| --------------- | ------------------------------ |
| Backend         | FastAPI                        |
| LLM             | Groq API                         |
| Embeddings      | Sentence Transformers (MiniLM) |
| Vector Database | FAISS                          |
| Retrieval       | BM25                           |
| OCR             | Tesseract OCR                  |
| PDF Processing  | PyMuPDF                        |
| Language        | Python                         |

---

## 📌 Notes

* Configure a valid Groq API key in the `.env` file before starting the application.
* Initial embedding model download may take a few minutes.
* Best performance is achieved with text-based PDFs.
* OCR accuracy depends on image quality and document clarity.
* Each session maintains isolated document context.

---

## 🎯 Use Cases

* Academic document tutoring
* Research paper exploration
* Legal and policy document analysis
* Internal knowledge base Q&A
* Technical documentation assistance
* Enterprise document intelligence

---

## 👨‍💻 Authors

Developed by:

* **Dipu Thakur**

---

## ⭐ Future Enhancements

• Streamlit / React Frontend
• Multi-document chat
• Citation and source highlighting
• PostgreSQL + pgvector support
• Document summarization
• User authentication
• Docker deployment
• Render / AWS deployment
• Support for multiple LLM providers (Groq, OpenAI, Gemini, Ollama)

---

## 📜 License

This project is intended for educational and research purposes.
