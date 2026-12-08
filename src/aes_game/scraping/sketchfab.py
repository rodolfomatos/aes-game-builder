"""Sketchfab source — API client for 3D models."""

import asyncio
from pathlib import Path
from typing import Any

import httpx
from pydantic import HttpUrl

from aes_game.config import get_sketchfab_token
from aes_game.scraping.itch import AssetMetadata


class SketchfabSource:
    """Sketchfab API v3 client for 3D models."""

    BASE_URL = "https://api.sketchfab.com/v3"

    # License UIDs from Sketchfab API
    LICENSE_UIDS = {
        "CC0": "7c23a1ba438d4306920229c12afcb5f9",
        "CC-BY": "322a749bcfa841b29dff1e8a1bb74b0b",
        "CC-BY-SA": "2628dbe5140a4e9592126c8df566c0b7",
    }

    # Rate limiting
    MIN_DELAY = 1.0
    MAX_CONCURRENT = 3

    def __init__(self, token: str | None = None, delay: float = 1.0) -> None:
        self.token = token or get_sketchfab_token()
        self.delay = max(delay, self.MIN_DELAY)
        self._last_request = 0.0

    def is_available(self) -> bool:
        """Check if API token is configured (optional for search, required for download)."""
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
        licenses: list[str] | None = None,
        max_results: int = 50,
    ) -> list[AssetMetadata]:
        """Search Sketchfab for 3D models."""
        query = " ".join(tags) if tags else ""
        allowed_licenses = licenses or ["CC0", "CC-BY", "CC-BY-SA"]

        # Build license filter - use license UIDs
        license_uids = [self.LICENSE_UIDS.get(lic, "") for lic in allowed_licenses]
        license_uids = [uid for uid in license_uids if uid]

        params = {
            "downloadable": "true",
            "type": "models",
            "count": min(max_results, 48),  # API max per page
        }
        if query:
            params["tags"] = query

        assets: list[AssetMetadata] = []
        page = 1

        async with httpx.AsyncClient(timeout=30.0, headers=self._auth_headers()) as client:
            while len(assets) < max_results:
                params["page"] = page
                await self._rate_limit()

                resp = await client.get(f"{self.BASE_URL}/models", params=params)  # type: ignore[arg-type]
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

                    # Check license
                    item_license = item.get("license", {})
                    license_uid = item_license.get("uid", "") if isinstance(item_license, dict) else ""
                    license_label = item_license.get("label", "") if isinstance(item_license, dict) else ""

                    # Map license back to our types
                    detected_license = self._map_license(license_uid, license_label)
                    if detected_license not in allowed_licenses:
                        continue

                    asset = self._item_to_metadata(item, detected_license)
                    if asset:
                        assets.append(asset)

                if len(results) < 48:
                    break
                page += 1
                if page > 10:  # Safety limit
                    break

        return assets

    def _map_license(self, license_uid: str, license_label: str) -> str:
        """Map Sketchfab license to our license types."""
        if license_uid == self.LICENSE_UIDS["CC0"]:
            return "CC0"
        if license_uid == self.LICENSE_UIDS["CC-BY"]:
            return "CC-BY"
        if license_uid == self.LICENSE_UIDS["CC-BY-SA"]:
            return "CC-BY-SA"
        # Fallback to label matching
        label_lower = license_label.lower()
        if "cc0" in label_lower or "public domain" in label_lower:
            return "CC0"
        if "attribution" in label_lower and "noncommercial" not in label_lower and "sharealike" not in label_lower:
            return "CC-BY"
        if "sharealike" in label_lower and "noncommercial" not in label_lower:
            return "CC-BY-SA"
        return "Unknown"

    def _item_to_metadata(self, item: dict[str, Any], license_str: str) -> AssetMetadata | None:
        """Convert Sketchfab API item to AssetMetadata."""
        try:
            uid = item.get("uid", "")
            name = item.get("name", "Unknown")
            description = item.get("description", "")[:500] if item.get("description") else ""
            author = item.get("user", {}).get("username", "Unknown") if item.get("user") else "Unknown"
            author_url = f"https://sketchfab.com/{item.get('user', {}).get('username', '')}" if item.get("user") else ""

            # Extract tags
            tags = item.get("tags", [])
            if isinstance(tags, list):
                tags = [t.get("name", "") if isinstance(t, dict) else str(t) for t in tags]
            else:
                tags = []

            # Thumbnails
            thumbnails = item.get("thumbnails", {})
            preview_urls = []
            if thumbnails:
                for thumb in thumbnails.get("images", []):
                    if thumb.get("url"):
                        preview_urls.append(thumb["url"])

            import hashlib
            from typing import cast

            download_url = None
            if self.token:
                download_url = f"https://api.sketchfab.com/v3/models/{uid}/download"

            return AssetMetadata(
                id=hashlib.md5(uid.encode()).hexdigest()[:12],
                title=name,
                author=author,
                author_url=author_url,
                description=description,
                license=license_str,
                tags=tags,
                preview_images=[HttpUrl(url) for url in preview_urls[:5]] if preview_urls else [],
                download_url=cast(HttpUrl, download_url) if self.token else None,
                page_url=HttpUrl(f"https://sketchfab.com/3d-models/{name.lower().replace(' ', '-')}-{uid}"),
                file_formats=[".glb", ".gltf"],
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
        """Download 3D model file (.glb/.gltf) - requires token."""
        if not self.token:
            return []

        if not asset.download_url:
            return []

        dest_dir.mkdir(parents=True, exist_ok=True)
        url = str(asset.download_url)
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Determine extension from download
        filename = f"{asset.id}.glb"
        filepath = dest_dir / filename
        if resume and filepath.exists() and filepath.stat().st_size > 0:
            return [filepath]

        async with httpx.AsyncClient(timeout=300.0, headers=self._auth_headers()) as client:
            resp = await client.get(url, follow_redirects=True)
            resp.raise_for_status()

            # Check content type to determine extension
            content_type = resp.headers.get("content-type", "")
            if "gltf" in content_type.lower():
                filename = f"{asset.id}.gltf"
            elif "zip" in content_type.lower():
                filename = f"{asset.id}.zip"
            else:
                filename = f"{asset.id}.glb"

            filepath = dest_dir / filename
            filepath.write_bytes(resp.content)

        return [filepath]


async def search_sketchfab(
    tags: list[str] | None = None,
    licenses: list[str] | None = None,
    max_results: int = 50,
    token: str | None = None,
) -> list[AssetMetadata]:
    """Search Sketchfab for 3D models."""
    source = SketchfabSource(token=token)
    return await source.search_assets(tags=tags, licenses=licenses, max_results=max_results)


def search_sketchfab_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    return asyncio.run(search_sketchfab(*args, **kwargs))


async def download_sketchfab_asset(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
    token: str | None = None,
) -> list[Path]:
    source = SketchfabSource(token=token)
    return await source.download_asset(asset, dest_dir, resume)


def download_sketchfab_asset_sync(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
    token: str | None = None,
) -> list[Path]:
    return asyncio.run(download_sketchfab_asset(asset, dest_dir, resume, token))
