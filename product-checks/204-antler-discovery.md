# Antler Discovery check 204

## Scope

Verify the **antler discovery** path on a supported platform using an authorized local system.

## Steps

1. Record buck commit, OS, architecture, and runtime versions.
2. Start from a clean user configuration unless the scenario requires existing state.
3. Exercise antler discovery.
4. Record exit status, visible output, and unexpected side effects.
5. Restore temporary state.

## Pass criteria

- The operation is observable and deterministic.
- Failures include an actionable message.
- No secrets or private targets are written to the repository.
- Temporary processes and files are cleaned up.
