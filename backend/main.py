
from fastapi import FastAPI

app = FastAPI(
    title="Chaos Kitchen API",
    description="Backend API for Chaos Kitchen",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Chaos Kitchen!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
