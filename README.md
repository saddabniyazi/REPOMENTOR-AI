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

## Trying it out (sample repo)

This project ships with **`sample-repo.zip`** — a small FastAPI task-management API ("TaskFlow API") with JWT authentication, so the demo questions in the spec are directly answerable:

- "Explain this project" → overview of TaskFlow's structure
- "How does authentication work?" / "How does login work?" → walks through `auth_service.py` + `routes/auth.py`
- "Where is JWT implemented?" → points to `utils/jwt_handler.py` and `utils/security.py`
- "Which APIs are available?" → lists `/api/auth`, `/api/users`, `/api/tasks` endpoints
- "Find bugs" → the sample intentionally includes a couple of realistic issues (a plain SHA-256 password hash instead of bcrypt, and an unhandled `ValueError` in `mark_task_complete`) for the assistant to catch

## Future Improvements

- **Background ingestion queue** (Celery/RQ) so large monorepos don't block the upload request
- **Incremental re-indexing** — detect changed files on re-upload instead of re-embedding everything
- **GitHub OAuth integration** — clone directly from a repo URL instead of requiring a manual ZIP
- **Multi-turn agentic tool use** — let the LLM decide to re-query the retriever mid-answer (e.g. via LangGraph)
- **Hybrid search** (keyword + vector) for exact symbol/identifier lookups
- **Authentication & per-user repository ownership** for multi-tenant deployments
- **Syntax-aware chunking with tree-sitter** instead of character-based splitting, for even better code boundary detection
- **Usage analytics & cost tracking** per repository/session
- **Deployment**: containerize with Docker Compose (FastAPI + Next.js + persisted volumes for ChromaDB/SQLite), deploy backend to Render/Fly.io and frontend to Vercel

## Resume Description

> **RepoMentor AI — AI Codebase Assistant (RAG)**
> Built a full-stack GenAI application enabling engineers to upload a GitHub repository and chat with their codebase using Retrieval-Augmented Generation. Designed a code-aware ingestion pipeline (ZIP extraction, directory filtering, chunking, OpenAI embeddings) persisting vectors to per-repository ChromaDB collections; built a FastAPI backend with SSE-streamed LLM responses and source-cited answers, and a Next.js 15 + TypeScript + Tailwind chat UI. Stack: FastAPI, LangChain, OpenAI API, ChromaDB, SQLite, Next.js, TypeScript.

**Bullet-point variants for different resume sections:**
- Designed and implemented a RAG pipeline (LangChain, ChromaDB, OpenAI embeddings) to enable natural-language Q&A over arbitrary codebases, with per-repository vector isolation for multi-tenant safety.
- Built a FastAPI backend exposing REST + Server-Sent Events endpoints for repository ingestion and streaming AI chat, backed by SQLAlchemy/SQLite for session and metadata management.
- Developed a responsive, dark-themed Next.js 15 + TypeScript chat interface with real-time token streaming, source-file citations, and a component library modeled on shadcn/ui.
- Engineered a code-aware text chunking strategy (function/class-boundary-preferring splitters) that improved retrieval relevance for code-explanation queries.

## 20 Interview Questions & Answers

**1. What problem does RepoMentor AI solve?**
It lets engineers understand an unfamiliar codebase quickly by asking natural-language questions (e.g. "how does auth work?") instead of manually reading through files, with every answer grounded in and cited to the actual source code via RAG.

**2. Walk me through the RAG pipeline end to end.**
Upload → safe ZIP extraction → filesystem walk with ignore rules → load supported file types into LangChain Documents → split into code-aware chunks via `RecursiveCharacterTextSplitter` → embed each chunk with OpenAI's `text-embedding-3-small` → store vectors + metadata in a per-repo ChromaDB collection → at query time, similarity search retrieves the top-k chunks → chunks + question + chat history go into a grounding prompt sent to GPT-4o-mini → the answer streams back with cited source files.

**3. Why did you choose ChromaDB over another vector database (e.g. Pinecone, FAISS, Weaviate)?**
ChromaDB is open-source, runs embedded/self-hosted with zero external infrastructure, and persists to local disk — ideal for a project that needs to "just work" after `pip install`. Pinecone/Weaviate require a hosted service and API keys; FAISS has no built-in persistence/metadata layer as convenient as Chroma's. For production scale beyond a single-node deployment, I'd evaluate a managed option.

**4. Why split code-aware instead of using a fixed character chunk size?**
Fixed-size splitting can cut a chunk mid-function, destroying local semantic coherence and hurting retrieval quality. I ordered the splitter's separators to prefer breaking on `class`/`def`/blank-line boundaries first, falling back to smaller units only when necessary — this keeps most chunks representing a complete logical unit of code.

**5. How do you prevent the LLM from hallucinating APIs or files that don't exist?**
The system prompt explicitly instructs the model to answer *only* from the retrieved context and to say so explicitly if the context is insufficient, rather than inventing details. Every claim is also expected to cite a real file path from the retrieved chunks, which the UI displays as a distinct "Sources" section, making hallucinated file names immediately visible to the user.

**6. Why one ChromaDB collection per repository instead of one big collection with a repo_id filter?**
Isolation and simplicity. A separate collection guarantees a query can never accidentally retrieve chunks from a different repository (no risk of a filter bug leaking data), and it makes deleting a repository's data trivial (`delete_collection`) rather than requiring a filtered bulk delete.

