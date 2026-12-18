# Contributing

Please open an issue before large changes. Keep pull requests focused, include tests or validation commands, and do not commit credentials or private model endpoints.

## Local checks

```sh
python3 -m compileall -q python/buck antlers/tools/python/buck_antlers
(cd cli/go && go test ./...)
(cd backend/go && go test ./...)
node --check backend/js/server.js
git diff --check
```

The repository Makefile runs the Python, gateway, Go, Node.js, and installer syntax checks:

```sh
make check
```

## Pull requests

- Describe the problem and approach.
- Preserve opt-in boundaries for powerful capabilities.
- Update directly related documentation.
- Include platform/runtime notes for backend or TUI changes.

Documentation-only changes belong on the dedicated `docs` branch. Product and code changes belong on `main` or `develop`.

