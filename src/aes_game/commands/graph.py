"""aes-game graph command - Mermaid graph generation and validation."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.graph.validators import validate_graph

app = typer.Typer(name="graph", help="Generate and validate Mermaid graphs (6 types)")
console = Console()


GRAPH_TYPES = [
    "mechanic",
    "progression",
    "asset",
    "narrative",
    "economy",
    "ux",
]


@app.command()
def generate(
    types: list[str] = typer.Option(None, "--types", "-t", help="Graph types to generate (default: all)"),
    concept: str = typer.Option(None, "--concept", "-c", help="Game concept for graph generation"),
    output_dir: Path = typer.Option(Path.cwd() / "graphs", "--output", "-o", help="Output directory"),
    from_brainstorm: bool = typer.Option(True, "--from-brainstorm/--blank", help="Use brainstorming output"),
) -> None:
    """Generate Mermaid graphs from concept or brainstorming output."""

    selected = types or GRAPH_TYPES

    console.print(
        Panel(
            f"[bold]Types:[/bold] {', '.join(selected)}\n"
            f"[bold]Source:[/bold] {'Brainstorming output' if from_brainstorm else 'Blank templates'}\n"
            f"[bold]Output:[/bold] {output_dir}",
            title="[green]aes-game graph generate[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Graph generation not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Read brainstorming output (VISION.md, PERSONAS.md, graph fragments)")
    console.print("  2. Synthesize 6 complete Mermaid graphs")
    console.print("  3. Write to graphs/*.mmd")
    console.print("  4. Each graph type has validation rules (see validators.py)")


@app.command()
def validate(
    types: list[str] = typer.Option(None, "--types", "-t", help="Graph types to validate (default: all)"),
    input_dir: Path = typer.Option(Path.cwd() / "graphs", "--input", "-i", help="Input directory"),
    strict: bool = typer.Option(True, "--strict/--lenient", help="Fail on warnings"),
    all_flag: bool = typer.Option(False, "--all", help="Validate all six graph types"),
) -> None:
    """Validate Mermaid graphs against rules."""

    selected = types or GRAPH_TYPES

    console.print(
        Panel(
            f"[bold]Types:[/bold] {', '.join(selected)}\n"
            f"[bold]Input:[/bold] {input_dir}\n"
            f"[bold]Strict:[/bold] {strict}",
            title="[green]aes-game graph validate[/green]",
            border_style="green",
        )
    )

    graph_files = sorted(input_dir.glob("*.mmd")) if input_dir.exists() else []
    if all_flag:
        selected = GRAPH_TYPES
    if not graph_files:
        console.print(f"[red]BLOCKER: No graph files found in {input_dir}[/red]")
        raise typer.Exit(1)

    table = Table(title="Graph Validation Results")
    table.add_column("Type", style="cyan")
    table.add_column("Status", style="white")
    table.add_column("Issues", style="yellow")

    has_errors = False
    has_warnings = False
    for graph_type in selected:
        matches = [f for f in graph_files if f.stem.lower() == graph_type]
        if not matches:
            status, issues = "[red]MISSING[/red]", f"no {graph_type}.mmd"
            has_errors = True
        else:
            content = matches[0].read_text(encoding="utf-8")
            result = validate_graph(graph_type, content)
            errors = [i for i in result.issues if i.severity.value == "ERROR"]
            warnings = [i for i in result.issues if i.severity.value == "WARNING"]
            if errors:
                status = "[red]FAIL[/red]"
                has_errors = True
            elif warnings:
                status = "[yellow]WARN[/yellow]"
                has_warnings = True
            else:
                status = "[green]PASS[/green]"
            issues = ", ".join(i.message for i in errors + warnings) or "—"
        table.add_row(graph_type, status, issues)

    console.print(table)
    if has_errors or (strict and has_warnings):
        raise typer.Exit(1)


@app.command()
def render(
    input_file: Path = typer.Option(..., "--input", "-i", help="Input .mmd file"),
    output: Path = typer.Option(None, "--output", "-o", help="Output image (PNG/SVG)"),
    format: str = typer.Option("svg", "--format", "-f", help="Output format (svg, png, pdf)"),
) -> None:
    """Render Mermaid graph to image."""

    console.print(
        Panel(
            f"[bold]Input:[/bold] {input_file}\n"
            f"[bold]Output:[/bold] {output or 'stdout'}\n"
            f"[bold]Format:[/bold] {format}",
            title="[green]aes-game graph render[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Graph rendering not yet implemented[/yellow]")
    console.print("Will use mermaid-cli or pyppeteer to render .mmd to image")


@app.command()
def list_types() -> None:
    """List available graph types."""
    table = Table(title="Mermaid Graph Types")
    table.add_column("Type", style="cyan")
    table.add_column("Purpose", style="white")
    table.add_column("Key Validation", style="green")

    table.add_row("mechanic", "Mechanic dependencies & unlocks", "No cycles, all leaves implementable")
    table.add_row("progression", "Player advancement paths", "All reachable, no dead ends")
    table.add_row("asset", "Assets needed per scene/mechanic", "License tags, format compatibility")
    table.add_row("narrative", "Story beats, branches, conditions", "No orphans, branches resolve")
    table.add_row("economy", "Resources, sinks, sources, formulas", "Conservation, no infinite loops")
    table.add_row("ux", "Screen transitions, user journeys", "FC-1..FC-9 compliance")

    console.print(table)
