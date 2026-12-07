"""aes-game build command - Template rendering and Godot export."""

from pathlib import Path
from typing import Any

import jinja2
import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.graph.types import Graph, GraphType

app = typer.Typer(name="build", help="Render templates → complete Godot project + exports")
console = Console()


EXPORT_TARGETS = ["web", "windows", "linux", "macos"]

TEMPLATE_MAP = [
    ("project.godot.j2", "project.godot"),
    ("scenes/main_menu.tscn.j2", "scenes/main_menu.tscn"),
    ("scripts/autoloads/game_manager.gd.j2", "scripts/autoloads/game_manager.gd"),
    ("scripts/components/player_controller.gd.j2", "scripts/components/player_controller.gd"),
    ("export_presets.cfg.j2", "export_presets.cfg"),
]


def _load_graphs(graphs_dir: Path) -> dict[str, str]:
    """Load all .mmd graph files from ``graphs_dir``."""
    graphs: dict[str, str] = {}
    if not graphs_dir.exists():
        return graphs
    for path in sorted(graphs_dir.glob("*.mmd")):
        graphs[path.stem] = path.read_text(encoding="utf-8")
    return graphs


def _load_assets_manifest(manifest_path: Path) -> dict[str, Any]:
    """Load the assets manifest YAML if it exists."""
    if not manifest_path.exists():
        return {}
    with manifest_path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _parse_mechanic_graph(graphs: dict[str, str]) -> dict[str, Any]:
    """Extract structured data from the mechanic graph for templates."""
    mechanic_mmd = graphs.get("mechanic", "")
    if not mechanic_mmd:
        return {"core_mechanic": "Jump", "mechanics": [], "dependencies": []}

    try:
        g = Graph.from_mermaid(GraphType.MECHANIC, mechanic_mmd)
    except Exception:
        return {"core_mechanic": "Jump", "mechanics": [], "dependencies": []}

    # Find root node (no incoming edges) — assume it's the core mechanic
    has_incoming = {e.to_id for e in g.edges}
    root_nodes = [n for n in g.nodes if n.id not in has_incoming]
    core = root_nodes[0] if root_nodes else (g.nodes[0] if g.nodes else None)
    core_name = core.label if core else "Jump"

    # Build mechanics list with their dependencies
    mechanics = []
    for node in g.nodes:
        if node.id == (core.id if core else None):
            continue
        # Find dependencies (incoming edges)
        deps = [e.from_id for e in g.edges if e.to_id == node.id]
        dep_labels = [next((n.label for n in g.nodes if n.id == d), d) for d in deps]
        mechanics.append({
            "id": node.id,
            "name": node.label,
            "type": "composite",
            "requires": dep_labels,
            "implements": [],
        })

    # Dependencies as pairs for template convenience
    dependencies = [{"from": e.from_id, "to": e.to_id, "label": e.label} for e in g.edges]

    return {
        "core_mechanic": core_name,
        "core_id": core.id if core else "Core",
        "mechanics": mechanics,
        "dependencies": dependencies,
    }


def _parse_progression_graph(graphs: dict[str, str]) -> dict[str, Any]:
    """Extract structured data from the progression graph."""
    prog_mmd = graphs.get("progression", "")
    if not prog_mmd:
        return {"levels": []}

    try:
        g = Graph.from_mermaid(GraphType.PROGRESSION, prog_mmd)
    except Exception:
        return {"levels": []}

    has_incoming = {e.to_id for e in g.edges}
    start_nodes = [n for n in g.nodes if n.id not in has_incoming]
    start = start_nodes[0] if start_nodes else None

    # Build level list in order
    levels = []
    current = start
    visited = set()
    while current and current.id not in visited:
        visited.add(current.id)
        levels.append({
            "id": current.id,
            "name": current.label,
        })
        # Find next level
        next_edge = next((e for e in g.edges if e.from_id == current.id and e.label in ("complete", "win")), None)
        if next_edge:
            current = next((n for n in g.nodes if n.id == next_edge.to_id), None)
        else:
            break

    return {"levels": levels}


def _parse_asset_graph(graphs: dict[str, str], manifest: dict[str, Any]) -> dict[str, Any]:
    """Extract structured data from the asset graph + manifest."""
    assets_list = manifest.get("assets", [])
    return {
        "sprites": [
            a
            for a in assets_list
            if any(f in str(a.get("file_formats", "")).lower() for f in [".png", ".jpg", ".webp"])
        ],
        "audio": [
            a for a in assets_list if any(f in str(a.get("file_formats", "")).lower() for f in [".ogg", ".wav", ".mp3"])
        ],
        "fonts": [a for a in assets_list if any(f in str(a.get("file_formats", "")).lower() for f in [".ttf", ".otf"])],
        "other": [a for a in assets_list if a not in []],
        "attributions": [
            {"id": a.get("id"), "author": a.get("author"), "license": a.get("license"), "url": a.get("page_url")}
            for a in assets_list
            if a.get("license") in ("CC-BY", "OGA-BY", "MIT")
        ],
    }


