import os

os.environ["BUCK_GATEWAY_TOKEN"] = "test-token"
os.environ["BUCK_MODEL"] = "qwen-test"
os.environ["BUCK_ALLOWED_MODELS"] = "qwen-test"

from fastapi.testclient import TestClient

import model_gateway


client = TestClient(model_gateway.app)


def test_chat_requires_token():
    response = client.post("/v1/chat/completions", json={"model": "qwen-test", "messages": [{"role": "user", "content": "hi"}]})
    assert response.status_code == 401


def test_chat_rejects_empty_messages():
    response = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-token"},
        json={"model": "qwen-test", "messages": []},
    )
    assert response.status_code == 400


def test_chat_rejects_unlisted_model():
    response = client.post(
        "/v1/chat/completions",
        headers={"Authorization": "Bearer test-token"},
        json={"model": "other", "messages": [{"role": "user", "content": "hi"}]},
    )
    assert response.status_code == 400
