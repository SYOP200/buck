# buck documentation

Start with [Getting started](getting-started.md). Other notes cover the [architecture](architecture.md), [capability model](capabilities.md), and [repository branches](BRANCHES.md).

## Working with source

- Run `make check` from `main` for the available test and syntax checks.
- Read the platform installer scripts in `scripts/` before running them.
- Antlers are opt-in. Keep permissions narrow and review third-party code.
- The model gateway should be bound to loopback unless it is placed behind an authenticated proxy.

## Reporting problems

Include the buck commit or version, operating system, runtime versions, the command used, and sanitized logs. Don't include secrets or private targets.
