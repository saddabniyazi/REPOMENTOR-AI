"""
Safe ZIP extraction utilities.

Handles the "zip slip" vulnerability (malicious archive entries that use
`../` to escape the target directory) and normalizes GitHub-style archives
which usually wrap everything in a single top-level `<repo>-<branch>/` folder.
"""
import os
import zipfile
from pathlib import Path


class UnsafeZipError(Exception):
    """Raised when a ZIP archive contains a path-traversal entry."""


def _is_within_directory(directory: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def safe_extract_zip(zip_path: str, extract_to: str) -> str:
    """
    Extract a ZIP archive safely and return the root directory that should
    be treated as the "project root" for ingestion.

    If the archive contains a single top-level directory (common for
    `github.com/.../archive/refs/heads/main.zip` downloads), that directory
    is returned as the effective root so we don't end up with an extra
    nesting level in the displayed file paths.
    """
    extract_path = Path(extract_to)
    extract_path.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            member_path = extract_path / member
            if not _is_within_directory(extract_path, member_path):
                raise UnsafeZipError(f"Unsafe path detected in archive: {member}")
        zf.extractall(extract_path)

    # Detect single top-level folder wrapping the whole repo.
    entries = [e for e in extract_path.iterdir() if not e.name.startswith("__MACOSX")]
    if len(entries) == 1 and entries[0].is_dir():
        return str(entries[0])

    return str(extract_path)