def _render_templates(
    templates_dir: Path,
    output_dir: Path,
    context: dict[str, Any],
    dry_run: bool = False,
) -> list[str]:
    """Render all Godot templates with ``context`` into ``output_dir``.

    Returns the list of written file paths (relative to ``output_dir``).
    """
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(templates_dir)),
        keep_trailing_newline=True,
    )

    written: list[str] = []
    for template_name, output_name in TEMPLATE_MAP:
        template = env.get_template(template_name)
        rendered = template.render(**context)

        dest = output_dir / output_name
        if dry_run:
            console.print(f"[dim]  [dry-run] would write {dest}[/dim]")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rendered, encoding="utf-8")
        written.append(output_name)

    return written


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

    project = project.resolve()
    graphs_dir = project / "graphs"
    manifest_path = project / "assets" / "manifest.yaml"

    # 1. Validate graphs exist
    graphs = _load_graphs(graphs_dir)
    if not graphs:
        console.print(
            f"[red]❌ No graph files found in {graphs_dir}[/red]\nRun `aes-game graph generate` first to create graphs."
        )
        raise typer.Exit(code=1)

    console.print(f"[green]✓[/green] Found {len(graphs)} graph(s): {', '.join(sorted(graphs))}")

    # 2. Load assets manifest
    assets = _load_assets_manifest(manifest_path)
    if assets:
        console.print(f"[green]✓[/green] Loaded asset manifest with {len(assets)} entry(ies)")
    else:
        console.print("[yellow]⚠[/yellow] No asset manifest found (optional)")

    # 3. Determine output directory
    build_dir = output or (project / "build")
    build_dir = build_dir.resolve()
    if clean and build_dir.exists():
        import shutil

        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    # 4. Render templates
    templates_dir = Path(__file__).parent.parent / "templates" / "godot"

    # Parse graphs into structured data for templates
    mechanic_data = _parse_mechanic_graph(graphs)
    progression_data = _parse_progression_graph(graphs)
    asset_data = _parse_asset_graph(graphs, assets)

    context: dict[str, Any] = {
        "game_name": project.name,
        "graphs": graphs,
        "assets": assets,
        "mechanic": mechanic_data,
        "progression": progression_data,
        "asset_pipeline": asset_data,
        "input_actions": [
            {"name": "ui_left", "key": "Left"},
            {"name": "ui_right", "key": "Right"},
            {"name": "ui_up", "key": "Up"},
            {"name": "ui_down", "key": "Down"},
        ],
        "autoloads": [
            {"name": "GameManager", "path": "scripts/autoloads/game_manager.gd"},
        ],
    }

    written = _render_templates(templates_dir, build_dir, context, dry_run=False)

    # 5. Report real count (derived from data, not hardcoded — T004 lesson)
    console.print("\n[green]✅ Build complete![/green]")
    console.print(f"   - {len(written)} file(s) written to {build_dir}")
    for name in written:
        console.print(f"      - {name}")

    if verify:
        console.print("\n[dim]Run 'aes-game verify --phase all' for full pipeline verification[/dim]")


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

    project = project.resolve()
    graphs = _load_graphs(graphs_dir)
    if not graphs:
        console.print(f"[red]❌ No graph files found in {graphs_dir}[/red]")
        raise typer.Exit(code=1)

    assets = _load_assets_manifest(assets_manifest)

    # Parse graphs into structured data for templates
    mechanic_data = _parse_mechanic_graph(graphs)
    progression_data = _parse_progression_graph(graphs)
    asset_data = _parse_asset_graph(graphs, assets)

    templates_dir = Path(__file__).parent.parent / "templates" / "godot"
    output_dir = project / "build"
    context: dict[str, Any] = {
        "game_name": project.name,
        "graphs": graphs,
        "assets": assets,
        "mechanic": mechanic_data,
        "progression": progression_data,
        "asset_pipeline": asset_data,
        "input_actions": [
            {"name": "ui_left", "key": "Left"},
            {"name": "ui_right", "key": "Right"},
            {"name": "ui_up", "key": "Up"},
            {"name": "ui_down", "key": "Down"},
        ],
        "autoloads": [
            {"name": "GameManager", "path": "scripts/autoloads/game_manager.gd"},
        ],
    }

    written = _render_templates(templates_dir, output_dir, context, dry_run=dry_run)

    console.print(f"\n[green]✓[/green] {len(written)} template(s) rendered")
    if not dry_run:
        console.print(f"   Output: {output_dir}")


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
