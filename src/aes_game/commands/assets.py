"""aes-game assets command - Asset discovery, download, verification."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.config import get_allowed_licenses, get_asset_sources
from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.fontsquirrel import (
    download_fontsquirrel_font_sync,
    search_fontsquirrel_sync,
)
from aes_game.scraping.freesound import (
    download_freesound_asset_sync,
    search_freesound_sync,
)
from aes_game.scraping.google_fonts import (
    download_google_font_family_sync,
    search_google_fonts_sync,
)
from aes_game.scraping.itch import (
    AssetMetadata,
    download_itch_asset_sync,
    search_itch_assets_sync,
)
from aes_game.scraping.license import (
    LicenseType,
    validate_license,
)
from aes_game.scraping.opengameart import (
    download_opengameart_asset_sync,
    search_opengameart_sync,
)
from aes_game.scraping.sketchfab import (
    download_sketchfab_asset_sync,
    search_sketchfab_sync,
)

app = typer.Typer(name="assets", help="Discover, download, verify free assets from multiple sources")
console = Console()


def _get_allowed_licenses() -> list[str]:
    return get_allowed_licenses()


def _get_allowed_license_types() -> set[LicenseType]:
    return {LicenseType(lic.upper()) for lic in _get_allowed_licenses()}


def _get_asset_sources() -> list[str]:
    return get_asset_sources()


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
    "models": [".glb", ".gltf"],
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
    # Determine source from page_url
    page_url = str(asset.page_url)
    source = "unknown"
    if "itch.io" in page_url:
        source = "itch.io"
    elif "fonts.google.com" in page_url or "fonts.gstatic.com" in page_url:
        source = "google-fonts"
    elif "kenney.nl" in page_url:
        source = "kenney.nl"
    elif "opengameart.org" in page_url:
        source = "opengameart.org"
    elif "fontsquirrel.com" in page_url:
        source = "fontsquirrel.com"
    elif "freesound.org" in page_url:
        source = "freesound.org"
    elif "sketchfab.com" in page_url:
        source = "sketchfab.com"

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
        "source": source,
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
    licenses: list[str] = typer.Option(_get_allowed_licenses(), "--licenses", "-l", help="Allowed licenses"),
    formats: list[str] = typer.Option(GODOT_FORMATS, "--formats", "-f", help="Allowed file formats"),
    max_results: int = typer.Option(50, "--max", "-m", help="Maximum results per source"),
    output: Path = typer.Option(Path.cwd() / "assets" / "catalog.db", "--output", "-o", help="Catalog database"),
    source: str = typer.Option(
        "itch", "--source", "-s", help="Asset source: itch, google-fonts, fontsquirrel, freesound, opengameart, all"
    ),
) -> None:
    """Discover free assets from various sources matching criteria."""

    available_sources = _get_asset_sources()
    sources = [source] if source != "all" else available_sources

    console.print(
        Panel(
            f"[bold]Tags:[/bold] {tags or 'inferred from genre'}\n"
            f"[bold]Licenses:[/bold] {', '.join(licenses)}\n"
            f"[bold]Formats:[/bold] {', '.join(formats[:5])}...\n"
            f"[bold]Max results:[/bold] {max_results} per source\n"
            f"[bold]Sources:[/bold] {', '.join(sources)}\n"
            f"[bold]Output:[/bold] {output}",
            title="[green]aes-game assets discover[/green]",
            border_style="green",
        )
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    catalog = AssetCatalog(output)

    all_compliant: list[AssetMetadata] = []
    all_rejected: list[AssetMetadata] = []

    for src in sources:
        if src == "itch":
            raw_assets = search_itch_assets_sync(
                tags=tags,
                genre=genre,
                licenses=None,
                max_results=max_results,
            )
        elif src == "google-fonts":
            try:
                raw_assets = search_google_fonts_sync(
                    query=tags[0] if tags else None,
                    category=genre,
                    max_results=max_results,
                )
            except ValueError as e:
                console.print(f"[yellow]⚠ Google Fonts skipped: {e}[/yellow]")
                raw_assets = []
        elif src == "opengameart":
            try:
                raw_assets = search_opengameart_sync(
                    tags=tags,
                    max_results=max_results,
                )
            except Exception as e:
                console.print(f"[yellow]⚠ OpenGameArt skipped: {e}[/yellow]")
                raw_assets = []
        elif src == "fontsquirrel":
            try:
                raw_assets = search_fontsquirrel_sync(
                    tags=tags,
                    max_results=max_results,
                )
            except Exception as e:
                console.print(f"[yellow]⚠ Font Squirrel skipped: {e}[/yellow]")
                raw_assets = []
        elif src == "freesound":
            try:
                raw_assets = search_freesound_sync(
                    tags=tags,
                    max_results=max_results,
                )
            except Exception as e:
                console.print(f"[yellow]⚠ Freesound skipped: {e}[/yellow]")
                raw_assets = []
        elif src == "sketchfab":
            try:
                raw_assets = search_sketchfab_sync(
                    tags=tags,
                    max_results=max_results,
                )
            except Exception as e:
                console.print(f"[yellow]⚠ Sketchfab skipped: {e}[/yellow]")
                raw_assets = []
        else:
            console.print(f"[yellow]⚠ Unknown source: {src}[/yellow]")
            continue

        # Filter by allowed licenses
        allowed = {lic.upper() for lic in licenses}
        compliant: list[AssetMetadata] = []
        rejected: list[AssetMetadata] = []
        for asset in raw_assets:
            result = validate_license(asset.license)
            if result.allowed and asset.license.upper() in allowed:
                compliant.append(asset)
            else:
                rejected.append(asset)

        console.print(f"  [cyan]{src}[/cyan]: {len(compliant)} compliant, {len(rejected)} rejected")

        for asset in compliant:
            try:
                catalog.add_asset(asset)
            except Exception as exc:
                console.print(f"[red]❌ Failed to store {asset.id}: {exc}[/red]")

        all_compliant.extend(compliant)
        all_rejected.extend(rejected)

    # Write the manifest consumed by `assets download` and `assets verify`.
    manifest_path = _manifest_path_for(output)
    manifest_data = {
        "schema": "aes/assets-v1",
        "source": "+".join(sources),
        "generated_at": datetime.now(UTC).isoformat(),
        "assets": [_asset_to_manifest_entry(asset) for asset in all_compliant],
    }
    manifest_path.write_text(
        yaml.safe_dump(manifest_data, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    console.print("\n[green]✓ Discovery complete![/green]")
    console.print(f"   - {len(all_compliant)} total license-compliant (stored in catalog)")
    console.print(f"   - {len(all_rejected)} total rejected (license not allowed)")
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

        # 2) Google Fonts → download family via API
        elif entry.get("source") == "google-fonts" or entry.get("source", "").startswith("google-fonts"):
            try:
                saved_paths = download_google_font_family_sync(
                    # Create minimal AssetMetadata for download
                    AssetMetadata(
                        id=asset_id,
                        title=entry.get("title", ""),
                        author=entry.get("author", ""),
                        author_url=entry.get("author_url", ""),
                        description=entry.get("description", ""),
                        license=entry.get("license", ""),
                        tags=entry.get("tags", []),
                        preview_images=[],
                        download_url=None,
                        page_url=entry.get("page_url", ""),
                        file_formats=entry.get("file_formats", []),
                        file_size=entry.get("file_size"),
                        updated=entry.get("updated"),
                    ),
                    output_dir / "fonts",
                    variants=None,  # download all variants
                )
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(f"[yellow]⚠ {asset_id}: no font files downloaded[/yellow]")
                failed += 1
                continue

        # 3) Font Squirrel → direct HTTP download (fonts)
        elif entry.get("source") == "fontsquirrel.com" or entry.get("source", "").startswith("fontsquirrel"):
            try:
                saved_paths = download_fontsquirrel_font_sync(
                    AssetMetadata(
                        id=asset_id,
                        title=entry.get("title", ""),
                        author=entry.get("author", ""),
                        author_url=entry.get("author_url", ""),
                        description=entry.get("description", ""),
                        license=entry.get("license", ""),
                        tags=entry.get("tags", []),
                        preview_images=[],
                        download_url=None,
                        page_url=entry.get("page_url", ""),
                        file_formats=entry.get("file_formats", []),
                        file_size=entry.get("file_size"),
                        updated=entry.get("updated"),
                    ),
                    output_dir / "fonts",
                    resume=resume,
                )
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(f"[yellow]⚠ {asset_id}: no font files downloaded[/yellow]")
                failed += 1
                continue

        # 4) Sketchfab → direct HTTP download (3D models)
        elif entry.get("source") == "sketchfab.com" or entry.get("source", "").startswith("sketchfab"):
            try:
                saved_paths = download_sketchfab_asset_sync(
                    AssetMetadata(
                        id=asset_id,
                        title=entry.get("title", ""),
                        author=entry.get("author", ""),
                        author_url=entry.get("author_url", ""),
                        description=entry.get("description", ""),
                        license=entry.get("license", ""),
                        tags=entry.get("tags", []),
                        preview_images=[],
                        download_url=None,
                        page_url=entry.get("page_url", ""),
                        file_formats=entry.get("file_formats", []),
                        file_size=entry.get("file_size"),
                        updated=entry.get("updated"),
                    ),
                    output_dir / "models",
                    resume=resume,
                )
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(f"[yellow]⚠ {asset_id}: no model files downloaded[/yellow]")
                failed += 1
                continue

        # 5) Freesound → direct HTTP download (audio)
        elif entry.get("source") == "freesound.org" or entry.get("source", "").startswith("freesound"):
            try:
                saved_paths = download_freesound_asset_sync(
                    AssetMetadata(
                        id=asset_id,
                        title=entry.get("title", ""),
                        author=entry.get("author", ""),
                        author_url=entry.get("author_url", ""),
                        description=entry.get("description", ""),
                        license=entry.get("license", ""),
                        tags=entry.get("tags", []),
                        preview_images=[],
                        download_url=None,
                        page_url=entry.get("page_url", ""),
                        file_formats=entry.get("file_formats", []),
                        file_size=entry.get("file_size"),
                        updated=entry.get("updated"),
                    ),
                    output_dir / "audio",
                    resume=resume,
                )
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(f"[yellow]⚠ {asset_id}: no audio files downloaded[/yellow]")
                failed += 1
                continue

        # 4) OpenGameArt → direct HTTP download
        elif entry.get("source") == "opengameart.org" or entry.get("source", "").startswith("opengameart"):
            try:
                saved_paths = download_opengameart_asset_sync(
                    AssetMetadata(
                        id=asset_id,
                        title=entry.get("title", ""),
                        author=entry.get("author", ""),
                        author_url=entry.get("author_url", ""),
                        description=entry.get("description", ""),
                        license=entry.get("license", ""),
                        tags=entry.get("tags", []),
                        preview_images=[],
                        download_url=None,
                        page_url=entry.get("page_url", ""),
                        file_formats=entry.get("file_formats", []),
                        file_size=entry.get("file_size"),
                        updated=entry.get("updated"),
                    ),
                    output_dir / "packages",
                    resume=resume,
                )
            except Exception as exc:  # pragma: no cover - network failure
                console.print(f"[red]  ✗ {asset_id}: {exc}[/red]")
                failed += 1
                continue

            if not saved_paths:
                console.print(f"[yellow]⚠ {asset_id}: no files downloaded[/yellow]")
                failed += 1
                continue

        # 4) No direct URL → drive the real itch.io browser download flow.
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
        result = validate_license(license_str, allowed=_get_allowed_license_types())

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
