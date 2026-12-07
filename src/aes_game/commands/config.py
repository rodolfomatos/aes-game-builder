"""aes-game config command - Manage AES Game Builder configuration."""

import typer
from rich.console import Console
from rich.table import Table

from aes_game.config import (
    CONFIG_FILE,
    get_all_config,
    get_config,
    set_config,
    show_config,
)

app = typer.Typer(name="config", help="Manage AES Game Builder configuration")
console = Console()


@app.command()
def show() -> None:
    """Show current configuration."""
    show_config()


@app.command()
def get(key: str) -> None:
    """Get a specific configuration value."""
    value = get_config(key)
    if value is None:
        console.print(f"[yellow]Key '{key}' not found[/yellow]")
        raise typer.Exit(code=1)
    console.print(value)


@app.command()
def set(key: str, value: str) -> None:
    """Set a configuration value."""
    set_config(key, value)
    console.print(f"[green]✓[/green] Set {key} = {value}")


@app.command()
def path() -> None:
    """Show the configuration file path."""
    console.print(f"Config file: {CONFIG_FILE}")
    console.print(f"Exists: {CONFIG_FILE.exists()}")


@app.command()
def edit() -> None:
    """Open the configuration file in the default editor."""
    import os
    import subprocess

    editor = os.environ.get("EDITOR", "nano")
    subprocess.run([editor, str(CONFIG_FILE)])


@app.command()
def reset() -> None:
    """Reset configuration to defaults (removes config file)."""
    if CONFIG_FILE.exists():
        CONFIG_FILE.unlink()
        console.print("[green]✓[/green] Configuration reset to defaults")
    else:
        console.print("[yellow]No config file to reset[/yellow]")


@app.command()
def doctor() -> None:
    """Check configuration health."""
    config = get_all_config()

    table = Table(title="Configuration Health Check")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="white")
    table.add_column("Status", style="green")

    for key, value in config.items():
        if "key" in key.lower() or "token" in key.lower():
            status = "[green]✓ Set[/green]" if value else "[red]✗ Not set[/red]"
            display = "***" if value else "(not set)"
        else:
            status = "[green]OK[/green]"
            display = str(value)
        table.add_row(key, display, status)

    console.print(table)

    # Check for common issues
    issues = []
    if not get_config("google_fonts_api_key"):
        issues.append("Google Fonts API key not set (run: aes-game config set google_fonts_api_key YOUR_KEY)")
    if not get_config("freesound_token"):
        issues.append("Freesound token not set (run: aes-game config set freesound_token YOUR_TOKEN)")

    if issues:
        console.print("\n[bold yellow]Issues found:[/bold yellow]")
        for issue in issues:
            console.print(f"  • {issue}")
    else:
        console.print("\n[green]✓ All tokens configured[/green]")
