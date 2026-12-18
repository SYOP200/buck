from __future__ import annotations

import ipaddress
import os
import socket
import subprocess
import json
from datetime import datetime, timezone
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel

from buck.client import AgentClient

app = typer.Typer(help="buck TUI and CLI", no_args_is_help=False)
console = Console()


def append_session(role: str, content: str) -> None:
    root = Path(os.getenv("BUCK_SESSION_DIR", str(Path.home() / ".buck" / "sessions")))
    root.mkdir(parents=True, exist_ok=True)
    session = root / "default.jsonl"
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), "role": role, "content": content}
    with session.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


@app.callback(invoke_without_command=True)
def default(
    ctx: typer.Context,
    ping_host: str = typer.Option(None, "--ping", help="Ping an authorized target"),
    recon_host: str = typer.Option(None, "--recon", help="Passively recon an authorized target"),
    health_url: str = typer.Option(None, "--health", help="Check a buck backend"),
    chat_message: str = typer.Option(None, "--chat", help="Send a model chat message"),
) -> None:
    """Run the buck terminal dashboard when no subcommand is supplied."""
    selected = sum(value is not None for value in (ping_host, recon_host, health_url, chat_message))
    if selected > 1:
        raise typer.BadParameter("Choose one convenience option")
    if ping_host:
        ping(ping_host, 1, 5)
        return
    if recon_host:
        recon(recon_host, True)
        return
    if health_url:
        health(health_url)
        return
    if chat_message:
        chat(chat_message)
        return
    if ctx.invoked_subcommand is None:
        tui()


def _host(value: str) -> str:
    value = value.strip()
    if not value or any(char.isspace() for char in value):
        raise typer.BadParameter("Host cannot be empty or contain whitespace")
    try:
        ipaddress.ip_address(value)
        return value
    except ValueError:
        if len(value) > 253 or ".." in value:
            raise typer.BadParameter("Invalid host")
        allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")
        if any(char not in allowed for char in value):
            raise typer.BadParameter("Invalid host")
        return value


@app.command()
def ping(host: str, count: int = typer.Option(1, min=1, max=4), timeout: int = typer.Option(5, min=1, max=30)) -> None:
    """Run a bounded ICMP ping for an authorized target."""
    host = _host(host)
    subprocess.run(["ping", "-c", str(count), "-W", str(timeout), host], check=False)


@app.command()
def recon(host: str, authorized: bool = typer.Option(False, "--authorized", help="Confirm authorization for this target")) -> None:
    """Perform passive DNS and bounded TCP reachability recon."""
    if not authorized:
        raise typer.BadParameter("Pass --authorized only for targets you own or are permitted to test")
    host = _host(host)
    try:
        addresses = sorted({item[4][0] for item in socket.getaddrinfo(host, None)})
        console.print("[white]addresses[/white]", ", ".join(addresses))
    except socket.gaierror as exc:
        console.print(f"[red]DNS lookup failed:[/red] {exc}")
        raise typer.Exit(1)
    for port in (80, 443):
        try:
            with socket.create_connection((host, port), timeout=2):
                console.print(f"[white]{port}/tcp[/white] reachable")
        except OSError:
            console.print(f"[dim]{port}/tcp not reachable[/dim]")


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
        response = result.get("response", result)
        append_session("user", message)
        append_session("assistant", str(response))
        console.print(response)
    except Exception as exc:
        console.print(f"[red]Request failed:[/red] {exc}")
        raise typer.Exit(1)


@app.command()
def tui() -> None:
    """Launch the interactive buck dashboard."""
    console.print(Panel.fit("buck", style="bold white"))
    console.print("[white]Models[/white]  [dim]configure BUCK_MODEL_API[/dim]")
    console.print("[white]Authorized tools[/white] [dim]ping and bounded recon[/dim]")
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
            url = os.getenv("BUCK_BACKEND_URL", "http://localhost:8080")
            try:
                result = AgentClient(url).chat(prompt.strip(), os.getenv("BUCK_MODEL", "local-default"))
                response = result.get("response", result)
                append_session("user", prompt.strip())
                append_session("assistant", str(response))
                console.print(response)
            except Exception as exc:
                console.print(f"[dim]Model unavailable: {exc}[/dim]")


def main() -> None:
    app()
