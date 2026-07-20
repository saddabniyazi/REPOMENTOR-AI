"""
Splits loaded documents into embedding-sized chunks.

We use `RecursiveCharacterTextSplitter` with separators tuned for source
code (function/class boundaries, blank lines) so chunks stay semantically
coherent instead of being cut mid-statement.
"""
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings

settings = get_settings()

# Ordered from "most preferred break point" to "last resort" — the splitter
# tries each separator in turn before falling back to a hard character cut.
CODE_AWARE_SEPARATORS = [
    "\nclass ",
    "\ndef ",
    "\nfunction ",
    "\nexport ",
    "\n\n",
    "\n",
    " ",
    "",
]


def split_documents_into_chunks(documents: List[Document]) -> List[Document]:
    """Split a list of loaded Documents into smaller overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=CODE_AWARE_SEPARATORS,
    )
    chunks = splitter.split_documents(documents)

    # Tag each chunk with its index within the source file — useful when
    # displaying "source: app/main.py (chunk 3)" style citations.
    per_file_counter = {}
    for chunk in chunks:
        src = chunk.metadata.get("source", "unknown")
        per_file_counter[src] = per_file_counter.get(src, 0) + 1
        chunk.metadata["chunk_index"] = per_file_counter[src]

    return chunks
