"""
Ingestion service: orchestrates the full RAG ingestion pipeline.

    Upload -> Extract -> Load Files -> Chunk -> Embeddings -> ChromaDB

This module owns *only* the ingestion side effects (filesystem + vector
store + SQL bookkeeping). It has no knowledge of HTTP — the router layer
is responsible for translating this into request/response handling, which
keeps the service reusable/testable in isolation.
"""
import os
import shutil
import uuid
from collections import Counter

from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.models import Repository, IngestedFile
from app.services.vector_store_service import get_or_create_collection
from app.utils.chunker import split_documents_into_chunks
from app.utils.file_loader import load_repository_documents
from app.utils.zip_extractor import safe_extract_zip, UnsafeZipError

settings = get_settings()


class IngestionError(Exception):
    """Raised when a repository fails to ingest (bad zip, empty repo, etc.)."""


def ingest_repository_zip(db: Session, zip_path: str, original_filename: str) -> Repository:
    """
    Full ingestion pipeline for an uploaded ZIP file.

    Returns the persisted Repository row (status = "ready" or "failed").
    """
    repo_id = str(uuid.uuid4())
    collection_name = f"repo_{repo_id.replace('-', '')}"
    repo_name = os.path.splitext(original_filename)[0]

    repository = Repository(
        id=repo_id,
        name=repo_name,
        original_filename=original_filename,
        status="processing",
        collection_name=collection_name,
    )
    db.add(repository)
    db.commit()
    db.refresh(repository)

    extract_dir = os.path.join(settings.upload_dir, "extracted", repo_id)

    try:
        # 1. Extract
        try:
            project_root = safe_extract_zip(zip_path, extract_dir)
        except UnsafeZipError as e:
            raise IngestionError(str(e))

        # 2. Load files (respecting ignore rules)
        documents = load_repository_documents(project_root)
        if not documents:
            raise IngestionError(
                "No supported source files were found in this archive. "
                "Supported types: .py .cpp .c .java .js .ts .tsx .md .txt .json .yaml"
            )

        # 3. Chunk
        chunks = split_documents_into_chunks(documents)

        # 4 + 5. Embed & store in ChromaDB
        collection = get_or_create_collection(collection_name)
        collection.add_documents(chunks)

        # 6. Persist per-file bookkeeping in SQLite
        chunk_counts = Counter(c.metadata.get("source") for c in chunks)
        file_sizes = {
            doc.metadata["source"]: len(doc.page_content.encode("utf-8"))
            for doc in documents
        }
        for relative_path, count in chunk_counts.items():
            db.add(
                IngestedFile(
                    repository_id=repo_id,
                    relative_path=relative_path,
                    extension=os.path.splitext(relative_path)[1],
                    size_bytes=file_sizes.get(relative_path, 0),
                    chunk_count=count,
                )
            )

        repository.status = "ready"
        repository.file_count = len(chunk_counts)
        repository.chunk_count = len(chunks)
        db.commit()
        db.refresh(repository)
        return repository

    except IngestionError as e:
        repository.status = "failed"
        repository.error_message = str(e)
        db.commit()
        raise
    except Exception as e:  # noqa: BLE001 - convert unexpected errors to a clean failure state
        repository.status = "failed"
        repository.error_message = f"Unexpected error during ingestion: {e}"
        db.commit()
        raise IngestionError(str(e)) from e
    finally:
        # Clean up the extracted temp folder + original zip; embeddings and
        # SQLite metadata already persisted the information we need.
        shutil.rmtree(extract_dir, ignore_errors=True)
        if os.path.exists(zip_path):
            os.remove(zip_path)
