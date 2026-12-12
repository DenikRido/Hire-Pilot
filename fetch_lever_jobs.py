import json
from urllib.request import urlopen
from bs4 import BeautifulSoup

from schemas import JobListing


BOARD_URL = "https://api.lever.co/v0/postings/palantir?mode=json&limit=3"


def normalize_lever_job(raw_job: dict) -> JobListing:
    return JobListing(
        source="lever:palantir",
        source_job_id=raw_job["id"],
        title=raw_job["text"].strip(),
        company="Palantir",
        description=raw_job["descriptionPlain"].strip(),
        application_url=raw_job["applyUrl"],
        location=raw_job["categories"].get("location"),
    )


def fetch_jobs() -> list[JobListing]:
    with urlopen(BOARD_URL, timeout=20) as response:
        raw_jobs = json.load(response)

    return [normalize_lever_job(raw_job) for raw_job in raw_jobs]