from schemas import JobListing


def normalize_job(raw_job: dict) -> JobListing:
    return JobListing(
        source="mock_api",
        source_job_id=str(raw_job["id"]),
        title=raw_job["job_title"].strip(),
        company=raw_job["company_name"].strip(),
        description=raw_job["job_description"].strip(),
        application_url=raw_job["apply_url"],
        location=raw_job.get("job_location"),
        required_skills=raw_job.get("skills", []),
        min_years_experience=raw_job.get("experience"),
    )

if __name__ == "__main__":

    raw_job = {
        "id": 101,
        "job_title": "  AI Engineer  ",
        "company_name": "FutureTech",
        "job_description": "Develop AI applications using Python and RAG.",
        "apply_url": "https://example.com/jobs/101",
        "job_location": "Hyderabad",
        "skills": ["Python", "Machine Learning", "RAG"],
        "experience": 1
    }

    normalized_job = normalize_job(raw_job)

    print(normalized_job.model_dump_json(indent=2))