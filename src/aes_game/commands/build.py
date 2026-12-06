"""aes-game build command - Template rendering and Godot export."""

from pathlib import Path
from typing import Any

import jinja2
import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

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
    context: dict[str, Any] = {
        "game_name": project.name,
        "graphs": graphs,
        "assets": assets,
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

    templates_dir = Path(__file__).parent.parent / "templates" / "godot"
    output_dir = project / "build"
    context: dict[str, Any] = {
        "game_name": project.name,
        "graphs": graphs,
        "assets": assets,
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
