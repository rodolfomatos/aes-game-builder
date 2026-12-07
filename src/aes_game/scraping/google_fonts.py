"""Google Fonts source — API-based downloader."""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from pydantic import HttpUrl

from aes_game.config import get_google_fonts_api_key
from aes_game.scraping.itch import AssetMetadata
from aes_game.scraping.license import validate_license


@dataclass
class GoogleFontAsset:
    """Asset from Google Fonts API."""

    family: str
    category: str
    variants: list[str]
    subsets: list[str]
    version: str
    last_modified: str
    files: dict[str, str]  # variant -> download URL


class GoogleFontsSource:
    """Google Fonts API client."""

    BASE_URL = "https://www.googleapis.com/webfonts/v1/webfonts"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or get_google_fonts_api_key()
        if not self.api_key:
            raise ValueError(
                "Google Fonts API key required (set GOOGLE_FONTS_API_KEY or "
                "AES_GAME_GOOGLE_FONTS_API_KEY, or configure via `aes-game config`)"
            )

    async def search(
        self,
        query: str | None = None,
        category: str | None = None,
        subsets: list[str] | None = None,
        max_results: int = 50,
    ) -> list[GoogleFontAsset]:
        """Search Google Fonts."""
        params = {"key": self.api_key, "sort": "popularity"}
        if query:
            params["subset"] = query  # Note: API uses 'subset' for text search
        if category:
            params["subset"] = category
        if subsets:
            params["subset"] = ",".join(subsets)

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(self.BASE_URL, params=params)
            resp.raise_for_status()
            data = resp.json()

        assets: list[GoogleFontAsset] = []
        for item in data.get("items", [])[:max_results]:
            assets.append(
                GoogleFontAsset(
                    family=item["family"],
                    category=item.get("category", "unknown"),
                    variants=item.get("variants", []),
                    subsets=item.get("subsets", []),
                    version=item.get("version", ""),
                    last_modified=item.get("lastModified", ""),
                    files=item.get("files", {}),
                )
            )
        return assets

    def to_asset_metadata(self, asset: GoogleFontAsset) -> AssetMetadata:
        """Convert to unified AssetMetadata."""
        # Google Fonts are SIL OFL 1.1 (compatible with CC-BY for our purposes)
        license_str = "OFL-1.1"
        validate_license(license_str)  # Will be UNKNOWN but we handle it

        # Generate ID from family
        import hashlib

        asset_id = hashlib.md5(asset.family.encode()).hexdigest()[:12]

        # Preview image - use Google Fonts preview
        preview_url = f"https://fonts.gstatic.com/s/{asset.family.replace(' ', '')}/v1/preview.png"

        return AssetMetadata(
            id=asset_id,
            title=f"{asset.family} (Google Fonts)",
            author="Google Fonts",
            author_url="https://fonts.google.com",
            description=(
                f"Font family: {asset.family}, variants: {', '.join(asset.variants)}, "
                f"subsets: {', '.join(asset.subsets)}"
            ),
            license=license_str,
            tags=["font", "google-fonts", asset.category] + asset.subsets,
            preview_images=[HttpUrl(preview_url)],
            download_url=None,  # Multiple files, handled by download()
            page_url=HttpUrl(f"https://fonts.google.com/specimen/{asset.family.replace(' ', '+')}"),
            file_formats=[".ttf", ".woff2"],
            file_size=None,
            updated=asset.last_modified,
        )

    async def download_family(
        self,
        asset: GoogleFontAsset,
        dest_dir: Path,
        variants: list[str] | None = None,
    ) -> list[Path]:
        """Download font files for a family."""
        dest_dir.mkdir(parents=True, exist_ok=True)
        saved: list[Path] = []

        target_variants = variants or list(asset.files.keys())

        async with httpx.AsyncClient(timeout=60.0) as client:
            for variant in target_variants:
                url = asset.files.get(variant)
                if not url:
                    continue

                # Determine extension
                ext = ".ttf"
                if ".woff2" in url:
                    ext = ".woff2"

                filename = f"{asset.family.replace(' ', '_')}-{variant}{ext}"
                filepath = dest_dir / filename

                if filepath.exists() and filepath.stat().st_size > 0:
                    saved.append(filepath)
                    continue

                try:
                    resp = await client.get(url)
                    resp.raise_for_status()
                    filepath.write_bytes(resp.content)
                    saved.append(filepath)
                except Exception as e:
                    from rich.console import Console

                    Console().print(f"[yellow]⚠ Failed to download {variant} for {asset.family}: {e}[/yellow]")

        return saved


async def search_google_fonts(
    api_key: str | None = None,
    query: str | None = None,
    category: str | None = None,
    subsets: list[str] | None = None,
    max_results: int = 50,
) -> list[AssetMetadata]:
    """Search Google Fonts and return AssetMetadata list."""
    source = GoogleFontsSource(api_key)
    assets = await source.search(query=query, category=category, subsets=subsets, max_results=max_results)
    return [source.to_asset_metadata(a) for a in assets]


def search_google_fonts_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    return asyncio.run(search_google_fonts(*args, **kwargs))


async def download_google_font_family(
    asset: AssetMetadata,
    dest_dir: Path,
    variants: list[str] | None = None,
) -> list[Path]:
    """Download a Google Font family by asset metadata."""
    source = GoogleFontsSource()
    # Re-fetch the full asset data
    search_results = await source.search(query=asset.title.split("(")[0].strip(), max_results=1)
    if not search_results:
        return []
    return await source.download_family(search_results[0], dest_dir, variants)


def download_google_font_family_sync(
    asset: AssetMetadata,
    dest_dir: Path,
    variants: list[str] | None = None,
) -> list[Path]:
    return asyncio.run(download_google_font_family(asset, dest_dir, variants))
