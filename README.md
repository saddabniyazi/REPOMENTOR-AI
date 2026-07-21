# RepoMentor AI

**An AI-powered GitHub Repository & Codebase Assistant.** Upload a repository as a ZIP file and chat with your codebase using Retrieval-Augmented Generation (RAG) — ask how features work, find bugs, generate documentation, and more, with every answer grounded in and cited to your actual source files.

![status](https://img.shields.io/badge/status-ready--to--run-brightgreen) ![python](https://img.shields.io/badge/python-3.12-blue) ![next](https://img.shields.io/badge/next.js-15-black)

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Architecture](#architecture)
4. [RAG Pipeline Explained](#rag-pipeline-explained)
5. [Project Structure](#project-structure)
6. [Setup Guide](#setup-guide)
7. [API Documentation](#api-documentation)
8. [Database Explanation](#database-explanation)
9. [Trying it out (sample repo)](#trying-it-out-sample-repo)
10. [Future Improvements](#future-improvements)
11. [Resume Description](#resume-description)
12. [20 Interview Questions & Answers](#20-interview-questions--answers)

---

## Features

- 📦 **Upload a ZIP repository** and get it fully indexed in seconds-to-minutes
- 🧹 **Smart filtering** — automatically ignores `node_modules`, `dist`, `build`, `.git`, `venv`
- ✂️ **Code-aware chunking** using `RecursiveCharacterTextSplitter` with separators tuned for source code
- 🧠 **Semantic search** over your codebase via OpenAI embeddings + ChromaDB
- 💬 **Conversational chat** with short-term memory across turns
- 📎 **Source citations** — every answer shows exactly which files it's grounded in
- ⚡ **Streaming responses** via Server-Sent Events (SSE), token-by-token
- 🎯 **Quick-action prompts** — Explain project, How does auth work, Find bugs, Generate README, Generate API docs, and more
- 🌙 **Dark, modern UI** built with Next.js 15, Tailwind CSS, and shadcn-style components
- 🗂️ **Multi-repository support** — each repo gets its own isolated vector collection

## Tech Stack

| Layer            | Technology                                                |
|-------------------|------------------------------------------------------------|
| Frontend          | Next.js 15 (App Router), TypeScript, Tailwind CSS, shadcn/ui-style components |
| Backend           | FastAPI, Python 3.12                                       |
| AI Orchestration  | LangChain                                                   |
| LLM               | OpenAI GPT-4o-mini (configurable to GPT-4.1)                |
| Embeddings        | OpenAI `text-embedding-3-small`                             |
| Vector Database   | ChromaDB (persisted to disk, one collection per repository) |
| Relational DB     | SQLite (via SQLAlchemy) — repositories, files, chat history |
| Parsing           | LangChain `TextLoader` + custom directory walker            |
| Streaming         | Server-Sent Events (`sse-starlette`)                        |

## Architecture

```
┌─────────────────┐        HTTP / SSE        ┌──────────────────────┐
│   Next.js UI     │ ───────────────────────► │      FastAPI          │
│  (Chat + Upload) │ ◄─────────────────────── │      Backend          │
└─────────────────┘                           └───────────┬──────────┘
                                                            │
                          ┌─────────────────────────────────┼─────────────────────────────┐
                          ▼                                 ▼                             ▼
                 ┌─────────────────┐              ┌──────────────────┐          ┌──────────────────┐
                 │  Ingestion       │              │  RAG Service       │          │  SQLite            │
                 │  Pipeline        │              │  (Retriever + LLM) │          │  (metadata, chat)   │
                 └────────┬─────────┘              └─────────┬──────────┘          └──────────────────┘
                          │                                  │
                          ▼                                  ▼
                 ┌─────────────────┐              ┌──────────────────┐
                 │  ChromaDB        │◄────────────►│  OpenAI API        │
                 │  (vector store)  │  embeddings   │  (Chat + Embeddings)│
                 └─────────────────┘               └──────────────────┘
```

### High-level request flow

1. **User uploads a ZIP** from the Next.js UI → `POST /api/upload`
2. **FastAPI** extracts, filters, chunks, embeds, and stores vectors in a **repo-specific ChromaDB collection**; metadata is saved to **SQLite**
3. **User asks a question** in the chat UI → `POST /api/chat/query`
4. Backend **retrieves the top-k relevant chunks** from ChromaDB via similarity search
5. Chunks + question + short chat history are sent to **GPT** with a grounding system prompt
6. The answer **streams back token-by-token** over SSE, along with the **source file names** used

## RAG Pipeline Explained

```
Upload
  ↓
Extract       →  safe_extract_zip() unzips the archive, guards against zip-slip path traversal
  ↓
Load Files    →  file_loader.py walks the tree, skips ignored dirs (node_modules, dist, build, .git, venv),
                  loads only supported extensions (.py .cpp .c .java .js .ts .tsx .md .txt .json .yaml)
  ↓
Chunk         →  chunker.py splits each file with RecursiveCharacterTextSplitter using code-aware
                  separators (class/function boundaries first, then blank lines, then hard cuts)
  ↓
Embeddings    →  Each chunk is embedded via OpenAI text-embedding-3-small
  ↓
ChromaDB      →  Vectors + metadata (source file, chunk index) are persisted in a per-repository
                  ChromaDB collection (repo_<uuid>) for isolation between repositories
  ↓
Retriever     →  On each question, ChromaDB similarity search returns the top-k (default 6) most
                  relevant chunks
  ↓
GPT           →  Retrieved chunks + question + last 6 turns of chat history are assembled into a
                  grounding system prompt and sent to GPT-4o-mini
  ↓
Answer        →  Streamed back to the UI token-by-token via SSE, with a deduplicated list of
                  source file names attached
```

**Why this design?**
- **Per-repo ChromaDB collections** give natural multi-tenant isolation — a question about Repo A can never retrieve chunks from Repo B.
- **Code-aware splitting** keeps functions/classes intact instead of cutting mid-statement, which meaningfully improves answer quality for "explain this function" style questions.
- **Grounding system prompt** explicitly instructs the model to only answer from retrieved context and cite files — this reduces hallucination, which is critical when the answers are about a specific codebase, not general knowledge.
- **SQLite + ChromaDB split**: structured metadata (repos, files, chat history) lives in SQLite for easy querying/joins; embeddings live in a purpose-built vector database. Each does what it's good at.

## Project Structure

```
repomentor-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI entrypoint
│   │   ├── config.py                  # Centralized settings (pydantic-settings)
│   │   ├── db/
│   │   │   ├── database.py            # SQLAlchemy engine/session
│   │   │   └── models.py              # Repository, IngestedFile, ChatSession, ChatMessage
│   │   ├── routers/
│   │   │   ├── upload.py              # POST /api/upload
│   │   │   ├── repos.py               # GET/DELETE /api/repos, quick-actions
│   │   │   └── chat.py                # Chat sessions + streaming query endpoint
│   │   ├── services/
│   │   │   ├── ingestion_service.py   # Orchestrates the full ingestion pipeline
│   │   │   ├── vector_store_service.py# ChromaDB collection access
│   │   │   └── rag_service.py         # Retriever + streaming GPT calls
│   │   ├── schemas/
│   │   │   ├── repo.py                # Pydantic schemas for repos
│   │   │   └── chat.py                # Pydantic schemas for chat
│   │   └── utils/
│   │       ├── zip_extractor.py       # Safe ZIP extraction
│   │       ├── file_loader.py         # Directory walk + file loading
│   │       ├── chunker.py             # Code-aware text splitting
│   │       └── ignore_patterns.py     # Ignore/supported-extension rules
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx               # Landing page (upload + recent repos)
│   │   │   ├── globals.css            # Dark theme design tokens
│   │   │   └── repo/[id]/page.tsx     # Chat page for a specific repository
│   │   ├── components/
│   │   │   ├── ui/                    # button, card, badge, textarea, skeleton
│   │   │   ├── upload/                # repo-dropzone, recent-repos
│   │   │   └── chat/                  # chat-panel, message-bubble, quick-actions, etc.
│   │   ├── hooks/use-chat.ts          # Chat session + SSE streaming state
│   │   ├── lib/{api.ts,utils.ts}
│   │   └── types/index.ts
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── .env.example
├── sample-repo/                       # Small FastAPI demo app (auth + JWT + tasks) to test with
├── sample-repo.zip                    # Pre-zipped, ready to upload immediately
└── README.md
```

## Setup Guide

### Prerequisites
- Python 3.12+
- Node.js 18.18+ (Node 20 LTS recommended)
- An OpenAI API key

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Open .env and set OPENAI_API_KEY=sk-...

uvicorn app.main:app --reload --port 8000
```

Backend runs at **http://localhost:8000** (docs at `http://localhost:8000/docs`).

### 2. Frontend

```bash
cd frontend
npm install

cp .env.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8000 (default is already correct)

npm run dev
```

Frontend runs at **http://localhost:3000**.

### 3. Try it

Open http://localhost:3000, drag in `sample-repo.zip` (included in this project), wait for indexing to finish, and start asking questions.

## API Documentation

Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|--------------|
| `POST` | `/api/upload` | Upload a `.zip` repository; runs the full ingestion pipeline synchronously and returns the `Repository` record |
| `GET` | `/api/repos` | List all ingested repositories, most recent first |
| `GET` | `/api/repos/{repo_id}` | Get a single repository's status/metadata |
| `GET` | `/api/repos/{repo_id}/files` | List all indexed files for a repository (path, size, chunk count) |
| `DELETE` | `/api/repos/{repo_id}` | Delete a repository and its ChromaDB collection |
| `GET` | `/api/repos/quick-actions` | Get the list of pre-built quick-action prompts shown in the UI |
| `POST` | `/api/chat/sessions` | Create a new chat session scoped to a repository |
| `GET` | `/api/chat/sessions/{session_id}/messages` | Fetch full message history for a session |
| `POST` | `/api/chat/query` | Ask a question; streams the answer back via Server-Sent Events |
| `GET` | `/api/health` | Health check |

### Example: streaming chat query

```bash
curl -N -X POST http://localhost:8000/api/chat/query \
  -H "Content-Type: application/json" \
  -d '{"session_id": "<session-id>", "question": "How does login work?"}'
```

SSE event stream:
```
data: {"type": "sources", "sources": ["app/routes/auth.py", "app/services/auth_service.py"]}
data: {"type": "token", "content": "The"}
data: {"type": "token", "content": " login"}
...
data: {"type": "done"}
```

Interactive Swagger docs are also auto-generated by FastAPI at `/docs`.

## Database Explanation

**SQLite** (via SQLAlchemy) stores structured, relational metadata:

- `repositories` — one row per uploaded repo: name, status (`processing`/`ready`/`failed`), file/chunk counts, its ChromaDB collection name
- `ingested_files` — one row per file that was successfully parsed and chunked
- `chat_sessions` — one conversation thread, scoped to a repository
- `chat_messages` — every user/assistant message, with assistant messages storing their cited sources as JSON

**ChromaDB** stores the actual vector embeddings, one **collection per repository** (`repo_<uuid>`), keeping vector search isolated between repos and avoiding any risk of cross-repository leakage.

This split (SQL for structured metadata, vector DB for embeddings) is a standard, production-appropriate RAG architecture pattern.

