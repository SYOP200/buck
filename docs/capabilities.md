# Capability policy

Every powerful capability is disabled by default:

- **shell:** allowlist binaries and arguments; prefer containers.
- **filesystem:** grant an explicit root and read/write scope.
- **network:** allow explicit hosts and protocols.
- **web search:** require an authorized provider and disclose retention.
- **antlers:** load plugins and tools only from signed/trusted manifests or reviewed local code.

The Python `Capabilities` data class and tool shell allowlist demonstrate policy boundaries, not
a complete security system. Local or remote model endpoints can have their own safety, legal, and
usage constraints; "abliterated" or other modified models do not remove operator responsibility.

