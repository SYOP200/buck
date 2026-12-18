# <img src="assets/buck.png" alt="" width="48" align="absmiddle"> buck

**buck** is an experimental, local-first CLI/TUI dashboard for orchestrating AI model backends and an extensible ecosystem of plugins and tools called **antlers**.

> [Terms of Use](TERMS.md) · [Documentation](docs/) · [Getting Started](docs/getting-started.md) · [Architecture](docs/architecture.md) · [Capability Model](docs/capabilities.md)

## Status

This repository is an early foundation. The Python client, Go TUI/CLI, and Node.js, Go, and PHP backend adapters are usable building blocks, while higher-level orchestration, authentication, plugin discovery, and remote deployment hardening remain in progress.

## Repository layout

| Path | Purpose |
| --- | --- |
| [`python/buck/`](python/buck/) | pip-installable Python CLI and backend client |
| [`cli/go/`](cli/go/) | Go CLI and Bubble Tea terminal dashboard |
| [`backend/`](backend/) | Node.js, Go, and PHP backend adapters |
| [`antlers/`](antlers/) | plugins and tools |
| [`docs/`](docs/) | architecture and usage documentation |
| [`deploy/`](deploy/) | container/deployment examples |
| [`.github/`](.github/) | issue templates and automation |
| [`.vscode/`](.vscode/) | recommended editor configuration |

## Quick start

### Python

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ./python
buck-agent --help
```

### Go dashboard

```sh
cd cli/go
go run ./cmd/buck -tui
```

### Node.js backend

```sh
cd backend/js
npm install
MODEL_API_URL=http://localhost:11434/api/generate npm start
```

Check the service:

```sh
curl http://localhost:8080/health
```

## Antlers

**Antlers** is buck's ecosystem name for plugins and tools. Antlers are disabled or opt-in by default and should declare the permissions they require. Start with the [example plugin](antlers/plugins/example/) and [tool registry](antlers/tools/python/buck_antlers/).

## Safety

Shell, filesystem, network, web search, and antler capabilities are not unrestricted in the foundation. Use explicit allowlists and isolated environments. Review the [Terms of Use](TERMS.md) and [capability policy](docs/capabilities.md) before use.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). For security concerns, follow [SECURITY.md](SECURITY.md). Please keep changes focused and include validation evidence.
