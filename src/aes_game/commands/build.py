"""aes-game build command - Template rendering and Godot export."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(name="build", help="Render templates → complete Godot project + exports")
console = Console()


EXPORT_TARGETS = ["web", "windows", "linux", "macos"]


@app.command()
def build(
    targets: list[str] = typer.Option(EXPORT_TARGETS, "--targets", "-t", help="Export targets"),
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
    output: Path = typer.Option(None, "--output", "-o", help="Output directory (default: project/build)"),
    clean: bool = typer.Option(False, "--clean", help="Clean build directory first"),
    verify: bool = typer.Option(True, "--verify/--no-verify", help="Run verification after build"),
) -> None:
    """Build and export the game project."""

    console.print(
        Panel(
            f"[bold]Targets:[/bold] {', '.join(targets)}\n"
            f"[bold]Project:[/bold] {project}\n"
            f"[bold]Output:[/bold] {output or project / 'build'}\n"
            f"[bold]Clean:[/bold] {clean}\n"
            f"[bold]Verify:[/bold] {verify}",
            title="[green]aes-game build[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Build not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Render all Jinja2 templates from graphs/ + assets/manifest.yaml")
    console.print("  2. Generate complete Godot project (scenes, scripts, autoloads, UI)")
    console.print("  3. Export to specified targets (web, windows, linux, macos)")
    console.print("  4. Generate attribution manifest + license summary")
    console.print("  5. Run verification gates if --verify")


@app.command()
def render_templates(
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
    graphs_dir: Path = typer.Option(Path.cwd() / "graphs", "--graphs", "-g", help="Graphs directory"),
    assets_manifest: Path = typer.Option(
        Path.cwd() / "assets" / "manifest.yaml", "--manifest", "-m", help="Asset manifest"
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be generated"),
) -> None:
    """Render templates from graphs into Godot project (without export)."""

    console.print(
        Panel(
            f"[bold]Project:[/bold] {project}\n"
            f"[bold]Graphs:[/bold] {graphs_dir}\n"
            f"[bold]Manifest:[/bold] {assets_manifest}\n"
            f"[bold]Dry run:[/bold] {dry_run}",
            title="[green]aes-game build render-templates[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Template rendering not yet implemented[/yellow]")
    console.print("Templates generated from each graph type:")

    templates = [
        ("mechanic.mmd", "scripts/components/*.gd", "Player controller, enemy, collectible base classes"),
        (
            "progression.mmd",
            "scenes/level_*.tscn, scripts/autoloads/progression.gd",
            "Level scenes, save/load, unlocks",
        ),
        ("asset.mmd", "scripts/autoloads/resource_manager.gd, import scripts", "Texture/audio import settings"),
        ("narrative.mmd", "scripts/systems/dialogue.gd, data/dialogue/*.yaml", "Dialogue system, narrative triggers"),
        ("economy.mmd", "scripts/autoloads/economy.gd", "Currency, inventory, shop, upgrades"),
        ("ux.mmd", "scenes/ui/*.tscn, scripts/components/ui/*.gd", "Menus, HUD, pause, settings, game over"),
    ]

    for graph, outputs, desc in templates:
        console.print(f"  [cyan]{graph}[/cyan] → {outputs}")
        console.print(f"    {desc}")


@app.command()
def list_targets() -> None:
    """List available export targets."""
    table = Table(title="Export Targets")
    table.add_column("Target", style="cyan")
    table.add_column("Platform", style="white")
    table.add_column("Output", style="green")

    table.add_row("web", "HTML5 / WebAssembly", "build/web/index.html")
    table.add_row("windows", "Windows Desktop", "build/windows/game.exe")
    table.add_row("linux", "Linux / X11", "build/linux/game")
    table.add_row("macos", "macOS", "build/macos/game.app")

    console.print(table)
