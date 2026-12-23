from contextlib import closing

from fastembed import TextEmbedding
from qdrant_client import QdrantClient

from embed_jobs import model_name
from index_jobs import COLLECTION, QDRANT_PATH


DEFAULT_THRESHOLD = 0.54


def search_jobs(query: str, limit: int = 3, threshold: float = DEFAULT_THRESHOLD):
    
    # Generate query embedding
    model = TextEmbedding(model_name=model_name)
    query_vector = next(model.query_embed(query))

    # Search Qdrant
    with closing(QdrantClient(path=str(QDRANT_PATH))) as client:
        results = client.query_points(
            collection_name=COLLECTION,
            query=query_vector.tolist(),
            using="dense",
            limit=limit,
            with_payload=True,
        )

    # Filter jobs based on similarity score
    filtered_jobs = []

    for result in results.points:
        if result.score >= threshold:
            filtered_jobs.append(result)

    return filtered_jobs


if __name__ == "__main__":

    query = input("Enter your job preference: ").strip()

    if not query:
        raise SystemExit("Please enter a job preference.")

    # Get custom threshold from user
    raw = input(f"Minimum similarity [{DEFAULT_THRESHOLD}]: ").strip()

    try:
        threshold = float(raw) if raw else DEFAULT_THRESHOLD
    except ValueError:
        raise SystemExit("Enter a number such as 0.54.")

    if not -1 <= threshold <= 1:
        raise SystemExit("Enter a cosine similarity between -1 and 1.")

    # Retrieve filtered jobs
    results = search_jobs(query, threshold=threshold)

    if not results:
        print("No jobs met your similarity threshold.")

    # Display results
    for rank, result in enumerate(results, start=1):
        job = result.payload

        print(f"\n{rank}. {job['title']} at {job['company']}")
        print(f"Location: {job.get('location') or 'Unspecified'}")
        print(f"Similarity score: {result.score:.4f}")
        print(f"Apply: {job['application_url']}")