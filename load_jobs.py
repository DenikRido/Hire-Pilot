from pathlib import Path

from pydantic import TypeAdapter

from schemas import JobListing


def load_jobs(path: Path) -> list[JobListing]:
    raw_json = path.read_text(encoding="utf-8")
    return TypeAdapter(list[JobListing]).validate_json(raw_json)


if __name__ == "__main__":
    sample_path = Path(__file__).resolve().parent / "data" / "sample_jobs.json"
    jobs = load_jobs(sample_path)

    print(f"Loaded {len(jobs)} jobs")
    for job in jobs:
        print(f"- {job.title} at {job.company}")