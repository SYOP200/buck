def register(registry):
    def status():
        return {"ok": True, "antler": "status"}

    registry.register("status.summary", status)
