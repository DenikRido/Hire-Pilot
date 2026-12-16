from fastembed import TextEmbedding


from prepare_job_text import build_job_text, load_saved_jobs

model_name = "BAAI/bge-small-en-v1.5"

def main() -> None:
    jobs = load_saved_jobs()
    if not jobs:
        print("no saved job found")
        return

    text = [build_job_text(job) for job in jobs]

    model = TextEmbedding(model_name=model_name)

    vectors = model.embed(text)

    for job, vector in zip(jobs, vectors, strict=True):
        pass
    print(text)

if __name__ == "__main__":
    main()