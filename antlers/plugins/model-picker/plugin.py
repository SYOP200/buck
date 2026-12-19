import os


def register(registry):
    def models():
        return [os.getenv("BUCK_MODEL", "local-default")]

    registry.register("models.active", models)
