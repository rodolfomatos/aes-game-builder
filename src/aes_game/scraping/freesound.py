"""Freesound source — API client with OAuth token."""

import asyncio
from pathlib import Path
from typing import Any

import httpx
from pydantic import HttpUrl

from aes_game.config import get_freesound_token
from aes_game.scraping.itch import AssetMetadata


class FreesoundSource:
    """Freesound API v2 client."""

    BASE_URL = "https://freesound.org/apiv2"

    # Rate limiting
    MIN_DELAY = 1.0
    MAX_CONCURRENT = 3

    def __init__(self, token: str | None = None, delay: float = 1.0) -> None:
        self.token = token or get_freesound_token()
        self.delay = max(delay, self.MIN_DELAY)
        self._last_request = 0.0

    def is_available(self) -> bool:
        """Check if API token is configured."""
        return bool(self.token)

    async def _rate_limit(self) -> None:
        now = asyncio.get_event_loop().time()
        elapsed = now - self._last_request
        if elapsed < self.delay:
            await asyncio.sleep(self.delay - elapsed)
        self._last_request = asyncio.get_event_loop().time()

    def _auth_headers(self) -> dict[str, str]:
        """Return authentication headers."""
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}

    async def search_assets(
        self,
        tags: list[str] | None = None,
        max_results: int = 50,
    ) -> list[AssetMetadata]:
        """Search Freesound for audio assets."""
        if not self.token:
            raise ValueError("Freesound API token required (set FREESOUND_TOKEN)")

        query = " ".join(tags) if tags else ""
        params = {
            "query": query,
            "filter": 'license:"CC0" OR license:"CC-BY"',  # Only commercial-friendly
            "fields": "id,name,license,previews,download,username,url,tags,description",
            "page_size": min(max_results, 150),
        }

        assets: list[AssetMetadata] = []
        page = 1

        async with httpx.AsyncClient(timeout=30.0, headers=self._auth_headers()) as client:
            while len(assets) < max_results:
                params["page"] = page
                await self._rate_limit()

                resp = await client.get(f"{self.BASE_URL}/search/text/", params=params)  # type: ignore[arg-type]
                if resp.status_code == 401:
                    raise ValueError("Invalid or expired Freesound token")
                if resp.status_code == 429:
                    await asyncio.sleep(5)
                    continue
                resp.raise_for_status()

                data = resp.json()
                results = data.get("results", [])
                if not results:
                    break

                for item in results:
                    if len(assets) >= max_results:
                        break
                    asset = self._item_to_metadata(item)
                    if asset:
                        assets.append(asset)

                page_size = params.get("page_size", 150)
                if isinstance(page_size, int) and len(results) < page_size:
                    break
                page += 1

        return assets

    def _item_to_metadata(self, item: dict[str, Any]) -> AssetMetadata | None:
        """Convert Freesound API item to AssetMetadata."""
        try:
            # License mapping
            license_map = {
                "CC0": "CC0",
                "CC-BY": "CC-BY",
                "CC-BY-NC": "CC-BY-NC",
                "CC-BY-SA": "CC-BY-SA",
                "CC-BY-ND": "CC-BY-ND",
            }
            license_str = license_map.get(item.get("license", ""), "Unknown")

            # Download URL - use highest quality preview available
            previews = item.get("previews", {})
            download_url = None
            for key in ["preview-hq-ogg", "preview-hq-mp3", "preview-lq-ogg", "preview-lq-mp3"]:
                if key in previews:
                    download_url = previews[key]
                    break

            # Tags
            tags = item.get("tags", "").split() if item.get("tags") else []

            # Author
            author = item.get("username", "Unknown")
            author_url = f"https://freesound.org/people/{author}/" if author != "Unknown" else ""

            import hashlib

            asset_id = hashlib.md5(str(item.get("id", "")).encode()).hexdigest()[:12]

            return AssetMetadata(
                id=asset_id,
                title=item.get("name", "Unknown"),
                author=author,
                author_url=author_url,
                description=item.get("description", "")[:500] if item.get("description") else "",
                license=license_str,
                tags=tags,
                preview_images=[],  # Audio only
                download_url=HttpUrl(download_url) if download_url else None,
                page_url=HttpUrl(item.get("url", f"https://freesound.org/s/{item.get('id')}/")),
                file_formats=[".ogg", ".mp3", ".wav"],
                file_size=None,
                updated=None,
            )
        except Exception:
            return None

    async def download_asset(
        self,
        asset: AssetMetadata,
        dest_dir: Path,
        resume: bool = True,
    ) -> list[Path]:
        """Download audio file directly via HTTP."""
        if not asset.download_url or not self.token:
            return []

        dest_dir.mkdir(parents=True, exist_ok=True)
        url = str(asset.download_url)
        ext = Path(url).suffix.split("?")[0] or ".ogg"
        filename = f"{asset.id}{ext}"
        filepath = dest_dir / filename

        if resume and filepath.exists() and filepath.stat().st_size > 0:
            return [filepath]

        headers = self._auth_headers()
        async with httpx.AsyncClient(timeout=120.0, headers=headers) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            filepath.write_bytes(resp.content)

        return [filepath]


async def search_freesound(
    tags: list[str] | None = None,
    max_results: int = 50,
    token: str | None = None,
) -> list[AssetMetadata]:
    """Search Freesound for audio assets."""
    source = FreesoundSource(token=token)
    if not source.is_available():
        raise ValueError("Freesound API token required (set FREESOUND_TOKEN)")
    return await source.search_assets(tags=tags, max_results=max_results)


def search_freesound_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    return asyncio.run(search_freesound(*args, **kwargs))


async def download_freesound_asset(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
    token: str | None = None,
) -> list[Path]:
    source = FreesoundSource(token=token)
    if not source.is_available():
        return []
    return await source.download_asset(asset, dest_dir, resume)


def download_freesound_asset_sync(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
    token: str | None = None,
) -> list[Path]:
    return asyncio.run(download_freesound_asset(asset, dest_dir, resume, token))
