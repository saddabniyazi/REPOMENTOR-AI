"""
Thin wrapper around ChromaDB so the rest of the app never talks to Chroma
directly. Each ingested repository gets its own Chroma *collection*
(namespaced by `repo_<uuid>`), which gives natural multi-tenant isolation —
querying one repository can never leak chunks from another.
"""
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import get_settings

settings = get_settings()

_embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model,
    google_api_key=settings.google_api_key,
)


def get_or_create_collection(collection_name: str) -> Chroma:
    """
    Return a LangChain `Chroma` vector store bound to a specific collection
    name, persisted to disk under `CHROMA_PERSIST_DIR`.
    """
    return Chroma(
        collection_name=collection_name,
        embedding_function=_embeddings,
        persist_directory=settings.chroma_persist_dir,
    )


def delete_collection(collection_name: str) -> None:
    """Remove a repository's vectors entirely (used when deleting a repo)."""
    store = get_or_create_collection(collection_name)
    store.delete_collection()
