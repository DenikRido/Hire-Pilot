import sqlite3
from contextlib import closing

from job_store import DB_PATH
from schemas import JobListing


def load_saved_jobs() -> list[JobListing]:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        rows = connection.execute("""
            SELECT payload
            FROM jobs
            ORDER BY source, source_job_id
        """)
        return [JobListing.model_validate_json(payload) for (payload,) in rows]


def build_job_text(job: JobListing) -> str:
    lines = [f"Title: {job.title}", f"Company: {job.company}"]

    if job.location:
        lines.append(f"Location: {job.location}")
    if job.required_skills:
        lines.append(f"Required skills: {', '.join(job.required_skills)}")
    if job.preferred_skills:
        lines.append(f"Preferred skills: {', '.join(job.preferred_skills)}")
    if job.qualifications:
        lines.append(f"Qualifications: {'; '.join(job.qualifications)}")
    if job.min_years_experience is not None:
        lines.append(f"Minimum experience: {job.min_years_experience:g} years")

    lines.append(f"Description: {job.description.strip()}")
    return "\n".join(lines)


if __name__ == "__main__":
    jobs = load_saved_jobs()
    print(f"Loaded {len(jobs)} saved jobs")

    for job in jobs:
        print()
        print(build_job_text(job))
