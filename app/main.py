from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agent import run_analysis
from app.db import get_dataset, get_run, init_db, insert_dataset, insert_run

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Code-Writing Data Analyst Agent", lifespan=lifespan)


class DatasetCreate(BaseModel):
    name: str
    file_path: str


class AnalyzeRequest(BaseModel):
    dataset_id: str
    question: str


@app.post("/datasets")
def create_dataset(payload: DatasetCreate):
    path = Path(payload.file_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="CSV file not found")

    df = pd.read_csv(path)
    dataset_id = str(uuid4())
    columns_json = {col: str(dtype) for col, dtype in df.dtypes.items()}
    row_count = len(df)
    insert_dataset(dataset_id, payload.name, str(path), columns_json, row_count)
    return {
        "id": dataset_id,
        "name": payload.name,
        "file_path": str(path),
        "columns_json": columns_json,
        "row_count": row_count,
    }


@app.post("/analyze")
def analyze(payload: AnalyzeRequest):
    dataset = get_dataset(payload.dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")

    result = run_analysis(payload.question, dataset["file_path"])
    run_id = str(uuid4())
    insert_run(
        {
            "id": run_id,
            "dataset_id": payload.dataset_id,
            "question": payload.question,
            "generated_code": result["generated_code"],
            "raw_answer": result["answer"],
            "verified": result["verified"],
            "verifier_errors": result["verifier_errors"],
            "steps_taken": result["steps_taken"],
            "latency_ms": result["latency_ms"],
            "status": result["status"],
        }
    )
    return {**result, "run_id": run_id}


@app.get("/runs/{run_id}")
def read_run(run_id: str):
    run = get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
