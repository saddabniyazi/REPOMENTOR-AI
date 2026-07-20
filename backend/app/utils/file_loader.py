"""
Walks an extracted project directory, filters out ignored folders/files,
and loads each supported source file into a LangChain `Document`.

We use plain filesystem walking + `TextLoader` per file rather than
LangChain's `DirectoryLoader` with a single glob, because we need
per-directory ignore logic (node_modules, dist, .git, venv, ...) which a
single glob pattern can't express cleanly.
"""
import os
from typing import List

from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document

from app.utils.ignore_patterns import is_ignored_dir, is_supported_file, MAX_FILE_SIZE_BYTES


def load_repository_documents(root_dir: str) -> List[Document]:
    """
    Walk `root_dir`, load every supported file into a LangChain Document,
    and stamp each with metadata (relative path, extension) used later for
    citing sources in chat answers.
    """
    documents: List[Document] = []

    for current_dir, sub_dirs, file_names in os.walk(root_dir):
        # Prune ignored directories in-place so os.walk doesn't descend into them.
        sub_dirs[:] = [d for d in sub_dirs if not is_ignored_dir(d)]

        for file_name in file_names:
            if not is_supported_file(file_name):
                continue

            full_path = os.path.join(current_dir, file_name)

            try:
                if os.path.getsize(full_path) > MAX_FILE_SIZE_BYTES:
                    continue  # skip abnormally large files (likely generated/lockfiles)

                loader = TextLoader(full_path, encoding="utf-8", autodetect_encoding=True)
                loaded_docs = loader.load()
            except Exception:
                # Skip unreadable / binary-disguised-as-text files rather than
                # failing the whole ingestion job.
                continue

            relative_path = os.path.relpath(full_path, root_dir).replace(os.sep, "/")
            extension = os.path.splitext(file_name)[1]

            for doc in loaded_docs:
                doc.metadata = {
                    "source": relative_path,
                    "extension": extension,
                    "file_name": file_name,
                }
                documents.append(doc)

    return documents
