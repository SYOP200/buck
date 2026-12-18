<div align="center">

![buck logo](assets/buck_banner.png)

</div>

# buck

**buck** is an experimental, local-first CLI/TUI dashboard for orchestrating AI model backends and an extensible ecosystem of plugins and tools called **antlers**.

> [Terms of Use](TERMS.md) · [Documentation branch](https://github.com/SYOP200/buck/tree/docs/docs) · [Getting Started](https://github.com/SYOP200/buck/blob/docs/docs/getting-started.md) · [Architecture](https://github.com/SYOP200/buck/blob/docs/docs/architecture.md) · [Capability Model](https://github.com/SYOP200/buck/blob/docs/docs/capabilities.md)

## Status

This repository is an early foundation. The Python client, Go TUI/CLI, and Node.js, Go, and PHP backend adapters are usable building blocks, while higher-level orchestration, authentication, plugin discovery, and remote deployment hardening remain in progress.

## Repository layout

| Path | Purpose |
| --- | --- |
| [`python/buck/`](python/buck/) | pip-installable Python CLI and backend client |
| [`cli/go/`](cli/go/) | Go CLI and Bubble Tea terminal dashboard |
| [`backend/`](backend/) | Node.js, Go, and PHP backend adapters |
| [`antlers/`](antlers/) | plugins and tools |
| [`scripts/`](scripts/) | platform installers |
| [`examples/`](examples/) | small configuration and manifest examples |
| [`deploy/`](deploy/) | container/deployment examples |
| [`.github/`](.github/) | issue templates and automation |
| [`.vscode/`](.vscode/) | recommended editor configuration |

Documentation is maintained on the dedicated [`docs` branch](https://github.com/SYOP200/buck/tree/docs/docs), not in `main`.

## Quick start

### Python

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ./python
buck-tui --help
```

### `bck` dashboard

When installed by the installer or Python package:

```sh
bck
```

To run the Go source directly:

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

The foundation is not "unsafe by default." Shell, filesystem, network, and antler capabilities are disabled unless explicitly configured. Operators should run powerful tools in isolated containers or dedicated machines and only grant access the task requires.

Please use buck responsibly. Do not abuse access or target systems without authorization.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). For security concerns, follow [SECURITY.md](SECURITY.md). Please keep changes focused and include validation evidence.
