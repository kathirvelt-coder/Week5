
import os
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from celery.result import AsyncResult

from celery_app import celery_app
from tasks import ingest_document


app = FastAPI(
    title="Enterprise Document Ingestion API",
    description="Asynchronous document ingestion using FastAPI, Celery and Redis",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".html", ".htm"}


@app.get("/")
def home():
    return {
        "message": "Enterprise Document Ingestion API is running"
    }


@app.post("/ingest", status_code=202)
async def upload_document(file: UploadFile = File(...)):

    original_filename = Path(file.filename or "").name
    extension = Path(original_filename).suffix.lower()

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    saved_filename = f"{uuid4().hex}_{original_filename}"
    file_path = UPLOAD_DIR / saved_filename

    try:
        with open(file_path, "wb") as destination:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                destination.write(chunk)

        await file.close()

        # Queue the background task
        task = ingest_document.delay(str(file_path))

        return {
            "task_id": task.id,
            "message": "Document uploaded. Ingestion queued."
        }

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/ingest/{task_id}")
def get_ingestion_status(task_id: str):

    task_result = AsyncResult(
        task_id,
        app=celery_app
    )

    return {
        "task_id": task_id,
        "status": task_result.state
    }
