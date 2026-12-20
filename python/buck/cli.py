from __future__ import annotations

import ipaddress
import os
import socket
import subprocess
import json
from datetime import datetime, timezone
from pathlib import Path
import shlex
import shutil

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.formatted_text import HTML
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from buck.client import AgentClient
from buck.slash import SLASH_COMMANDS, parse_slash
from buck.models import available_models
from buck.antlers import discover_antlers

app = typer.Typer(help="buck TUI and CLI", no_args_is_help=False)
console = Console()


class SlashCompleter(Completer):
    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        if not text.startswith("/") or any(char.isspace() for char in text):
            return
        for command in SLASH_COMMANDS:
            if command.name.startswith(text):
                yield Completion(command.name, start_position=-len(text), display=command.name,
                                 display_meta=command.description)


def slash_help() -> None:
    table = Table(title="Slash commands", show_header=True, header_style="bold")
    table.add_column("Command")
    table.add_column("Description")
    for command in SLASH_COMMANDS:
        table.add_row(command.name, command.description)
    console.print(table)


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
    update: bool = typer.Option(False, "--update", help="Update buck from the latest release"),
) -> None:
    """Run the buck terminal dashboard when no subcommand is supplied."""
    if update:
        update_buck()
        return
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


@app.command()
def update_buck() -> None:
    """Update buck using the platform installer."""
    if os.name == "nt":
        console.print("Run the Windows installer again:")
        console.print(r"  irm https://buck.syop200.com/install-windows.ps1 | iex")
        return
    script = "https://buck.syop200.com/install.sh"
    console.print(f"Running {script}")
    subprocess.run(["sh", "-c", f"curl -fsSL {script} | sh"], check=False)


def download_model(model: str) -> None:
    allowed = {
        "qwen3:8b",
        "qwen2.5-coder:7b",
        "qwen2.5:7b",
    }
    if model not in allowed:
        console.print("[red]Unsupported model profile[/red]")
        console.print("Available: " + ", ".join(sorted(allowed)))
        return
    if not shutil.which("ollama"):
        console.print("[red]Ollama not found[/red]")
        console.print("Install Ollama, then run: ollama pull " + model)
        return
    console.print(f"[white]Downloading {model}[/white]")
    subprocess.run(["ollama", "pull", model], check=False)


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
    console.print("[white]Type / for commands[/white]")
    session = PromptSession(completer=SlashCompleter(), complete_while_typing=True)
    while True:
        try:
            prompt = session.prompt(HTML("<ansibrightwhite>buck› </ansibrightwhite>"))
        except (EOFError, KeyboardInterrupt):
            console.print()
            return
        if prompt.strip().lower() in {"quit", "exit", "/quit"}:
            return
        if prompt.strip().startswith("/"):
            command, args = parse_slash(prompt)
            if command in {"/help", "/"}:
                slash_help()
            elif command == "/models":
                for profile in available_models():
                    marker = "*" if profile["default"] else "-"
                    console.print(f"{marker} {profile['id']}  {profile['name']}")
            elif command == "/status":
                console.print("[white]Backend[/white]", os.getenv("BUCK_BACKEND_URL", "http://localhost:8080"))
                console.print("[white]Model[/white]", os.getenv("BUCK_MODEL", "local-default"))
            elif command in {"/health", "/provider"}:
                health(os.getenv("BUCK_BACKEND_URL", "http://localhost:8080"))
            elif command == "/tools":
                console.print("Tools: ping, recon")
            elif command in {"/antlers", "/plugins"}:
                root = Path(__file__).resolve().parents[2] / "antlers" / "plugins"
                found = list(discover_antlers(root)) if root.exists() else []
                if found:
                    for antler in found:
                        console.print(f"{antler['name']} ({'enabled' if antler.get('enabled') else 'disabled'})")
                else:
                    console.print("No antlers found.")
            elif command in {"/sessions", "/history"}:
                root = Path(os.getenv("BUCK_SESSION_DIR", str(Path.home() / ".buck" / "sessions")))
                if root.exists():
                    console.print("\n".join(sorted(path.name for path in root.glob("*"))))
                else:
                    console.print("No saved sessions.")
            elif command == "/resume" and args:
                root = Path(os.getenv("BUCK_SESSION_DIR", str(Path.home() / ".buck" / "sessions")))
                session_file = root / args[0]
                if session_file.exists():
                    console.print(session_file.read_text())
                else:
                    console.print("Session not found.")
            elif command == "/ping" and args:
                ping(args[0], 1, 5)
            elif command == "/recon" and args:
                recon(args[0], True)
            elif command == "/update":
                update_buck()
            elif command == "/clear":
                console.clear()
            elif command == "/terms":
                terms = Path(__file__).resolve().parents[2] / "TERMS.md"
                console.print(terms.read_text() if terms.exists() else "Terms of Use not found.")
            elif command == "/download" and args:
                download_model(args[0])
            elif command == "/download":
                console.print("Usage: /download MODEL")
            else:
                console.print(f"[dim]Slash command not handled in this build: {command}[/dim]")
            continue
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
