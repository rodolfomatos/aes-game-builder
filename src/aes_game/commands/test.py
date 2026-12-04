"""aes-game test command - Autonomous UI/UX testing."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(name="test", help="Autonomous UI/UX testing (Playwright + Godot headless)")
console = Console()


TEST_MODES = ["web", "headless"]
TEST_CATEGORIES = ["smoke", "mechanic", "progression", "accessibility", "performance", "ux", "all"]


@app.command()
def ui(
    mode: str = typer.Option("web", "--mode", "-m", help="Test mode: web (Playwright) or headless (Godot)"),
    category: str = typer.Option("all", "--category", "-c", help="Test category"),
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
    browsers: list[str] = typer.Option(["chromium"], "--browser", "-b", help="Browsers (web mode)"),
    headed: bool = typer.Option(False, "--headed", help="Run headed (visible browser)"),
    retries: int = typer.Option(0, "--retries", "-r", help="Retry failed tests"),
) -> None:
    """Run UI tests on exported game."""

    console.print(
        Panel(
            f"[bold]Mode:[/bold] {mode}\n"
            f"[bold]Category:[/bold] {category}\n"
            f"[bold]Project:[/bold] {project}\n"
            f"[bold]Browsers:[/bold] {', '.join(browsers)}\n"
            f"[bold]Headed:[/bold] {headed}",
            title="[green]aes-game test ui[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ UI testing not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Export game to HTML5 (web mode) or run headless (headless mode)")
    console.print("  2. Run Playwright tests (Chromium/Firefox/WebKit) or Godot GUT tests")
    console.print("  3. Test categories: smoke, mechanic, progression, accessibility, performance")
    console.print("  4. Visual regression via screenshot comparison")
    console.print("  5. Output: test results, screenshots, trace files")


@app.command()
def ux(
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
    manifests_dir: Path = typer.Option(
        Path.cwd() / "docs" / "UX" / "pages", "--manifests", "-m", help="UX manifests directory"
    ),
) -> None:
    """Validate UX manifests (FC-1..FC-9)."""

    console.print(
        Panel(
            f"[bold]Project:[/bold] {project}\n[bold]Manifests:[/bold] {manifests_dir}",
            title="[green]aes-game test ux[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ UX manifest validation not yet implemented[/yellow]")
    console.print("FC-1..FC-9 checks:")

    checks = [
        ("FC-1", "Route exists in router definitions", "BLOCKER"),
        ("FC-2", "Components declared ↔ imported", "BLOCKER"),
        ("FC-3", "Storybook story exists", "BLOCKER"),
        ("FC-4", "Navigation closure (target has manifest)", "BLOCKER"),
        ("FC-5", "Data surface endpoints referenced in source", "WARNING"),
        ("FC-6", "No orphan routes (if router detectable)", "BLOCKER"),
        ("FC-7", "SITEMAP.md matches generated sitemap", "BLOCKER"),
        ("FC-8", "YAML schema valid (aes/ux-v1)", "BLOCKER"),
        ("FC-9", "Design system consistency (DESIGN.md tokens)", "BLOCKER"),
    ]

    for fc, desc, severity in checks:
        color = "red" if severity == "BLOCKER" else "yellow"
        console.print(f"  [{color}]{fc}[/{color}] {desc} — {severity}")


@app.command()
def list_categories() -> None:
    """List available test categories."""
    table = Table(title="Test Categories")
    table.add_column("Category", style="cyan")
    table.add_column("Description", style="white")
    table.add_column("Mode", style="green")

    table.add_row("smoke", "Game launches, main menu loads, basic navigation", "web + headless")
    table.add_row("mechanic", "Each core mechanic behaves per spec", "web + headless")
    table.add_row("progression", "Save/load, level unlock, currency persistence", "web + headless")
    table.add_row("accessibility", "Color contrast, keyboard nav, screen reader labels", "web")
    table.add_row("performance", "FPS, memory, load times (budgets from REQUIREMENTS)", "web + headless")
    table.add_row("ux", "UX manifest validation (FC-1..FC-9)", "web")
    table.add_row("all", "Run all categories", "web + headless")

    console.print(table)
