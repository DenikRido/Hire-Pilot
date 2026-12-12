from fastapi import FastAPI

app = FastAPI(title = "HirePilot")

@app.get("/health")
def health() -> dict[str,str]:
    return {"status": "ok"}