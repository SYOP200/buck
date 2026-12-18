import os

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="buck model gateway")
UPSTREAM_URL = os.getenv("BUCK_MODEL_API", "http://127.0.0.1:11434").rstrip("/")
PROVIDER = os.getenv("BUCK_MODEL_PROVIDER", "ollama").lower()
MODEL = os.getenv("BUCK_MODEL", "qwen")


@app.get("/health")
async def health():
    return {"ok": True, "provider": PROVIDER, "model": MODEL}


@app.get("/v1/models")
async def models():
    if PROVIDER == "ollama":
        url = f"{UPSTREAM_URL}/api/tags"
    else:
        url = f"{UPSTREAM_URL}/v1/models"
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(url)
    if response.is_error:
        raise HTTPException(response.status_code, "model provider unavailable")
    return JSONResponse(response.json())


@app.post("/v1/chat/completions")
async def chat(request: Request):
    payload = await request.json()
    model = payload.get("model") or MODEL
    messages = payload.get("messages", [])

    if PROVIDER == "ollama":
        upstream = f"{UPSTREAM_URL}/api/chat"
        body = {"model": model, "messages": messages, "stream": False}
    else:
        upstream = f"{UPSTREAM_URL}/v1/chat/completions"
        body = payload
        body["model"] = model

    async with httpx.AsyncClient(timeout=300) as client:
        response = await client.post(upstream, json=body)
    if response.is_error:
        raise HTTPException(response.status_code, "model request failed")
    data = response.json()
    if PROVIDER == "ollama":
        content = data.get("message", {}).get("content", "")
        return {
            "object": "chat.completion",
            "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
        }
    return JSONResponse(data)
