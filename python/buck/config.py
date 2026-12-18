from __future__ import annotations

from dataclasses import dataclass, field
import os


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

    @classmethod
    def from_env(cls) -> "AgentConfig":
        def enabled(name: str) -> bool:
            return os.getenv(name, "").lower() in {"1", "true", "yes", "on"}

        return cls(
            backend_url=os.getenv("BUCK_BACKEND_URL", cls.backend_url),
            model=os.getenv("BUCK_MODEL", cls.model),
            capabilities=Capabilities(
                shell=enabled("BUCK_CAP_SHELL"),
                filesystem=enabled("BUCK_CAP_FILESYSTEM"),
                network=enabled("BUCK_CAP_NETWORK"),
                web_search=enabled("BUCK_CAP_WEB_SEARCH"),
                plugins=enabled("BUCK_CAP_ANTLER_PLUGINS"),
            ),
        )

