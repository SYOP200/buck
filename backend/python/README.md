# buck model gateway

The Python gateway exposes an OpenAI-compatible `/v1/chat/completions` surface and forwards to:

- Ollama (`BUCK_MODEL_PROVIDER=ollama`, default `http://127.0.0.1:11434`)
- an OpenAI-compatible server (`BUCK_MODEL_PROVIDER=openai-compatible`)

```sh
python -m pip install -r requirements.txt
BUCK_MODEL_PROVIDER=ollama BUCK_MODEL=qwen3:8b uvicorn model_gateway:app --host 127.0.0.1 --port 8080
```

Set `BUCK_MODEL_API` to the provider base URL and `BUCK_MODEL` to the installed model identifier. The gateway does not download, alter, or remove safety behavior from models. Qwen identifiers should match the model already installed or served by the upstream provider.
