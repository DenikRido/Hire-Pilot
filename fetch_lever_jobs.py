import json
from urllib.request import urlopen
from bs4 import BeautifulSoup

from schemas import JobListing


BOARD_URL = "https://api.lever.co/v0/postings/palantir?mode=json&limit=3"

def build_lever_description(raw_job: dict) -> str:
    sections = [raw_job["descriptionPlain"].strip()]

    for section in raw_job.get("lists") or []:
        heading = (section.get("text") or "").strip()
        html = section.get("content") or ""
        soup = BeautifulSoup(html, "html.parser")
        body = soup.get_text(" ", strip=True)

        if body:
            sections.append(f"{heading}\n{body}" if heading else body)

    return "\n\n".join(section for section in sections if section)


def normalize_lever_job(raw_job: dict) -> JobListing:
    return JobListing(
        source="lever:palantir",
        source_job_id=raw_job["id"],
        title=raw_job["text"].strip(),
        company="Palantir",
        description=build_lever_description(raw_job),
        application_url=raw_job["applyUrl"],
        location=raw_job["categories"].get("location"),
    )


def fetch_jobs() -> list[JobListing]:
    with urlopen(BOARD_URL, timeout=20) as response:
        raw_jobs = json.load(response)
        print(raw_jobs)

    return [normalize_lever_job(raw_job) for raw_job in raw_jobs]


if __name__ == "__main__":
    jobs = fetch_jobs()