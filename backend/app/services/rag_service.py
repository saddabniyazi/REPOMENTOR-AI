"""
RAG service: the "retriever -> prompt -> GPT -> answer" half of the
pipeline described in the architecture diagram.

Design notes:
- Retrieval and generation are split into two functions so the router can
  persist the retrieved sources *before* streaming starts (needed to show
  "Sources:" in the UI reliably even if the client disconnects mid-stream).
- A single, carefully written system prompt handles every quick-action in
  the spec (explain project, explain file, find bugs, generate README,
  generate API docs, etc.) because they are all "answer using retrieved
  code context" tasks — the differentiation is driven by the user's
  question text itself, which the LLM is well-suited to interpret.
"""

from typing import AsyncGenerator, List, Tuple

from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import get_settings
from app.services.vector_store_service import get_or_create_collection

settings = get_settings()

SYSTEM_PROMPT = """You are RepoMentor AI, a senior software engineer assistant that helps developers understand an unfamiliar codebase.

You are given:
1. A user question about a specific code repository.
2. A set of retrieved code/document snippets from that repository, each labeled with its file path.

Rules:
- Answer ONLY using the retrieved context below.
- If the context does not contain enough information, say so explicitly.
- Never invent APIs, functions or filenames.
- Mention relevant file paths in your answer.
- Use Markdown formatting.
- Be concise and accurate.

Retrieved context:
----------------
{context}
----------------
"""


def _format_context(chunks: List[Document]) -> str:
    parts = []
    for chunk in chunks:
        source = chunk.metadata.get("source", "unknown")
        parts.append(f"[FILE: {source}]\n{chunk.page_content}")
    return "\n\n---\n\n".join(parts)


def retrieve_relevant_chunks(collection_name: str, question: str) -> List[Document]:
    """Retrieve relevant chunks from the vector database."""
    store = get_or_create_collection(collection_name)
    return store.similarity_search(question, k=settings.retrieval_top_k)


def extract_unique_sources(chunks: List[Document]) -> List[str]:
    """Extract unique source filenames."""
    seen = []
    for chunk in chunks:
        source = chunk.metadata.get("source")
        if source and source not in seen:
            seen.append(source)
    return seen


async def stream_answer(
    collection_name: str,
    question: str,
    chat_history: List[Tuple[str, str]],
) -> AsyncGenerator[str, None]:
    """
    Generate streamed answers using Gemini.
    """

    chunks = retrieve_relevant_chunks(collection_name, question)
    context = (
        _format_context(chunks)
        if chunks
        else "No relevant context was found."
    )

    llm = ChatGoogleGenerativeAI(
        model=settings.chat_model,
        google_api_key=settings.google_api_key,
        temperature=0.2,
    )

    messages = [
        ("system", SYSTEM_PROMPT.format(context=context))
    ]

    # Keep last 6 messages
    messages.extend(chat_history[-6:])

    messages.append(
        ("human", question)
    )

    async for chunk in llm.astream(messages):
        if chunk.content:
            yield chunk.content