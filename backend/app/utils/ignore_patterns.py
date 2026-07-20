"""
File / directory filtering rules used during repository ingestion.

Keeping this in its own module makes it trivial to extend the ignore list
or the supported-extension list without touching the ingestion pipeline
itself (Single Responsibility Principle).
"""

# Directories that are never useful for code understanding and would only
# bloat the vector store with dependency/build artifacts.
IGNORED_DIR_NAMES = {
    "node_modules",
    "dist",
    "build",
    ".git",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    ".next",
    ".turbo",
    "coverage",
    ".pytest_cache",
    ".mypy_cache",
    "target",  # Rust/Java build output
    ".idea",
    ".vscode",
    "egg-info",
}

# Only these extensions are parsed & embedded. Anything else (images,
# binaries, lockfiles, etc.) is skipped during ingestion.
SUPPORTED_EXTENSIONS = {
    ".py",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
    ".java",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
}

# Hard cap per file to avoid one giant generated file (e.g. a lockfile that
# slipped through) blowing up embedding cost/time.
MAX_FILE_SIZE_BYTES = 512_000  # 500 KB


def is_ignored_dir(dir_name: str) -> bool:
    """Return True if a directory (by name) should be skipped entirely."""
    lowered = dir_name.lower()
    return any(lowered == ignored or lowered.endswith(ignored) for ignored in IGNORED_DIR_NAMES)


def is_supported_file(file_name: str) -> bool:
    """Return True if the file extension is one we parse & embed."""
    for ext in SUPPORTED_EXTENSIONS:
        if file_name.lower().endswith(ext):
            return True
    return False
