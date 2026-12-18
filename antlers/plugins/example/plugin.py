def register(registry):
    def hello(name: str = "world") -> str:
        return f"hello {name}"

    registry.register("example.hello", hello)
