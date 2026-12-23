from statistics import mean

from prepare_job_text import load_saved_jobs
from search_jobs import DEFAULT_THRESHOLD, search_jobs


K = 3
THRESHOLD = DEFAULT_THRESHOLD


# Evaluation queries and expected job titles
CASES = [
    (
        "I have experience managing calendars, booking travel and supporting executives.",
        {
            "Administrative Business Partner",
            "Administrative Business Partner - UK Government"
        },
    ),
    (
        "I want to build backend software and data connectors.",
        {
            "Backend Software Engineer - Data Connectors"
        },
    ),
    (
        "I want to build software for military and defense systems.",
        {
            "Backend Software Engineer - Defense"
        },
    ),
    (
        "I want to sell cloud software to medical device companies.",
        {
            "Account Partner - Commercial MedTech"
        },
    ),
]


# Query with no relevant jobs in our current database
NO_MATCH = "I am looking for a nursing job in a hospital."


def main():

    jobs = load_saved_jobs()

    precisions = []
    recalls = []
    reciprocal_ranks = []

    # Evaluate each query
    for query, titles in CASES:

        # Identify relevant jobs from SQLite
        relevant = {
            (job.source, job.source_job_id)
            for job in jobs
            if job.title in titles
        }

        if not relevant:
            raise ValueError(f"Check the labels for: {query}")

        # Retrieve jobs from Qdrant
        results = search_jobs(
            query,
            limit=K,
            threshold=THRESHOLD
        )

        hit_ranks = []

        print(f"\n{query}")

        # Check each retrieved job
        for rank, result in enumerate(results, start=1):

            job = result.payload

            key = (
                job["source"],
                job["source_job_id"]
            )

            hit = key in relevant

            if hit:
                hit_ranks.append(rank)

            label = "hit" if hit else "miss"

            print(
                f"{rank}. {label} | "
                f"{job['title']} | "
                f"{job.get('location')} | "
                f"{result.score:.4f}"
            )

        # Calculate evaluation metrics
        precision = len(hit_ranks) / K

        recall = len(hit_ranks) / len(relevant)

        rr = 1 / hit_ranks[0] if hit_ranks else 0.0

        # Store metrics
        precisions.append(precision)
        recalls.append(recall)
        reciprocal_ranks.append(rr)

        print(f"Precision: {precision:.3f}")
        print(f"Recall: {recall:.3f}")
        print(f"Reciprocal Rank: {rr:.3f}")

    # Calculate average metrics
    print("\n----- FINAL EVALUATION -----")

    print(f"Precision@{K}: {mean(precisions):.3f}")
    print(f"Recall@{K}: {mean(recalls):.3f}")
    print(f"MRR@{K}: {mean(reciprocal_ranks):.3f}")

    # Evaluate the irrelevant query separately
    results = search_jobs(
        NO_MATCH,
        limit=K,
        threshold=THRESHOLD
    )

    print(f"Nursing: {len(results)} jobs returned (expected 0)")


if __name__ == "__main__":
    main()