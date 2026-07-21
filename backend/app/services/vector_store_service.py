"""
FAISS vector store wrapper.

Each repository gets its own FAISS index stored on disk.
"""

import os
import shutil

from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import get_settings

settings = get_settings()

_embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model,
    google_api_key=settings.google_api_key,
)


def _collection_path(collection_name: str) -> str:
    """
    Returns the folder path where this repository's FAISS index is stored.
    """
    base = settings.chroma_persist_dir
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, collection_name)


def get_or_create_collection(collection_name: str):
    """
    Load an existing FAISS index if present.
    Otherwise create a new empty FAISS index.
    """

    path = _collection_path(collection_name)

    if os.path.exists(path):
        return FAISS.load_local(
            folder_path=path,
            embeddings=_embeddings,
            allow_dangerous_deserialization=True,
        )

    # Create an empty FAISS database.
    #
    # FAISS cannot be completely empty,
    # so we initialize it with one dummy document.
    store = FAISS.from_texts(
        texts=["RepoMentor Initialization"],
        embedding=_embeddings,
        metadatas=[{"source": "__init__"}],
    )

    return store


def save_collection(store, collection_name: str):
    """
    Persist FAISS index to disk.
    """

    path = _collection_path(collection_name)

    os.makedirs(path, exist_ok=True)

    store.save_local(path)


def delete_collection(collection_name: str):
    """
    Delete the FAISS index from disk.
    """

    path = _collection_path(collection_name)

    if os.path.exists(path):
        shutil.rmtree(path)