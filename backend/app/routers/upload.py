"""Endpoints for uploading a repository ZIP and kicking off ingestion."""
import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.database import get_db
from app.schemas.repo import RepositoryOut
from app.services.ingestion_service import IngestionError, ingest_repository_zip

router = APIRouter(prefix="/api/upload", tags=["upload"])
settings = get_settings()


@router.post("", response_model=RepositoryOut)
async def upload_repository(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Accepts a `.zip` file, runs the full ingestion pipeline
    (extract -> load -> chunk -> embed -> store in ChromaDB), and returns
    the resulting Repository record.

    NOTE: this endpoint runs ingestion synchronously for simplicity, which
    is appropriate for the small/medium repos this project targets. For
    very large monorepos, swap this for a background task/queue (see
    README "Future Improvements").
    """
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are supported.")

    os.makedirs(settings.upload_dir, exist_ok=True)
    temp_path = os.path.join(settings.upload_dir, f"{uuid.uuid4()}.zip")

    size_limit_bytes = settings.max_upload_mb * 1024 * 1024
    total_bytes = 0

    with open(temp_path, "wb") as out_file:
        while chunk := await file.read(1024 * 1024):
            total_bytes += len(chunk)
            if total_bytes > size_limit_bytes:
                out_file.close()
                os.remove(temp_path)
                raise HTTPException(
                    status_code=413,
                    detail=f"File exceeds the {settings.max_upload_mb}MB upload limit.",
                )
            out_file.write(chunk)

    try:
        repository = ingest_repository_zip(db, temp_path, file.filename)
    except IngestionError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return repository
