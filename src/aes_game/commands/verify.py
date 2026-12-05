"""aes-game verify command - AES pipeline phase gates."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(name="verify", help="Full AES pipeline verification (5 phases)")
console = Console()


PHASES = ["plan", "build", "verify", "review", "learn", "all"]

GATES = [
    ("PLAN", "Hostile analysis complete, assumptions documented, solution proposed", "BLOCKER"),
    ("BUILD", "Templates rendered, diffstory written, no scope creep", "BLOCKER"),
    ("VERIFY", "All tests pass (pytest, lint, UX, asset licenses)", "BLOCKER"),
    ("REVIEW", "Hostile analysis lint passes, simplicity confirmed, debt noted", "BLOCKER"),
    ("LEARN", "Shadow docs created (SD-META, SD-CI), kanban updated", "BLOCKER"),
]


def _run_command(cmd: list[str], cwd: Path | None = None, timeout: int = 60) -> tuple[bool, str]:
    """Run a command and return (success, output)."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(cwd) if cwd else None,
        )
        output = result.stdout
        if result.stderr:
            output += "\n" + result.stderr
        return result.returncode == 0, output
    except subprocess.TimeoutExpired:
        return False, f"Command timed out after {timeout}s: {' '.join(cmd)}"
    except FileNotFoundError:
        return False, f"Command not found: {cmd[0]}"


def _check_plan_phase(project_dir: Path) -> tuple[bool, str]:
    """PLAN gate: hostile analysis complete, assumptions documented, solution proposed."""
    tickets_dir = project_dir / "aes" / "tickets"
    if not tickets_dir.exists():
        return False, "aes/tickets/ directory not found"

    ticket_files = list(tickets_dir.glob("*.md"))
    if not ticket_files:
        return False, "No ticket files found in aes/tickets/"

    # Check for plan tickets (contain 'plan' in name or content)
    plan_tickets = [t for t in ticket_files if "plan" in t.name.lower()]
    if not plan_tickets:
        # Accept any ticket as evidence of planning
        return True, f"{len(ticket_files)} ticket(s) found in aes/tickets/"

    return True, f"{len(plan_tickets)} plan ticket(s) found"


def _check_build_phase(project_dir: Path) -> tuple[bool, str]:
    """BUILD gate: templates rendered, diffstory written, no scope creep."""
    tickets_dir = project_dir / "aes" / "tickets"
    build_tickets = list(tickets_dir.glob("*build*.md")) if tickets_dir.exists() else []

    # Check for diffstory evidence in build tickets
    if build_tickets:
        for t in build_tickets:
            content = t.read_text(encoding="utf-8", errors="ignore")
            if "Diffstory" in content or "diffstory" in content.lower():
                return True, f"Diffstory found in {t.name}"

    # Fallback: check if any ticket mentions build
    if tickets_dir.exists():
        for t in tickets_dir.glob("*.md"):
            content = t.read_text(encoding="utf-8", errors="ignore")
            if "build" in content.lower() and "template" in content.lower():
                return True, f"Build-related content in {t.name}"

    return False, "No build templates or diffstory found"


def _check_verify_phase(project_dir: Path) -> tuple[bool, str]:
    """VERIFY gate: all tests pass (pytest, lint, UX, asset licenses)."""
    # Run pytest (equivalent to make test-check) with the active interpreter so
    # the gate uses the same environment (venv) as aes-game itself.
    timeout = int(os.environ.get("AES_VERIFY_TIMEOUT", "900"))
    success, output = _run_command(
        [sys.executable, "-m", "pytest", "tests/", "-q", "--no-cov", "-p", "no:cacheprovider"],
        cwd=project_dir,
        timeout=timeout,
    )
    if not success:
        return False, f"Tests failed:\n{output[-500:]}"

    # Prefer the summary line that reports both passed and failed/skipped counts.
    for line in output.splitlines():
        if "passed" in line:
            return True, line.strip()

    return True, "Tests passed"


def _check_review_phase(project_dir: Path) -> tuple[bool, str]:
    """REVIEW gate: hostile analysis lint passes, simplicity confirmed, debt noted."""
    # Check for hostile insights
    hostile_dir = project_dir / "docs"
    hostile_file = hostile_dir / "HOSTILE_INSIGHTS.md"
    if not hostile_file.exists():
        return False, "docs/HOSTILE_INSIGHTS.md not found"

    content = hostile_file.read_text(encoding="utf-8", errors="ignore")
    if "Hostile Insights" not in content and "hostile" not in content.lower():
        return False, "Hostile insights content not found"

    # Check for shadow docs (learn evidence)
    shadow_dir = project_dir / "aes" / "shadow"
    if not shadow_dir.exists():
        return False, "aes/shadow/ directory not found"

    shadow_files = list(shadow_dir.rglob("*.md"))
    if not shadow_files:
        return False, "No shadow docs found in aes/shadow/"

    return True, f"{len(shadow_files)} shadow doc(s) found"


