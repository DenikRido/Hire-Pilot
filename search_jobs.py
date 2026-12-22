from contextlib import closing

from fastembed import TextEmbedding
from qdrant_client import QdrantClient

from embed_jobs import model_name
from index_jobs import COLLECTION, QDRANT_PATH


def search_jobs(query: str, limit: int = 3):
    model = TextEmbedding(model_name=model_name)

    query_vector = next(model.query_embed(query))

    with closing(QdrantClient(path=str(QDRANT_PATH))) as client:
        results = client.query_points(
            collection_name=COLLECTION,
            query=query_vector.tolist(),
            using="dense",
            limit=limit,
            with_payload=True,
        )

    return results.points


if __name__ == "__main__":
    query = input("Enter your job preference: ").strip()

    if not query:
        raise SystemExit("Please enter a job preference.")

    results = search_jobs(query)

    for rank, result in enumerate(results, start=1):
        job = result.payload

        print(f"\nRank: {rank}")
        print(f"Job Title: {job['title']}")
        print(f"Company: {job['company']}")
        print(f"Location: {job['location']}")
        print(f"Similarity Score: {result.score:.4f}")
        print(f"Apply Link: {job['application_url']}")
        print("-" * 60)