"""aes-game assets command - Asset discovery, download, verification."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.itch import (
    AssetMetadata,
    download_itch_asset_sync,
    search_itch_assets_sync,
)
from aes_game.scraping.license import (
    LicenseType,
    validate_license,
)

app = typer.Typer(name="assets", help="Discover, download, verify free assets from itch.io")
console = Console()


ALLOWED_LICENSES = ["CC0", "CC-BY", "MIT", "OGA-BY"]
_ALLOWED_LICENSE_TYPES: set[LicenseType] = {LicenseType(lic.upper()) for lic in ALLOWED_LICENSES}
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

ASSET_SUBDIRS = {
    "sprites": [".png", ".jpg", ".jpeg", ".webp"],
    "audio": [".ogg", ".wav", ".mp3"],
    "fonts": [".ttf", ".otf"],
}


def _subdir_for_format(file_format: str) -> str:
    """Return the asset subdirectory for a given file format."""
    ext = file_format.lower()
    for subdir, exts in ASSET_SUBDIRS.items():
        if ext in exts:
            return subdir
    return "other"


def _asset_to_manifest_entry(asset: AssetMetadata) -> dict[str, Any]:
    """Serialise an asset into a manifest entry, preserving attribution."""
    return {
        "id": asset.id,
        "title": asset.title,
        "author": asset.author,
        "author_url": asset.author_url,
        "license": asset.license,
        "page_url": str(asset.page_url),
        "download_url": str(asset.download_url) if asset.download_url else None,
        "tags": list(asset.tags),
        "file_formats": list(asset.file_formats),
        "file_size": asset.file_size,
        "updated": asset.updated,
    }


def _manifest_path_for(catalog_path: Path) -> Path:
    """Manifest lives next to the catalog database."""
    return catalog_path.parent / "manifest.yaml"


def _looks_like_direct_file(url: str) -> bool:
    """Heuristic: direct CDN/file URLs can be fetched without a browser flow."""
    lowered = url.lower()
    if "/purchase" in lowered or "/download" in lowered:
        return False
    if "itch.zone" in lowered:
        return True
    return Path(lowered.split("?", 1)[0]).suffix in {
        ".zip",
        ".rar",
        ".7z",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".ogg",
        ".wav",
        ".mp3",
        ".ttf",
        ".otf",
    }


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

    output.parent.mkdir(parents=True, exist_ok=True)
    catalog = AssetCatalog(output)

    # Discover via itch.io scraper. Ask for all verified candidates (no
    # license filter here) so the report can show found vs. rejected counts.
    raw_assets = search_itch_assets_sync(
        tags=tags,
        genre=genre,
        licenses=None,
        max_results=max_results,
    )

    # Filter by allowed licenses (defence in depth; scraper already filters).
    allowed = {lic.upper() for lic in licenses}
    compliant: list[AssetMetadata] = []
    rejected: list[AssetMetadata] = []
    for asset in raw_assets:
        result = validate_license(asset.license)
        if result.allowed and asset.license.upper() in allowed:
            compliant.append(asset)
        else:
            rejected.append(asset)

    # Store in catalog
    stored = 0
    for asset in compliant:
        try:
            catalog.add_asset(asset)
            stored += 1
        except Exception as exc:  # pragma: no cover - catalog write failure
            console.print(f"[red]❌ Failed to store {asset.id}: {exc}[/red]")

    # Write the manifest consumed by `assets download` and `assets verify`.
    manifest_path = _manifest_path_for(output)
    manifest_data = {
        "schema": "aes/assets-v1",
        "source": "itch.io",
        "generated_at": datetime.now(UTC).isoformat(),
        "assets": [_asset_to_manifest_entry(asset) for asset in compliant],
    }
    manifest_path.write_text(
        yaml.safe_dump(manifest_data, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    console.print("\n[green]✓ Discovery complete![/green]")
    console.print(f"   - {len(raw_assets)} raw asset(s) found")
    console.print(f"   - {len(compliant)} license-compliant (stored in catalog)")
    console.print(f"   - {len(rejected)} rejected (license not allowed)")
    console.print(f"   - Catalog: {output}")
    console.print(f"   - Manifest: {manifest_path}")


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

    if not manifest.exists():
        console.print(f"[red]❌ Manifest not found: {manifest}[/red]")
        raise typer.Exit(code=1)

    with manifest.open(encoding="utf-8") as f:
        manifest_data = yaml.safe_load(f) or {}

    assets = manifest_data.get("assets", [])
    if not assets:
        console.print("[yellow]⚠ No assets in manifest[/yellow]")
        raise typer.Exit(code=0)

    output_dir.mkdir(parents=True, exist_ok=True)

    cat = AssetCatalog(catalog) if catalog.exists() else None

    downloaded = 0
    skipped = 0
    failed = 0
    for entry in assets:
        asset_id = entry.get("id", "")
        download_url = entry.get("download_url") or ""
        page_url = entry.get("page_url") or ""
        file_format = (entry.get("file_format") or "").lower()

        saved_paths: list[Path] = []

        # 1) Direct file/CDN URL → plain HTTP download.
        if download_url and _looks_like_direct_file(download_url):
            import httpx

            suffix = Path(download_url.split("?", 1)[0]).suffix or file_format or ".bin"
            subdir = _subdir_for_format(suffix)
            dest_dir = output_dir / subdir
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = dest_dir / f"{asset_id}{suffix}"

            if resume and dest_path.exists() and dest_path.stat().st_size > 0:
                console.print(f"[dim]  [skip] {asset_id} already exists[/dim]")
                skipped += 1
                continue

            try:
                with httpx.stream("GET", download_url, timeout=30.0) as resp:
                    resp.raise_for_status()
                    with dest_path.open("wb") as f:
                        for chunk in resp.iter_bytes():
                            f.write(chunk)
                saved_paths.append(dest_path)
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

        # 2) No direct URL → drive the real itch.io browser download flow.
        elif page_url:
            try:
                saved_paths = download_itch_asset_sync(
                    page_url,
                    output_dir / "packages",
                    asset_id,
                    resume=resume,
                )
            except Exception as exc:  # pragma: no cover - browser/network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(
                    f"[yellow]⚠ {asset_id}: no downloadable file (paid asset or page layout changed)[/yellow]"
                )
                failed += 1
                continue

        else:
            console.print(f"[yellow]⚠ {asset_id}: no download URL or page URL, skipping[/yellow]")
            skipped += 1
            continue

        downloaded += 1
        console.print(f"[green]  ✓[/green] {asset_id} → {saved_paths[0].relative_to(output_dir)}")

        if cat and saved_paths:
            cat.mark_downloaded(asset_id, saved_paths[0])

    console.print("\n[green]✓ Download complete![/green]")
    console.print(f"   - {downloaded} downloaded")
    console.print(f"   - {skipped} skipped")
    if failed:
        console.print(f"   - {failed} failed")
    console.print(f"   - Output: {output_dir}")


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

    if not manifest.exists():
        console.print(f"[yellow]⚠ Manifest not found: {manifest}[/yellow]")
        console.print("[dim]No assets to verify[/dim]")
        raise typer.Exit(code=0)

    with manifest.open(encoding="utf-8") as f:
        manifest_data = yaml.safe_load(f) or {}

    assets = manifest_data.get("assets", [])
    if not assets:
        console.print("[yellow]⚠ No assets in manifest[/yellow]")
        raise typer.Exit(code=0)

    compliant = 0
    non_compliant = 0
    missing_attribution = 0

    for entry in assets:
        asset_id = entry.get("id", "unknown")
        license_str = entry.get("license", "Unknown")
        result = validate_license(license_str, allowed=_ALLOWED_LICENSE_TYPES)

        if result.allowed:
            compliant += 1
            console.print(f"[green]  ✓[/green] {asset_id}: {license_str}")
        else:
            non_compliant += 1
            console.print(f"[red]  ✗[/red] {asset_id}: {license_str} (not allowed)")
            if license_type_needs_attribution(license_str):
                missing_attribution += 1

    console.print("\n[green]✓ Verification complete![/green]")
    console.print(f"   - {compliant} compliant")
    console.print(f"   - {non_compliant} non-compliant")

    if non_compliant > 0 and strict:
        console.print("[red]❌ BLOCKER: Non-compliant assets found (strict mode)[/red]")
        raise typer.Exit(code=1)
    elif non_compliant > 0:
        console.print("[yellow]⚠ Non-compliant assets found (lenient mode)[/yellow]")


def license_type_needs_attribution(license_str: str) -> bool:
    """Return True if a license string requires attribution."""
    return license_str.upper() in {"CC-BY", "OGA-BY", "MIT"}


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