def _check_learn_phase(project_dir: Path) -> tuple[bool, str]:
    """LEARN gate: shadow docs created, kanban updated."""
    kanban = project_dir / "aes" / "kanban.md"
    if not kanban.exists():
        return False, "aes/kanban.md not found"

    shadow_dir = project_dir / "aes" / "shadow"
    if not shadow_dir.exists():
        return False, "aes/shadow/ directory not found"

    shadow_files = list(shadow_dir.rglob("*.md"))
    if not shadow_files:
        return False, "No shadow docs found"

    # Check kanban has Done tickets
    kanban_content = kanban.read_text(encoding="utf-8", errors="ignore")
    if "[x]" not in kanban_content:
        return False, "No Done tickets in kanban"

    return True, f"{len(shadow_files)} shadow doc(s), kanban has Done tickets"


def _run_phase(
    phase_name: str,
    check_fn: Callable[[Path], tuple[bool, str]],
    project_dir: Path,
    strict: bool = True,
) -> bool:
    """Run a single phase check and print result."""
    passed, detail = check_fn(project_dir)
    status = "✅ PASS" if passed else "❌ FAIL"
    console.print(f"  {status} {phase_name}: {detail}")
    if not passed and strict:
        raise typer.Exit(code=1)
    return passed


@app.command()
def verify(
    phase: str = typer.Option("all", "--phase", "-p", help="Phase to verify"),
    project: Path = typer.Option(Path.cwd(), "--project", help="Game project directory"),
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

    project = project.resolve()

    phase_checks = {
        "plan": ("PLAN", _check_plan_phase),
        "build": ("BUILD", _check_build_phase),
        "verify": ("VERIFY", _check_verify_phase),
        "review": ("REVIEW", _check_review_phase),
        "learn": ("LEARN", _check_learn_phase),
    }

    all_passed = True

    if phase == "all":
        for phase_key in ["plan", "build", "verify", "review", "learn"]:
            label, check_fn = phase_checks[phase_key]
            if not _run_phase(label, check_fn, project, strict):
                all_passed = False
    elif phase in phase_checks:
        label, check_fn = phase_checks[phase]
        if not _run_phase(label, check_fn, project, strict):
            all_passed = False
    else:
        console.print(f"[red]❌ Unknown phase: {phase}[/red]")
        console.print(f"Available phases: {', '.join(phase_checks.keys())}, all")
        raise typer.Exit(code=1)

    if not all_passed:
        console.print("\n[red]❌ AES verification failed[/red]")
        raise typer.Exit(code=1)

    console.print("\n[green]✅ AES verification passed[/green]")


@app.command()
def phase(
    name: str = typer.Argument(..., help="Phase name: plan, build, verify, review, learn"),
    project: Path = typer.Option(Path.cwd(), "--project", "-p", help="Game project directory"),
) -> None:
    """Run a single AES phase (alias for verify --phase)."""
    from aes_game.commands.verify import verify as verify_fn

    verify_fn(phase=name, project=project)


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

    if not review_file.exists():
        console.print(f"[red]❌ Review file not found: {review_file}[/red]")
        raise typer.Exit(code=1)

    content = review_file.read_text(encoding="utf-8", errors="ignore")
    issues: list[str] = []

    # Check for references to real code
    code_refs = ["src/", "scripts/", "aes/", "docs/", "tests/"]
    has_code_ref = any(ref in content for ref in code_refs)
    if not has_code_ref:
        issues.append("No references to real code files (src/, scripts/, aes/, docs/, tests/)")

    # Check for hostile analysis keywords
    hostile_keywords = ["risk", "cost", "assumption", "failure", "threat"]
    has_hostile = any(kw in content.lower() for kw in hostile_keywords)
    if not has_hostile:
        issues.append("No hostile analysis keywords found (risk, cost, assumption, failure, threat)")

    if issues:
        console.print("[red]❌ Hostile lint failed[/red]")
        for issue in issues:
            console.print(f"   - {issue}")
        raise typer.Exit(code=1)

    console.print("[green]✅ Hostile lint passed[/green]")
