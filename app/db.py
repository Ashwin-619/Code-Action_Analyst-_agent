import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

load_dotenv()

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def _connect():
    url = os.getenv(
        "DATABASE_URL",
        "postgresql://analyst:analyst@localhost:5432/analyst_db",
    )
    return psycopg.connect(url)


def init_db() -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)


def insert_dataset(dataset_id, name, file_path, columns_json, row_count) -> None:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO datasets (id, name, file_path, columns_json, row_count)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (dataset_id, name, file_path, Jsonb(columns_json), row_count),
            )


def get_dataset(dataset_id) -> dict | None:
    with _connect() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM datasets WHERE id = %s", (dataset_id,))
            return cur.fetchone()


def insert_run(run_data: dict) -> None:
    with _connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO analysis_runs (
                    id, dataset_id, question, generated_code, raw_answer,
                    verified, verifier_errors, steps_taken, latency_ms, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    run_data["id"],
                    run_data["dataset_id"],
                    run_data["question"],
                    run_data.get("generated_code"),
                    Jsonb(run_data.get("raw_answer")),
                    run_data["verified"],
                    Jsonb(run_data.get("verifier_errors", [])),
                    run_data.get("steps_taken"),
                    run_data.get("latency_ms"),
                    run_data["status"],
                ),
            )


def get_run(run_id) -> dict | None:
    with _connect() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM analysis_runs WHERE id = %s", (run_id,))
            return cur.fetchone()
