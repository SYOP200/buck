from __future__ import annotations

import typer
from rich.console import Console
from rich.panel import Panel

from buck.client import AgentClient

app = typer.Typer(help="buck TUI and CLI", no_args_is_help=False)
console = Console()


@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    """Run the buck terminal dashboard when no subcommand is supplied."""
    if ctx.invoked_subcommand is None:
        tui()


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


@app.command()
def tui() -> None:
    """Launch the interactive buck dashboard."""
    console.print(Panel.fit("buck", style="bold white"))
    console.print("[white]Models[/white]  [dim]configure BUCK_MODEL_API[/dim]")
    console.print("[white]Antlers[/white] [dim]opt-in[/dim]")
    console.print("[white]Type 'quit' to exit[/white]")
    while True:
        try:
            prompt = console.input("[bold white]buck›[/bold white] ")
        except (EOFError, KeyboardInterrupt):
            console.print()
            return
        if prompt.strip().lower() in {"quit", "exit"}:
            return
        if prompt.strip():
            console.print("[dim]Use 'buck chat MESSAGE' for one-shot requests.[/dim]")


def main() -> None:
    app()
