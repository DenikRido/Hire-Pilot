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


def main() -> None:
    jobs = load_saved_jobs()
    if not jobs:
        print("No saved jobs found. Run job_store.py first.")
        return

    model = TextEmbedding(model_name=model_name)
    texts = [build_job_text(job) for job in jobs]
    vectors = model.embed(texts)

    points = []
    for job, vector in zip(jobs, vectors, strict=True):
        job_key = json.dumps([job.source, job.source_job_id])
        point_id = str(uuid5(NAMESPACE_URL, job_key))

        points.append(
            models.PointStruct(
                id=point_id,
                vector={"dense": vector.tolist()},
                payload=job.model_dump(mode="json"),
            )
        )

    with closing(QdrantClient(path=str(QDRANT_PATH))) as client:
        if not client.collection_exists(COLLECTION):
            client.create_collection(
                collection_name=COLLECTION,
                vectors_config={
                    "dense": models.VectorParams(
                        size=384,
                        distance=models.Distance.COSINE,
                    )
                },
            )

        before = client.count(COLLECTION, exact=True).count
        client.upsert(collection_name=COLLECTION, points=points, wait=True)
        after = client.count(COLLECTION, exact=True).count

    print(f"Jobs read from SQLite: {len(jobs)}")
    print(f"Qdrant points before indexing: {before}")
    print(f"Qdrant points after indexing:  {after}")


if __name__ == "__main__":
    main()