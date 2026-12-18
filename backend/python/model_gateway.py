from __future__ import annotations

import os
import secrets
from typing import Optional

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="buck model gateway")
UPSTREAM_URL = os.getenv("BUCK_MODEL_API", "http://127.0.0.1:11434").rstrip("/")
PROVIDER = os.getenv("BUCK_MODEL_PROVIDER", "ollama").lower()
if PROVIDER not in {"ollama", "openai-compatible"}:
    raise RuntimeError("BUCK_MODEL_PROVIDER must be ollama or openai-compatible")
MODEL = os.getenv("BUCK_MODEL", "qwen")
GATEWAY_TOKEN = os.getenv("BUCK_GATEWAY_TOKEN")
ALLOWED_MODELS = {
    item.strip()
    for item in os.getenv("BUCK_ALLOWED_MODELS", MODEL).split(",")
    if item.strip()
}


def authorize(authorization: Optional[str]) -> None:
    if not GATEWAY_TOKEN:
        return
    expected = f"Bearer {GATEWAY_TOKEN}"
    if not authorization or not secrets.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/health")
async def health():
    return {"ok": True, "provider": PROVIDER, "model": MODEL}


@app.get("/v1/models")
async def models(authorization: Optional[str] = Header(default=None)):
    authorize(authorization)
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
async def chat(request: Request, authorization: Optional[str] = Header(default=None)):
    authorize(authorization)
    if request.headers.get("content-length"):
        try:
            if int(request.headers["content-length"]) > 1_000_000:
                raise HTTPException(status_code=413, detail="Request too large")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid content-length")
    payload = await request.json()
    model = payload.get("model") or MODEL
    if model not in ALLOWED_MODELS:
        raise HTTPException(status_code=400, detail="Model is not allowed")
    messages = payload.get("messages", [])
    if not isinstance(messages, list) or not messages:
        raise HTTPException(status_code=400, detail="messages must be a non-empty list")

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
