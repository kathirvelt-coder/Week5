
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import FastAPI, BackgroundTasks, HTTPException

from app.ingestion.pipeline import run_ingestion


app = FastAPI(
    title="Enterprise HR Assistant",
    description="Enterprise document ingestion and HR assistant API",
    version="1.0.0"
)

# In-memory task status storage
ingestion_tasks = {}


def execute_ingestion(task_id: str):
    """Execute the existing ingestion pipeline in the background."""

    ingestion_tasks[task_id]["status"] = "running"
    ingestion_tasks[task_id]["started_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    try:
        summary = run_ingestion()

        failed_files = sum(
            item.get("status") == "failed"
            for item in summary
        )

        ingestion_tasks[task_id]["status"] = (
            "completed_with_errors" if failed_files else "completed"
        )

        ingestion_tasks[task_id]["result"] = summary

    except Exception as error:
        ingestion_tasks[task_id]["status"] = "failed"
        ingestion_tasks[task_id]["error"] = str(error)

    finally:
        ingestion_tasks[task_id]["completed_at"] = (
            datetime.now(timezone.utc).isoformat()
        )


@app.get("/")
def home():
    return {
        "message": "Enterprise HR Assistant API is running",
        "docs": "/docs"
    }


@app.post("/ingest", status_code=202)
def start_ingestion(background_tasks: BackgroundTasks):
    """Start ingestion and return a task ID immediately."""

    task_id = str(uuid4())

    ingestion_tasks[task_id] = {
        "task_id": task_id,
        "status": "queued",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    background_tasks.add_task(execute_ingestion, task_id)

    return {
        "message": "Ingestion task accepted",
        "task_id": task_id,
        "status": "queued",
        "status_url": f"/ingest/status/{task_id}"
    }


@app.get("/ingest/status/{task_id}")
def get_ingestion_status(task_id: str):
    """Get the current status of an ingestion task."""

    task = ingestion_tasks.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Ingestion task not found"
        )

    return task
