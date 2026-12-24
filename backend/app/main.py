
from fastapi import FastAPI

app = FastAPI(
    title="TestSense AI",
    description="Multimodal RAG-Based Intelligent Test Failure Analysis Platform",
    version="0.1.0"
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to TestSense AI",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "TestSense AI"
    }
