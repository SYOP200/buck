from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SlashCommand:
    name: str
    description: str


SLASH_COMMANDS = (
    SlashCommand("/models", "List and select local models"),
    SlashCommand("/model", "Select the active model"),
    SlashCommand("/health", "Check the configured backend"),
    SlashCommand("/status", "Show buck status"),
    SlashCommand("/new", "Start a new conversation"),
    SlashCommand("/clear", "Clear the visible conversation"),
    SlashCommand("/history", "Show conversation history"),
    SlashCommand("/sessions", "List saved sessions"),
    SlashCommand("/save", "Save the current session"),
    SlashCommand("/resume", "Resume a session"),
    SlashCommand("/tools", "List available tools"),
    SlashCommand("/antlers", "List antlers"),
    SlashCommand("/plugins", "Alias for /antlers"),
    SlashCommand("/enable", "Enable an antler"),
    SlashCommand("/disable", "Disable an antler"),
    SlashCommand("/permissions", "Show antler permissions"),
    SlashCommand("/ping", "Run bounded ping against an authorized target"),
    SlashCommand("/recon", "Run bounded authorized recon"),
    SlashCommand("/shell", "Request allowlisted shell execution"),
    SlashCommand("/files", "Manage filesystem scope"),
    SlashCommand("/search", "Search configured sources"),
    SlashCommand("/web", "Open or search authorized web sources"),
    SlashCommand("/config", "Show configuration"),
    SlashCommand("/set", "Set a buck option"),
    SlashCommand("/env", "Show non-secret environment settings"),
    SlashCommand("/provider", "Configure a model provider"),
    SlashCommand("/download", "Download an optional model"),
    SlashCommand("/update", "Update buck"),
    SlashCommand("/terms", "Show Terms of Use"),
    SlashCommand("/help", "Show slash commands"),
    SlashCommand("/quit", "Exit buck"),
)


def parse_slash(text: str) -> tuple[str, list[str]]:
    text = text.strip()
    if not text.startswith("/"):
        return "", []
    parts = text.split()
    return parts[0].lower(), parts[1:]
