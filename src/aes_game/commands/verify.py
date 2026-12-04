"""aes-game verify command - AES pipeline phase gates."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(name="verify", help="Full AES pipeline verification (5 phases)")
console = Console()


PHASES = ["plan", "build", "verify", "review", "learn", "all"]


@app.command()
def verify(
    phase: str = typer.Option("all", "--phase", "-p", help="Phase to verify"),
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
    ticket: str = typer.Option(None, "--ticket", "-t", help="Specific ticket (e.g., T001)"),
    strict: bool = typer.Option(True, "--strict/--lenient", help="Fail on warnings"),
) -> None:
    """Run AES pipeline verification for specified phase(s)."""

    console.print(
        Panel(
            f"[bold]Phase:[/bold] {phase}\n"
            f"[bold]Project:[/bold] {project}\n"
            f"[bold]Ticket:[/bold] {ticket or 'all'}\n"
            f"[bold]Strict:[/bold] {strict}",
            title="[green]aes-game verify[/green]",
            border_style="green",
        )
    )

    if phase == "all":
        console.print("Running all 5 phases:")
        for p in PHASES[:-1]:
            console.print(f"  🔄 Phase: {p.upper()}")
        console.print()

    console.print("[yellow]⚠ AES verification not yet implemented[/yellow]")
    console.print("Phase gates:")

    gates = [
        ("PLAN", "Hostile analysis complete, assumptions documented, solution proposed", "BLOCKER"),
        ("BUILD", "Templates rendered, diffstory written, no scope creep", "BLOCKER"),
        ("VERIFY", "All tests pass (Godot, Playwright, UX, asset licenses)", "BLOCKER"),
        ("REVIEW", "Hostile analysis lint passes, simplicity confirmed, debt noted", "BLOCKER"),
        ("LEARN", "Shadow docs created (SD-META, SD-CI), kanban updated", "BLOCKER"),
    ]

    table = Table(title="AES Phase Gates")
    table.add_column("Phase", style="cyan")
    table.add_column("Gate Criteria", style="white")
    table.add_column("Severity", style="red")

    for phase_name, criteria, severity in gates:
        table.add_row(phase_name, criteria, severity)

    console.print(table)


@app.command()
def phase(
    name: str = typer.Argument(..., help="Phase name: plan, build, verify, review, learn"),
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
) -> None:
    """Run a single AES phase (alias for verify --phase)."""
    from aes_game.commands.verify import verify as verify_cmd

    verify_cmd(phase=name, project=project)


@app.command()
def list_phases() -> None:
    """List AES phases and their purpose."""
    table = Table(title="AES Phases")
    table.add_column("Phase", style="cyan")
    table.add_column("Purpose", style="white")
    table.add_column("Key Output", style="green")

    table.add_row("Plan", "Hostile analysis, assumptions, solution proposal", "aes/tickets/TXXX-plan.md")
    table.add_row("Build", "Implementation, template rendering, diffstory", "aes/tickets/TXXX-build.md")
    table.add_row("Verify", "Quality gates: tests, lint, UX, assets, performance", "aes/tickets/TXXX-verify.md")
    table.add_row("Review", "Critical review: simplicity, correctness, debt", "aes/tickets/TXXX-review.md")
    table.add_row("Learn", "Shadow docs, insights, kanban update", "aes/shadow/SD-*.md, kanban.md")

    console.print(table)


@app.command()
def hostile_lint(
    review_file: Path = typer.Argument(..., help="Review file to lint"),
) -> None:
    """Run hostile analysis lint on a review file."""

    console.print(
        Panel(
            f"[bold]Review file:[/bold] {review_file}",
            title="[green]aes-game verify hostile-lint[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Hostile analysis lint not yet implemented[/yellow]")
    console.print("Checks that hostile analysis references real code files (scripts/, lib/, aes/, docs/, tests/)")
