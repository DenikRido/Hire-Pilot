import json
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen

from bs4 import BeautifulSoup

from company_sources import SOURCES, LeverSource
from schemas import JobListing


PAGE_SIZE = 5


# Step 1: Clean the job description
def build_lever_description(raw_job: dict) -> str:

    # Prefer the role-specific description
    body_text = (raw_job.get("descriptionBodyPlain") or "").strip()

    # Fall back to the full description
    if not body_text:
        body_text = (raw_job.get("descriptionPlain") or "").strip()

    # Remove unnecessary whitespace
    lines = [
        " ".join(line.split())
        for line in body_text.splitlines()
        if line.strip()
    ]

    sections = ["\n".join(lines)]

    # Extract requirements and other sections
    for section in raw_job.get("lists") or []:

        heading = (section.get("text") or "").strip()
        html = section.get("content") or ""

        soup = BeautifulSoup(html, "html.parser")
        body = soup.get_text(" ", strip=True)

        if body:
            sections.append(
                f"{heading}\n{body}" if heading else body
            )

    return "\n\n".join(
        section for section in sections if section
    )


# Step 2: Normalize each job dynamically
def normalize_lever_job(raw_job: dict, source: LeverSource) -> JobListing:

    return JobListing(
        source=source.source_id,
        source_job_id=raw_job["id"],
        title=raw_job["text"].strip(),
        company=source.company,
        description=build_lever_description(raw_job),
        application_url=raw_job["applyUrl"],
        location=(raw_job.get("categories") or {}).get("location"),
    )


# Step 3: Fetch jobs from one company
def fetch_company_jobs(source: LeverSource) -> list[JobListing]:

    jobs_by_id = {}

    invalid = 0
    duplicates = 0

    for skip in range(0, source.max_jobs, PAGE_SIZE):

        limit = min(PAGE_SIZE, source.max_jobs - skip)

        params = urlencode({
            "mode": "json",
            "skip": skip,
            "limit": limit
        })

        try:
            with urlopen(f"{source.url}?{params}", timeout=20) as response:
                page = json.load(response)

        except (OSError, HTTPException, ValueError) as error:
            print(f"{source.company}: failed at skip={skip} - {error}")
            break

        if not isinstance(page, list):
            print(f"{source.company}: unexpected response at skip={skip}")
            break

        print(f"{source.company}: skip={skip}, received={len(page)}")

        for raw_job in page[:limit]:

            try:
                job = normalize_lever_job(raw_job, source)

            except (KeyError, TypeError, AttributeError, ValueError) as error:
                invalid += 1
                print(f"Skipping invalid {source.company} job: {error}")
                continue

            # Check for duplicate jobs
            if job.source_job_id in jobs_by_id:
                duplicates += 1

            jobs_by_id[job.source_job_id] = job

        if len(page) < limit:
            break

    jobs = list(jobs_by_id.values())

    # Count missing locations
    missing_locations = sum(
        job.location is None for job in jobs
    )

    # Display quality report
    print(
        f"{source.company}: kept={len(jobs)}, invalid={invalid}, "
        f"duplicates={duplicates}, missing_location={missing_locations}"
    )

    return jobs


# Step 4: Fetch jobs from all configured companies
def fetch_jobs() -> list[JobListing]:

    jobs = []

    for source in SOURCES:
        jobs.extend(fetch_company_jobs(source))

    return jobs


# Step 5: Display the collected jobs
if __name__ == "__main__":

    jobs = fetch_jobs()

    print(f"\nTotal jobs: {len(jobs)}")

    for job in jobs:
        print(f"{job.company} | {job.title} | {job.location or 'Unspecified'}")