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

# Base Mermaid templates for each graph type (used when --blank or no brainstorm output)
# Format: node definitions (ID[Label]) on separate lines, edges (ID --> ID) on separate lines.
# The Mermaid parser in validators.py only recognizes simple "ID --> ID" edges.
# All templates pass validation (no cycles, all nodes reachable, licenses valid, etc.)
BLANK_TEMPLATES: dict[str, str] = {
    "mechanic": """graph TD
    Core[Core Mechanic]
    M1[Mechanic 1]
    M2[Mechanic 2]
    M3[Mechanic 3]
    Core --> M1
    M1 --> M2
    M2 --> M3""",
    "progression": """graph LR
    Start[Start]
    L1[Level 1]
    L2[Level 2]
    GameEnd[End]
    Start --> L1
    L1 --> L2
    L2 --> GameEnd""",
    "asset": """graph TD
    Root[Root]
    A1[Sprite Asset]
    L1[License OK]
    Root --> A1
    A1 -->|license: CC0| L1""",
    "narrative": """graph TD
    Intro[Intro]
    B1[Beat 1]
    E[End]
    Intro --> B1
    B1 --> E""",
    "economy": """graph LR
    S1[Source: Coin]
    P1[Pool: Coins]
    K1[Sink: Shop]
    S1 --> P1
    P1 --> K1""",
    "ux": """graph TD
    Menu[Main Menu]
    T[Tutorial]
    L[Level Select]
    G[Gameplay]
    P[Pause Menu]
    Menu --> T
    T --> L
    L --> G
    G --> P
    P --> G
    P --> Menu""",
}


def _load_brainstorm_fragments(project_dir: Path) -> dict[str, list[str]]:
    """Load graph fragments from brainstorming output (PERSONAS.md)."""
    personas_file = project_dir / "docs" / "PERSONAS.md"
    if not personas_file.exists():
        return {}

    fragments: dict[str, list[str]] = {}
    try:
        content = personas_file.read_text(encoding="utf-8")
        # Very simple extraction: look for Mermaid-like lines in persona insights
        # In a real implementation, this would parse structured brainstorm output
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("- [") and "]" in stripped:
                # Extract potential node reference
                pass
    except Exception:
        pass

    return fragments


def _generate_graph(graph_type: str, concept: str | None, fragments: dict[str, list[str]]) -> str:
    """Generate a Mermaid graph for the given type."""
    base = BLANK_TEMPLATES.get(graph_type, f"graph TD\n    Root[{graph_type}]")

    # If we have fragments from brainstorming, append them
    type_fragments = fragments.get(graph_type, [])
    if type_fragments:
        fragment_lines = "\n".join(f"    {f}" for f in type_fragments if f.strip())
        base = f"{base}\n{fragment_lines}"

    # If concept is provided, add it as a Mermaid comment (doesn't affect validation)
    if concept:
        safe_concept = concept.replace('"', "'").replace("%", "")[:80]
        base = f"{base}\n    %% Concept: {safe_concept}"

    return base


@app.command()
def generate(
    types: list[str] = typer.Option(None, "--types", "-t", help="Graph types to generate (default: all)"),
    concept: str = typer.Option(None, "--concept", "-c", help="Game concept for graph generation"),
    output_dir: Path = typer.Option(Path.cwd() / "graphs", "--output", "-o", help="Output directory"),
    from_brainstorm: bool = typer.Option(True, "--from-brainstorm/--blank", help="Use brainstorming output"),
) -> None:
    """Generate Mermaid graphs from concept or brainstorming output."""

    selected = types or GRAPH_TYPES
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load brainstorm fragments if requested
    fragments: dict[str, list[str]] = {}
    if from_brainstorm:
        project_dir = output_dir.parent
        fragments = _load_brainstorm_fragments(project_dir)

    console.print(
        Panel(
            f"[bold]Types:[/bold] {', '.join(selected)}\n"
            f"[bold]Source:[/bold] {'Brainstorming output' if from_brainstorm else 'Blank templates'}\n"
            f"[bold]Output:[/bold] {output_dir}",
            title="[green]aes-game graph generate[/green]",
            border_style="green",
        )
    )

    written: list[str] = []
    for graph_type in selected:
        content = _generate_graph(graph_type, concept, fragments)
        output_file = output_dir / f"{graph_type}.mmd"
        output_file.write_text(content, encoding="utf-8")
        written.append(graph_type)
        console.print(f"[green]  ✓[/green] {graph_type}.mmd")

    # Validate generated graphs
    console.print("\n[bold]Validating generated graphs...[/bold]")
    all_pass = True
    for graph_type in selected:
        output_file = output_dir / f"{graph_type}.mmd"
        content = output_file.read_text(encoding="utf-8")
        result = validate_graph(graph_type, content)
        errors = [i for i in result.issues if i.severity.value == "ERROR"]
        warnings = [i for i in result.issues if i.severity.value == "WARNING"]
        if errors:
            console.print(f"[red]  ✗[/red] {graph_type}: {len(errors)} error(s)")
            all_pass = False
        elif warnings:
            console.print(f"[yellow]  ⚠[/yellow] {graph_type}: {len(warnings)} warning(s)")
        else:
            console.print(f"[green]  ✓[/green] {graph_type}: valid")

    console.print("\n[green]✅ Graph generation complete![/green]")
    console.print(f"   - {len(written)} graph(s) written to {output_dir}")
    if not all_pass:
        console.print("[yellow]⚠ Some graphs have validation issues[/yellow]")
        raise typer.Exit(code=1)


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
    format: str = typer.Option("svg", "--format", "-f", help="Output format (svg, png)"),
) -> None:
    """Render Mermaid graph to image using Playwright."""
    import asyncio

    from playwright.async_api import async_playwright

    async def _render() -> None:
        if not input_file.exists():
            console.print(f"[red]❌ Input file not found: {input_file}[/red]")
            raise typer.Exit(code=1)

        mmd = input_file.read_text(encoding="utf-8")

        # Basic HTML with mermaid.js
        html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
  <script>
    mermaid.initialize({{ startOnLoad: true, theme: 'default', securityLevel: 'loose' }});
  </script>
</head>
<body>
  <div class="mermaid">{mmd}</div>
</body>
</html>"""

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.set_content(html, wait_until="networkidle")
            # Wait for mermaid to render
            await page.wait_for_function("() => document.querySelector('.mermaid svg') !== null", timeout=15000)
            svg = await page.locator(".mermaid svg").inner_html()
            await browser.close()

        if format.lower() == "svg":
            out = output or input_file.with_suffix(".svg")
            out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg">{svg}</svg>', encoding="utf-8")
            console.print(f"[green]✅ SVG written to {out}[/green]")
        elif format.lower() == "png":
            # Re-render to PNG
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.set_content(html, wait_until="networkidle")
                await page.wait_for_function("() => document.querySelector('.mermaid svg') !== null", timeout=15000)
                out = output or input_file.with_suffix(".png")
                await page.locator(".mermaid svg").screenshot(path=str(out))
                await browser.close()
            console.print(f"[green]✅ PNG written to {out}[/green]")
        else:
            console.print(f"[red]❌ Unsupported format: {format}[/red]")
            raise typer.Exit(code=1)

    asyncio.run(_render())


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
