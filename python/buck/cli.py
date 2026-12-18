from __future__ import annotations

import typer
from rich.console import Console

from buck.client import AgentClient

app = typer.Typer(help="buck agent CLI")
console = Console()


@app.command()
def health(url: str = "http://localhost:8080") -> None:
    """Check backend health."""
    try:
        console.print_json(data=AgentClient(url).health())
    except Exception as exc:
        console.print(f"[red]Backend unavailable:[/red] {exc}")
        raise typer.Exit(1)


@app.command()
def chat(message: str, url: str = "http://localhost:8080", model: str = "local-default") -> None:
    """Send one message to the configured backend."""
    try:
        result = AgentClient(url).chat(message, model)
        console.print(result.get("response", result))
    except Exception as exc:
        console.print(f"[red]Request failed:[/red] {exc}")
        raise typer.Exit(1)


def main() -> None:
    app()

