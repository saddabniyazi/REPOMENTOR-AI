# TaskFlow API

A small demo REST API for task management, built with FastAPI. Shipped as a
**sample repository** with RepoMentor AI so you can test the assistant
immediately after setup.

## Features

- User registration & login with JWT-based authentication
- Create, list, and complete tasks (scoped per user)
- In-memory storage (no external database required)

## Try asking RepoMentor AI

After uploading `sample-repo.zip`:

- "Explain this project"
- "How does authentication work?"
- "Where is JWT implemented?"
- "Which APIs are available?"
- "How does login work?"
- "Find bugs"
- "Suggest improvements"
- "Generate README"
- "Generate API documentation"

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
