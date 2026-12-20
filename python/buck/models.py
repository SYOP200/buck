from __future__ import annotations

MODEL_PROFILES = (
    {"id": "qwen3:8b", "name": "Qwen 3 8B", "default": True},
    {"id": "qwen2.5-coder:7b", "name": "Qwen Coder 2.5 7B", "default": False},
    {"id": "qwen2.5:7b", "name": "Qwen 2.5 7B", "default": False},
)


def available_models() -> list[dict[str, object]]:
    return [dict(profile) for profile in MODEL_PROFILES]


def default_model() -> str:
    return next(profile["id"] for profile in MODEL_PROFILES if profile["default"])
