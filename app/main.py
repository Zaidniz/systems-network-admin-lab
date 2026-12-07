import os
import time
import logging
import requests
from fastapi import FastAPI, Request
from pydantic import BaseModel

app = FastAPI(title="University AI Assistant")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("MODEL_NAME", "qwen2.5:0.5b")
SYSTEM = ("You are a helpful assistant for a university. Answer briefly "
          "(maximum 3 sentences) about courses, facilities and academic services.")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("assistant")
stats = {"requests": 0, "failed": 0, "total_ms": 0.0}


@app.middleware("http")
async def track(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    ms = (time.time() - start) * 1000
    stats["requests"] += 1
    stats["total_ms"] += ms
    if response.status_code >= 400:
        stats["failed"] += 1
    log.info("%s %s %s %.0fms", request.method, request.url.path, response.status_code, ms)
    return response


class Query(BaseModel):
    question: str


def ask_model(question: str) -> str:
    r = requests.post(
        OLLAMA_URL + "/api/generate",
        json={"model": MODEL, "prompt": SYSTEM + "\nQuestion: " + question + "\nAnswer:",
              "stream": False, "options": {"num_predict": 120}},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["response"].strip()


@app.get("/")
def home():
    return {"message": "University AI Assistant"}


@app.get("/health")
def health():
    try:
        requests.get(OLLAMA_URL + "/api/tags", timeout=3).raise_for_status()
        return {"status": "ok", "model_backend": "ollama", "model": MODEL}
    except Exception:
        return {"status": "ok", "model_backend": "unavailable", "model": MODEL}


@app.post("/ask")
def ask(query: Query):
    try:
        answer = ask_model(query.question)
        backend = "ollama"
    except Exception as e:
        log.warning("model error: %s", e)
        answer = "The AI model is not available right now. Please contact the help desk."
        backend = "fallback"
    return {"question": query.question, "answer": answer, "backend": backend}


@app.get("/metrics")
def metrics():
    n = stats["requests"]
    return {"requests": n, "failed": stats["failed"],
            "avg_response_ms": round(stats["total_ms"] / n, 1) if n else 0}
