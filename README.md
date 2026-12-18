<div align=center>
  
![buck logo](assets/buck_banner.png)
</div>

Buck is an experimental CLI/TUI dashboard for orchestrating local or remote AI model backends.
It is designed to be packaged as Python distributions while keeping optional Go, Node.js, and PHP
deployment components.

Plugins and tools in buck are called **antlers**.

## Layout

- `python/buck/`: pip-installable Python package
- `cli/go/`: Go CLI/TUI
- `backend/js/`: Node.js API adapter
- `backend/go/`: Go API adapter
- `backend/php/`: small PHP health/info adapter
- `antlers/tools/python/`: example Python antler tool implementations
- `antlers/plugins/`: antler plugin manifests and examples
- `docs/`: architecture and usage documentation
- `deploy/`: container and deployment examples
- `TERMS.md`: required terms of use

## Quick start

Python package:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -e ./python
buck-agent --help
```

Node backend:

```sh
cd backend/js
npm install
npm start
```

Go TUI/CLI:

```sh
cd cli/go
go run ./cmd/buck
```

## Safety model

The foundation is not "unsafe by default." Shell, filesystem, network, and antler capabilities are
disabled unless explicitly configured. Operators should run powerful tools in isolated containers
or on dedicated machines and only grant access the task requires.

### Notes:
Please don't do anything stupid; I know how power-hungry some people are. If you abuse this, that will prevent people like us from producing it.
