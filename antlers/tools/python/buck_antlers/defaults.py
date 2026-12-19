from .registry import ToolRegistry


def default_registry():
    registry = ToolRegistry()

    def current_status():
        return {"ok": True, "tools": ["ping", "recon"]}

    registry.register("buck.status", current_status)
    return registry
