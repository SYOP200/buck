from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Capabilities:
    shell: bool = False
    filesystem: bool = False
    network: bool = False
    web_search: bool = False
    plugins: bool = False


@dataclass
class AgentConfig:
    backend_url: str = "http://localhost:8080"
    model: str = "local-default"
    capabilities: Capabilities = field(default_factory=Capabilities)

