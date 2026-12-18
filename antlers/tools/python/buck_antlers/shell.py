from __future__ import annotations

import shlex
import subprocess


def run_command(command: str, allowed_binaries: set[str], timeout: float = 10.0) -> str:
    """Run an allowlisted command; this tool should remain disabled unless explicitly opted in."""
    parts = shlex.split(command)
    if not parts:
        raise ValueError("Command cannot be empty")
    if parts[0] not in allowed_binaries:
        raise PermissionError(f"Binary is not allowlisted: {parts[0]}")
    result = subprocess.run(parts, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"Command exited {result.returncode}")
    return result.stdout

