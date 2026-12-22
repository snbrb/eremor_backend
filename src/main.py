from fastapi import FastAPI

app = FastAPI(
    title="Eremor API",
    version="1.0.0"
)

@app.get("/api/v1/health")
def health():
    return {"status": "healthy"}