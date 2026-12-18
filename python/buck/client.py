from __future__ import annotations

from typing import Any

import httpx


class AgentClient:
    def __init__(self, base_url: str, timeout: float = 30.0) -> None:
        if not base_url or "://" not in base_url:
            raise ValueError("base_url must include an http or https scheme")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def health(self) -> dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()

    def chat(self, message: str, model: str = "local-default") -> dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/chat",
                json={"message": message, "model": model},
            )
            response.raise_for_status()
            return response.json()

