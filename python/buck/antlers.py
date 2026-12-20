from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator


def discover_antlers(root: Path) -> Iterator[dict[str, object]]:
    for manifest in sorted(root.rglob("plugin.json")):
        try:
            data = json.loads(manifest.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict) or not data.get("name"):
            continue
        data["_manifest"] = str(manifest)
        yield data
