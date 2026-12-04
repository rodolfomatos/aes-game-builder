"""aes-game assets command - Asset discovery, download, verification."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(name="assets", help="Discover, download, verify free assets from itch.io")
console = Console()


ALLOWED_LICENSES = ["CC0", "CC-BY", "MIT", "OGA-BY"]
GODOT_FORMATS = [
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".ogg",
    ".wav",
    ".mp3",
    ".tres",
    ".tscn",
    ".glb",
    ".gltf",
    ".ttf",
    ".otf",
]


@app.command()
def discover(
    tags: list[str] = typer.Option(None, "--tags", "-t", help="Search tags (e.g., platformer,pixel-art)"),
    genre: str = typer.Option(None, "--genre", "-g", help="Game genre for tag inference"),
    licenses: list[str] = typer.Option(ALLOWED_LICENSES, "--licenses", "-l", help="Allowed licenses"),
    formats: list[str] = typer.Option(GODOT_FORMATS, "--formats", "-f", help="Allowed file formats"),
    max_results: int = typer.Option(50, "--max", "-m", help="Maximum results"),
    output: Path = typer.Option(Path.cwd() / "assets" / "catalog.db", "--output", "-o", help="Catalog database"),
) -> None:
    """Discover free assets on itch.io matching criteria."""

    console.print(
        Panel(
            f"[bold]Tags:[/bold] {tags or 'inferred from genre'}\n"
            f"[bold]Licenses:[/bold] {', '.join(licenses)}\n"
            f"[bold]Formats:[/bold] {', '.join(formats[:5])}...\n"
            f"[bold]Max results:[/bold] {max_results}\n"
            f"[bold]Output:[/bold] {output}",
            title="[green]aes-game assets discover[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Asset discovery not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Build itch.io search queries from tags/genre")
    console.print("  2. Playwright scrape search results (rate-limited, robots.txt compliant)")
    console.print("  3. Extract metadata: author, license, preview, download URL, tags")
    console.print("  4. Filter by license ∈ allowed, format ∈ Godot-compatible")
    console.print("  5. Store in SQLite catalog (assets/catalog.db)")


@app.command()
def download(
    manifest: Path = typer.Option(Path.cwd() / "assets" / "manifest.yaml", "--manifest", "-m", help="Asset manifest"),
    catalog: Path = typer.Option(Path.cwd() / "assets" / "catalog.db", "--catalog", "-c", help="Catalog database"),
    output_dir: Path = typer.Option(Path.cwd() / "assets", "--output", "-o", help="Output directory"),
    resume: bool = typer.Option(True, "--resume/--no-resume", help="Resume partial downloads"),
) -> None:
    """Download assets from manifest into organized directories."""

    console.print(
        Panel(
            f"[bold]Manifest:[/bold] {manifest}\n[bold]Catalog:[/bold] {catalog}\n[bold]Output:[/bold] {output_dir}",
            title="[green]aes-game assets download[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Asset download not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Read manifest with asset IDs and download URLs")
    console.print("  2. Download each asset (resumable, with progress)")
    console.print("  3. Organize into: sprites/, audio/, fonts/, etc.")
    console.print("  4. Update catalog with local file paths")
    console.print("  5. Generate attribution manifest for CC-BY assets")


@app.command()
def verify(
    manifest: Path = typer.Option(Path.cwd() / "assets" / "manifest.yaml", "--manifest", "-m", help="Asset manifest"),
    strict: bool = typer.Option(True, "--strict/--lenient", help="Fail on any license issue"),
) -> None:
    """Verify all assets in manifest have compliant licenses."""

    console.print(
        Panel(
            f"[bold]Manifest:[/bold] {manifest}\n[bold]Strict:[/bold] {strict}",
            title="[green]aes-game assets verify[/green]",
            border_style="green",
        )
    )

    console.print("[yellow]⚠ Asset verification not yet implemented[/yellow]")
    console.print("This will:")
    console.print("  1. Read manifest.yaml")
    console.print("  2. Check each asset license ∈ {CC0, CC-BY, MIT, OGA-BY}")
    console.print("  3. Verify attribution info present for CC-BY")
    console.print("  4. BLOCKER if non-compliant asset found (strict mode)")


@app.command()
def list_licenses() -> None:
    """List allowed licenses and their requirements."""
    table = Table(title="Allowed Asset Licenses")
    table.add_column("License", style="cyan")
    table.add_column("Commercial Use", style="green")
    table.add_column("Modification", style="green")
    table.add_column("Attribution Required", style="yellow")
    table.add_column("Notes", style="white")

    table.add_row("CC0", "✅", "✅", "❌", "Public domain - no restrictions")
    table.add_row("CC-BY", "✅", "✅", "✅", "Must credit author")
    table.add_row("MIT", "✅", "✅", "✅", "Include license copy")
    table.add_row("OGA-BY", "✅", "✅", "✅", "OpenGameArt variant of CC-BY")

    console.print(table)
