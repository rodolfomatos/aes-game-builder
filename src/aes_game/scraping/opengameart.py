"""OpenGameArt source — HTML scraper with direct downloads."""

import asyncio
import re
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import httpx
from pydantic import HttpUrl

from aes_game.scraping.itch import AssetMetadata


class OpenGameArtSource:
    """HTML scraper for OpenGameArt.org."""

    BASE_URL = "https://opengameart.org"
    SEARCH_URL = "https://opengameart.org/art-search-advanced"
    ART_LIST_URL = "https://opengameart.org/art-search-advanced"

    # Rate limiting
    MIN_DELAY = 1.0
    MAX_CONCURRENT = 3

    def __init__(self, delay: float = 1.0) -> None:
        self.delay = max(delay, self.MIN_DELAY)
        self._last_request = 0.0

    async def _rate_limit(self) -> None:
        now = asyncio.get_event_loop().time()
        elapsed = now - self._last_request
        if elapsed < self.delay:
            await asyncio.sleep(self.delay - elapsed)
        self._last_request = asyncio.get_event_loop().time()

    async def _fetch_page(self, url: str) -> str:
        """Fetch page content with rate limiting."""
        await self._rate_limit()
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.text

    async def search_assets(
        self,
        tags: list[str] | None = None,
        max_results: int = 50,
    ) -> list[AssetMetadata]:
        """Search OpenGameArt for assets.

        Uses the advanced search form with keys parameter.
        """
        # Build search query
        query = " ".join(tags) if tags else ""
        search_url = f"{self.SEARCH_URL}?keys={query}&field_art_type_tid%5B%5D=All&sort_by=count&sort_order=DESC"

        # Fetch listing page
        html = await self._fetch_page(search_url)

        # Extract asset links from listing
        asset_links = self._extract_asset_links(html)
        assets: list[AssetMetadata] = []

        for link in asset_links[:max_results]:
            await self._rate_limit()
            try:
                asset = await self._scrape_asset_page(link)
                if asset:
                    assets.append(asset)
            except Exception:
                continue

        return assets

    def _extract_asset_links(self, html: str) -> list[str]:
        """Extract asset page URLs from listing HTML."""
        # Pattern: /content/<slug>
        pattern = r'href=["\'](/content/[^"\'>]+)["\']'
        matches = re.findall(pattern, html)
        # Deduplicate and filter out comment links (#comment-)
        links = []
        seen = set()
        for match in matches:
            clean = match.split("#")[0]
            if clean not in seen and not clean.endswith("/comment-"):
                seen.add(clean)
                links.append(urljoin(self.BASE_URL, clean))
        return links

    async def _scrape_asset_page(self, page_url: str) -> AssetMetadata | None:
        """Scrape a single asset page for metadata."""
        html = await self._fetch_page(page_url)

        # Extract title
        title_match = re.search(r'<h1[^>]*class=["\']title["\'][^>]*>([^<]+)</h1>', html)
        title = title_match.group(1).strip() if title_match else "Unknown"

        # Extract author
        author_match = re.search(r'<div[^>]*class=["\']submitted["\'][^>]*>.*?<a[^>]*>([^<]+)</a>', html, re.DOTALL)
        author = author_match.group(1).strip() if author_match else "Unknown"
        author_url_match = re.search(r'<a[^>]*href=["\'](/users/[^"\']+)["\'][^>]*>' + re.escape(author), html)
        author_url = urljoin(self.BASE_URL, author_url_match.group(1)) if author_url_match else ""

        # Extract license
        license_str = self._extract_license(html)

        # Extract download URL
        download_url = self._extract_download_url(html)

        # Extract tags
        tags = self._extract_tags(html)

        # Extract preview image
        preview_match = re.search(r'<img[^>]*src=["\']([^"\']*\.(?:png|jpg|jpeg|gif|webp))["\']', html)
        preview_url = urljoin(self.BASE_URL, preview_match.group(1)) if preview_match else None

        # Extract description
        desc_match = re.search(
            r'<div[^>]*class=["\']field-type-text-with-summary["\'][^>]*>.*?<div[^>]*class=["\']field-item["\'][^>]*>(.*?)</div>',
            html,
            re.DOTALL,
        )
        description = desc_match.group(1).strip()[:500] if desc_match else ""

        # Generate ID
        import hashlib

        asset_id = hashlib.md5(page_url.encode()).hexdigest()[:12]

        # Determine file formats from download URL
        file_formats = []
        if download_url:
            if download_url.endswith(".zip"):
                file_formats.append(".zip")
            elif download_url.endswith(".tar.gz") or download_url.endswith(".tgz"):
                file_formats.append(".tar.gz")
            elif download_url.endswith(".png"):
                file_formats.append(".png")
            elif download_url.endswith(".ogg"):
                file_formats.append(".ogg")
            elif download_url.endswith(".wav"):
                file_formats.append(".wav")

        return AssetMetadata(
            id=asset_id,
            title=title,
            author=author,
            author_url=author_url,
            description=description,
            license=license_str,
            tags=tags,
            preview_images=[HttpUrl(preview_url)] if preview_url else [],
            download_url=HttpUrl(download_url) if download_url else None,
            page_url=HttpUrl(page_url),
            file_formats=file_formats,
            file_size=None,
            updated=None,
        )

    def _extract_license(self, html: str) -> str:
        """Extract license from asset page."""
        # Look for license field
        license_section = re.search(r"License\(s\):.*?(?=<div|<h2|<h3|$)", html, re.DOTALL | re.IGNORECASE)
        if license_section:
            text = license_section.group(0)
            # Normalize common licenses
            text_lower = text.lower()
            if "cc0" in text_lower or "public domain" in text_lower:
                return "CC0"
            if "cc-by-sa" in text_lower or "sharealike" in text_lower:
                return "CC-BY-SA"
            if "cc-by" in text_lower or "attribution" in text_lower:
                return "CC-BY"
            if "gpl" in text_lower:
                return "GPL"
            if "mit" in text_lower:
                return "MIT"
            if "oga-by" in text_lower or "open game art" in text_lower:
                return "OGA-BY"
        return "Unknown"

    def _extract_download_url(self, html: str) -> str | None:
        """Extract direct download URL."""
        # Pattern: sites/default/files/...zip
        match = re.search(r'href=["\']([^"\']*sites/default/files/[^"\']+\.zip)["\']', html)
        if match:
            return urljoin(self.BASE_URL, match.group(1))
        # Also check for other archive types
        match = re.search(r'href=["\']([^"\']*sites/default/files/[^"\']+\.(?:tar\.gz|tgz|rar))["\']', html)
        if match:
            return urljoin(self.BASE_URL, match.group(1))
        return None

    def _extract_tags(self, html: str) -> list[str]:
        """Extract tags from asset page."""
        tags = []
        # Tags are in field-name-field-tags
        tag_section = re.search(r"field-name-field-tags.*?(?=<div|<h2|<h3|$)", html, re.DOTALL)
        if tag_section:
            tag_matches = re.findall(r'<a[^>]*href=["\'](/tag/[^"\']+)["\'][^>]*>([^<]+)</a>', tag_section.group(0))
            tags = [match[1].strip() for match in tag_matches if match[1].strip()]
        return tags

    async def download_asset(
        self,
        asset: AssetMetadata,
        dest_dir: Path,
        resume: bool = True,
    ) -> list[Path]:
        """Download asset file directly via HTTP."""
        if not asset.download_url:
            return []

        dest_dir.mkdir(parents=True, exist_ok=True)
        url = str(asset.download_url)
        filename = Path(url).name.split("?")[0]
        if not filename:
            filename = f"{asset.id}{Path(url).suffix or '.zip'}"

        filepath = dest_dir / filename
        if resume and filepath.exists() and filepath.stat().st_size > 0:
            return [filepath]

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            filepath.write_bytes(resp.content)

        return [filepath]


async def search_opengameart(
    tags: list[str] | None = None,
    max_results: int = 50,
) -> list[AssetMetadata]:
    """Search OpenGameArt assets."""
    source = OpenGameArtSource()
    return await source.search_assets(tags=tags, max_results=max_results)


def search_opengameart_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    return asyncio.run(search_opengameart(*args, **kwargs))


async def download_opengameart_asset(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
) -> list[Path]:
    source = OpenGameArtSource()
    return await source.download_asset(asset, dest_dir, resume)


def download_opengameart_asset_sync(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
) -> list[Path]:
    return asyncio.run(download_opengameart_asset(asset, dest_dir, resume))
