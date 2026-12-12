import sqlite3
from contextlib import closing
from pathlib import Path

from fetch_lever_jobs import fetch_jobs
from schemas import JobListing


DB_PATH = Path(__file__).resolve().parent / "data" / "jobs.sqlite3"


def save_jobs(jobs: list[JobListing]) -> int:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    source TEXT NOT NULL,
                    source_job_id TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    PRIMARY KEY (source, source_job_id)
                )
            """)

            connection.executemany(
                """
                INSERT INTO jobs (source, source_job_id, payload)
                VALUES (?, ?, ?)
                ON CONFLICT (source, source_job_id)
                DO UPDATE SET payload = excluded.payload
                """,
                [
                    (job.source, job.source_job_id, job.model_dump_json())
                    for job in jobs
                ],
            )

            return connection.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]


if __name__ == "__main__":
    jobs = fetch_jobs()
    if not jobs:
        raise SystemExit("The board returned no jobs. Try again with an active board.")

    first_total = save_jobs(jobs)
    second_total = save_jobs(jobs)

    print(f"Fetched: {len(jobs)}")
    print(f"Rows after first save:  {first_total}")
    print(f"Rows after second save: {second_total}")