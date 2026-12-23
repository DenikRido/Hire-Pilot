from collections import Counter

from company_sources import SOURCES
from fetch_lever_jobs import fetch_jobs
from job_store import save_jobs
from prepare_job_text import load_saved_jobs


def main() -> None:

    # Step 1: Fetch and validate jobs
    jobs = fetch_jobs()

    if not jobs:
        raise SystemExit("No valid jobs returned. Check the fetch report.")

    # Step 2: Check the expected number of jobs
    target = sum(source.max_jobs for source in SOURCES)

    if len(jobs) < target:
        print(
            f"Received {len(jobs)} of up to {target} jobs. "
            "Saving the valid ones."
        )

    # Step 3: Save jobs to SQLite
    total_rows = save_jobs(jobs)

    # Step 4: Read saved jobs from SQLite
    saved_jobs = load_saved_jobs()

    # Step 5: Create a lookup dictionary
    saved_by_key = {
        (job.source, job.source_job_id): job
        for job in saved_jobs
    }

    # Step 6: Verify every saved job
    for job in jobs:

        key = (job.source, job.source_job_id)

        if saved_by_key.get(key) != job:
            raise RuntimeError(f"Could not verify saved job: {key}")

    # Step 7: Display ingestion report
    print(f"\nJobs verified in this batch: {len(jobs)}")
    print(f"Total jobs in SQLite: {total_rows}")

    counts = Counter(job.company for job in saved_jobs)

    for company, count in counts.items():
        print(f"  {company}: {count}")

        # Step 8: Dataset diversity report

    unique_titles = {
        job.title.casefold()
        for job in saved_jobs
    }

    unique_locations = {
        job.location
        for job in saved_jobs
        if job.location
    }

    unique_companies = {
        job.company
        for job in saved_jobs
    }

    print("\n----- DATASET SUMMARY -----")

    print(f"Total jobs: {len(saved_jobs)}")
    print(f"Unique companies: {len(unique_companies)}")
    print(f"Unique job titles: {len(unique_titles)}")
    print(f"Unique locations: {len(unique_locations)}")


if __name__ == "__main__":
    main()