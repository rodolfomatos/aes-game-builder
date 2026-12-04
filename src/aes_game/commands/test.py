"""aes-game test command - Autonomous UI/UX testing."""

import asyncio
from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.testing.godot_headless import run_godot_headless_tests
from aes_game.testing.playwright_runner import run_playwright_tests
from aes_game.testing.ux_checks import UXValidator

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

    project = project.resolve()

    if mode == "web":
        try:
            results: dict[str, Any] = asyncio.run(run_playwright_tests(project, category=category, browsers=browsers))
        except Exception as exc:  # pragma: no cover - Playwright not installed
            console.print(f"[red]❌ Playwright error: {exc}[/red]")
            console.print("[dim]Install: npx playwright install --with-deps chromium[/dim]")
            raise typer.Exit(code=1) from exc

        total_passed = sum(r.passed for r in results.values())
        total_failed = sum(r.failed for r in results.values())

        console.print("\n[green]✓ UI tests complete![/green]")
        console.print(f"   - {total_passed} passed, {total_failed} failed")
        for cat, result in results.items():
            status = "✅" if result.failed == 0 else "❌"
            console.print(f"   {status} {cat}: {result.passed}/{result.passed + result.failed}")

        if total_failed > 0:
            raise typer.Exit(code=1)

    elif mode == "headless":
        result = run_godot_headless_tests(project)
        console.print("\n[green]✓ Godot headless test complete![/green]")
        if result.passed:
            console.print(f"   - {result.name}: PASSED ({result.duration_ms:.0f}ms)")
        else:
            console.print(f"   - {result.name}: FAILED ({result.duration_ms:.0f}ms)")
            if result.error:
                console.print(f"   [red]Error:[/red] {result.error}")
            if result.output:
                console.print(f"   [dim]{result.output[:500]}[/dim]")
            raise typer.Exit(code=1)
    else:
        console.print(f"[red]❌ Unknown mode: {mode}[/red]")
        console.print(f"Available modes: {', '.join(TEST_MODES)}")
        raise typer.Exit(code=1)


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

    manifests_dir = manifests_dir.resolve()
    validator = UXValidator(manifests_dir)
    results = validator.run_all()

    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    blockers = sum(1 for r in results if not r.passed and r.severity == "BLOCKER")
    warnings = sum(1 for r in results if not r.passed and r.severity == "WARNING")

    console.print("\n[green]✓ UX validation complete![/green]")
    console.print(f"   - {passed}/{total} checks passed")
    console.print(f"   - {blockers} BLOCKER failures, {warnings} WARNING failures")

    for r in results:
        status = "✅" if r.passed else ("❌" if r.severity == "BLOCKER" else "⚠️")
        console.print(f"   {status} {r.fc_id}: {r.description}")
        if r.detail:
            console.print(f"      [dim]{r.detail}[/dim]")

    if failed > 0:
        if blockers > 0:
            console.print("[red]❌ BLOCKER: UX validation failed[/red]")
            raise typer.Exit(code=1)
        else:
            console.print("[yellow]⚠ UX validation has warnings[/yellow]")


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
