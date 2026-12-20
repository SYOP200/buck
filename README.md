<div align="center">
  <img src="assets/buck_banner.png" alt="buck">
</div>

# buck

buck is a local-first terminal dashboard for running AI model backends and organizing
plugins and tools (called antlers).

>[!WARNING]
> Buck is currently in development and is not verified or tested <br>
> Use at your own risk

- [Terms of Use](TERMS.md)
- [Documentation](https://github.com/SYOP200/buck/tree/docs/docs)
- [Getting started](https://github.com/SYOP200/buck/blob/docs/docs/getting-started.md)

## Install

Unix/macOS:

```sh
curl -fsSL https://buck.syop200.com/install.sh | sh
```

Windows:

```powershell
irm https://buck.syop200.com/install-windows.ps1 | iex
```

Installer scripts are also in [scripts/](scripts/). Installation asks for agreement to the
[Terms of Use](TERMS.md).

## Run

Start buck with:

```sh
bck
```

The first run opens the buck terminal dashboard. Type `/` to open the slash-command
menu, then continue typing to filter commands. Press Enter to run the selected command.
Use `/models`, `/download`, `/status`, `/health`, `/tools`, `/antlers`, `/update`, and
`/quit` to get started.

Useful commands:

```sh
bck --help
bck --update
bck health
bck chat "Hello"
bck ping example.com
```

Ping/recon features are limited to targets you own or have permission to test.

To remove buck:

```sh
sh scripts/uninstall.sh
```

On macOS/Linux, the installer can prepare the default local Qwen profile when Ollama
is installed. Optional profiles can be downloaded by setting `BUCK_OPTIONAL_MODELS`,
or from the TUI with `/download <model>`. buck does not claim to alter upstream model
policy; use only model artifacts and profiles you are authorized to obtain and run.

## From source

Python:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e ./python
bck
```

Go TUI:

```sh
cd cli/go
go run ./cmd/buck -tui
```

Model gateway:

```sh
cd backend/python
python -m pip install -r requirements.txt
uvicorn model_gateway:app --host 127.0.0.1 --port 8080
```

## Layout

- `python/buck`: Python package and `bck` entry point
- `cli/go`: Go CLI/TUI
- `backend`: backend adapters
- `antlers`: plugins and tools
- `scripts`: platform installers
- `examples`: small examples
- `deploy`: container/deployment files

## Development

```sh
make check
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports should follow [SECURITY.md](SECURITY.md).

