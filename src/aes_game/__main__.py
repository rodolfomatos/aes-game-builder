"""AES Game Builder CLI - Main entry point."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from aes_game.commands import assets, brainstorm, build, config, graph, init, test, verify

app = typer.Typer(
    name="aes-game",
    help="AES Game Builder - Generate Godot games with engineering rigor",
    add_completion=False,
    rich_markup_mode="rich",
)

console = Console()

# Add subcommands
app.add_typer(init.app, name="init")
app.add_typer(brainstorm.app, name="brainstorm")
app.add_typer(assets.app, name="assets")
app.add_typer(graph.app, name="graph")
app.add_typer(test.app, name="test")
app.add_typer(build.app, name="build")
app.add_typer(verify.app, name="verify")
app.add_typer(config.app, name="config")


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(False, "--version", "-v", help="Show version"),
) -> None:
    """AES Game Builder - Generate Godot games with engineering rigor."""
    if version:
        from aes_game import __version__

        console.print(f"[bold green]aes-game[/bold green] v{__version__}")
        raise typer.Exit()

    if ctx.invoked_subcommand is None:
        # Show help with custom formatting
        banner = Text()
        banner.append("🎮 ", style="bold")
        banner.append("AES Game Builder", style="bold green")
        banner.append(" — Generate Godot games with engineering rigor\n\n", style="dim")

        banner.append("Commands:\n", style="bold")
        banner.append("  init        ", style="cyan")
        banner.append("Create new Godot project with full AES structure\n")
        banner.append("  brainstorm  ", style="cyan")
        banner.append("Multi-persona AI brainstorming (8 perspectives)\n")
        banner.append("  assets      ", style="cyan")
        banner.append("Discover, download, verify free assets from multiple sources\n")
        banner.append("  graph       ", style="cyan")
        banner.append("Generate and validate Mermaid graphs (6 types)\n")
        banner.append("  test        ", style="cyan")
        banner.append("Autonomous UI/UX testing (Playwright + Godot headless)\n")
        banner.append("  build       ", style="cyan")
        banner.append("Render templates → complete Godot project + exports\n")
        banner.append("  verify      ", style="cyan")
        banner.append("Full AES pipeline verification (5 phases)\n")
        banner.append("  config      ", style="cyan")
        banner.append("Manage API tokens and configuration\n")

        console.print(Panel(banner, title="[bold]aes-game[/bold]", border_style="green"))
        raise typer.Exit()


if __name__ == "__main__":
    app()