**7. How does the streaming implementation work?**
The backend uses `sse-starlette` to expose `/api/chat/query` as a Server-Sent Events endpoint. The retriever runs first synchronously (so the "sources" event can be sent immediately), then `ChatOpenAI(streaming=True).astream()` yields tokens as an async generator, each wrapped in a `token` SSE event. The frontend reads the response body as a stream, splits on blank-line-delimited SSE frames, and appends tokens to the assistant's message in React state as they arrive.

**8. Why SQLite instead of Postgres/MySQL?**
For a project meant to run immediately after `pip install` with zero external services, SQLite removes the need to stand up a database server — it's a single file, zero-config, and sufficient for the metadata/chat-history workload here (not the vector search, which is Chroma's job). The SQLAlchemy layer means swapping to Postgres later is a one-line connection-string change.

**9. How do you handle malicious or malformed ZIP files?**
`safe_extract_zip` checks every archive member's resolved path against the target extraction directory before extracting, rejecting any entry that would escape it via `../` traversal ("zip slip"). Uploads are also size-capped (`MAX_UPLOAD_MB`), and unreadable/binary files are skipped rather than crashing the ingestion job.

**10. What happens if ingestion fails partway through?**
The `Repository` row is created with `status="processing"` before any parsing starts. If an error occurs (bad zip, no supported files, unexpected exception), it's caught, the row's status is set to `"failed"` with an `error_message`, and the API returns a 422/500 — the frontend polls repository status and displays the failure reason instead of a stuck loading spinner.

**11. How would you scale this to very large monorepos?**
Move ingestion off the request thread into a background job queue (Celery/RQ/arq) so the upload endpoint returns immediately and the client polls status. I'd also add incremental re-indexing (hash each file, only re-embed changed ones), batch embedding calls, and consider chunk-level deduplication for generated/vendored code that slipped past the ignore list.

**12. Why GPT-4o-mini instead of GPT-4.1 or a larger model?**
It's a strong cost/latency/quality tradeoff for a RAG Q&A use case where most of the "knowledge" already comes from the retrieved context rather than the model's parametric knowledge. The model is swappable via the `OPENAI_CHAT_MODEL` env var, so upgrading to GPT-4.1 for higher-stakes use cases (e.g. "find bugs" on security-critical code) is a config change, not a code change.

**13. How is multi-turn conversation handled?**
Each chat session's prior messages are stored in SQLite. When answering a new question, the last 6 turns are fetched, converted to LangChain's `(role, content)` tuple format, and included in the prompt alongside the freshly retrieved context — this lets users ask follow-ups like "now find bugs in that file" without repeating context.

**14. What's the tradeoff of embedding whole files vs. chunking?**
Whole-file embeddings lose precision — a single vector has to represent everything in a file, diluting relevance for specific questions. Chunking (with slight overlap) lets retrieval surface the specific function/section relevant to a question, at the cost of needing more storage and potentially losing some whole-file context, which I partially mitigate by including multiple top-k chunks per file when relevant.

**15. How do you test that retrieval quality is good?**
In this project, correctness is validated qualitatively via the sample repo's known bugs/features (JWT location, auth flow, an intentionally unhandled exception) as ground truth. In a production setting, I'd build a small labeled eval set (question → expected source file(s)) and measure retrieval recall@k, plus track user feedback (thumbs up/down) on answers.

**16. Why FastAPI instead of Flask/Django for the backend?**
FastAPI gives native async support (needed for streaming LLM responses efficiently), automatic OpenAPI/Swagger docs, and Pydantic-based request/response validation out of the box — all a strong fit for an AI-heavy, I/O-bound service like this.

**17. How does the frontend avoid re-rendering issues while tokens stream in rapidly?**
The assistant's message content is stored as a single string in React state and updated via functional `setState` (`prev => prev.map(...)`), so React batches updates efficiently; the message list only re-renders the changed message. `ReactMarkdown` re-parses the growing string on each token, which is fine at this scale but would be a candidate for optimization (e.g. debounced rendering) at very high token rates.

**18. What security considerations did you address?**
Zip-slip protection on extraction, upload size limits, a file-size cap per ingested file, and per-repository vector isolation. What's *not* yet addressed (called out in Future Improvements): authentication/authorization for multi-user deployments, and rate limiting on the upload/chat endpoints.

**19. How would you add support for GitHub URLs instead of manual ZIP upload?**
Add an endpoint that accepts a repo URL, uses GitHub's codeload API to download the `archive/refs/heads/<branch>.zip`, and feeds it into the exact same `ingest_repository_zip` pipeline already built — the ingestion logic doesn't care how the ZIP arrived, so this is a thin addition rather than a redesign.

**20. What was the hardest part of building this project?**
Balancing retrieval quality against response latency/cost: too small a `chunk_size`/`top_k` misses relevant context for broad questions like "explain this project," while too large increases token cost and can dilute the prompt with irrelevant code. I tuned `CHUNK_SIZE=1200`, `CHUNK_OVERLAP=200`, and `RETRIEVAL_TOP_K=6` as reasonable defaults, all exposed as environment variables so they can be tuned per use case without code changes.
