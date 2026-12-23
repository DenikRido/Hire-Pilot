import json
from contextlib import closing
from uuid import NAMESPACE_URL, uuid5

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

from embed_jobs import model_name
from job_store import DB_PATH
from prepare_job_text import build_job_text, load_saved_jobs


COLLECTION = "hirepilot_jobs"
QDRANT_PATH = DB_PATH.parent / "qdrant"
BATCH_SIZE = 8


# Step 1: Generate embeddings and create Qdrant points
def build_points(batch, model):

    texts = [build_job_text(job) for job in batch]

    vectors = model.embed(texts, batch_size=BATCH_SIZE)

    points = []

    for job, vector in zip(batch, vectors, strict=True):

        # Generate a unique and consistent ID
        job_key = json.dumps([job.source, job.source_job_id])
        point_id = str(uuid5(NAMESPACE_URL, job_key))

        # Create a Qdrant point
        points.append(
            models.PointStruct(
                id=point_id,
                vector={"dense": vector.tolist()},
                payload=job.model_dump(mode="json"),
            )
        )

    return points


# Step 2: Main indexing pipeline
def main() -> None:

    jobs = load_saved_jobs()

    if not jobs:
        print("No saved jobs found. Run ingest_jobs.py first.")
        return

    # Load embedding model once
    model = TextEmbedding(model_name=model_name)

    with closing(QdrantClient(path=str(QDRANT_PATH))) as client:

        # Create collection if needed
        if not client.collection_exists(COLLECTION):

            client.create_collection(
                collection_name=COLLECTION,
                vectors_config={
                    "dense": models.VectorParams(
                        size=384,
                        distance=models.Distance.COSINE
                    )
                },
            )

        # Count existing points
        before = client.count(COLLECTION, exact=True).count

        print(f"SQLite jobs: {len(jobs)}")
        print(f"Qdrant points before: {before}")

        # Process jobs in batches
        for start in range(0, len(jobs), BATCH_SIZE):

            batch = jobs[start:start + BATCH_SIZE]

            points = build_points(batch, model)

            # Insert or update points
            client.upsert(
                collection_name=COLLECTION,
                points=points,
                wait=True
            )

            # Verify saved IDs and payloads
            expected = {
                point.id: point.payload
                for point in points
            }

            saved = client.retrieve(
                collection_name=COLLECTION,
                ids=list(expected),
                with_payload=True,
                with_vectors=False,
            )

            if {point.id: point.payload for point in saved} != expected:
                raise RuntimeError(
                    f"Verification failed at job {start + 1}"
                )

            print(f"Verified {start + len(batch)}/{len(jobs)} jobs")

        # Final database count
        after = client.count(COLLECTION, exact=True).count

        print(f"Qdrant points after: {after}")


if __name__ == "__main__":
    main()