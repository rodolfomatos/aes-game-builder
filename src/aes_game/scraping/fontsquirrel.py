"""Font Squirrel source — Playwright scraper for free commercial fonts."""

import asyncio
from pathlib import Path
from typing import Any

from playwright.async_api import async_playwright
from pydantic import HttpUrl

from aes_game.scraping.itch import AssetMetadata


class FontSquirrelSource:
    """Playwright-based scraper for FontSquirrel.com."""

    BASE_URL = "https://www.fontsquirrel.com"
    LIST_URL = "https://www.fontsquirrel.com/fonts/list/find_fonts"

    # Rate limiting
    MIN_DELAY = 1.0
    MAX_CONCURRENT = 3

    def __init__(self, delay: float = 1.0, headless: bool = True) -> None:
        self.delay = max(delay, 1.0)
        self.headless = headless
        self._last_request = 0.0

    async def _rate_limit(self) -> None:
        now = asyncio.get_event_loop().time()
        elapsed = now - self._last_request
        if elapsed < self.delay:
            await asyncio.sleep(self.delay - elapsed)
        self._last_request = asyncio.get_event_loop().time()

    async def search_assets(
        self,
        tags: list[str] | None = None,
        max_results: int = 50,
    ) -> list[AssetMetadata]:
        """Search Font Squirrel for fonts with free commercial license."""

        assets: list[AssetMetadata] = []
        page = 0

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page_obj = await browser.new_page()

            try:
                while len(assets) < max_results:
                    page_url = (
                        f"https://www.fontsquirrel.com/fonts/list/find_fonts/"
                        f"{page * 50}?filter%5Blicense%5D=free-commercial"
                        f"&filter%5Bdownload%5D=%40font-face"
                        if page > 0
                        else "https://www.fontsquirrel.com/fonts/list/find_fonts?"
                        "filter%5Blicense%5D=free-commercial&filter%5Bdownload%5D=%40font-face"
                    )

                    await self._rate_limit()
                    await page_obj.goto(page_url, wait_until="networkidle", timeout=60000)

                    # Extract font links from listing
                    font_links = await self._extract_font_links(page_obj)
                    if not font_links:
                        break

                    for link in font_links:
                        if len(assets) >= max_results:
                            break
                        await self._rate_limit()
                        try:
                            asset = await self._scrape_font_page(browser, link)
                            if asset:
                                assets.append(asset)
                        except Exception:
                            continue

                    page += 1
                    if page > 20:
                        break

            finally:
                await browser.close()

        return assets

    async def _extract_font_links(self, page: Any) -> list[str]:
        """Extract font page URLs from listing page."""
        links = await page.eval_on_selector_all(
            "a[href*='/fonts/']",
            """els => els.map(e => ({href: e.getAttribute('href'), text: (e.innerText||'').trim().slice(0,80)}))
                    .filter(x => x.href && x.href.startsWith('https://www.fontsquirrel.com/fonts/')
                        && !x.href.includes('/download/')
                        && !x.href.includes('/list/')
                        && !x.href.includes('/foundry/')
                        && /^https:\\/\\/www\\.fontsquirrel\\.com\\/fonts\\/[^/]+$/.test(x.href))""",
        )
        return [link["href"] for link in links]

    async def _scrape_font_page(self, browser: Any, page_url: str) -> AssetMetadata | None:
        """Scrape a single font page for metadata."""
        page = await browser.new_page()
        try:
            await page.goto(page_url, wait_until="networkidle", timeout=60000)

            # Extract title (font name)
            title_elem = await page.query_selector("h1.font-title, h1.title, h1")
            title = await title_elem.inner_text() if title_elem else "Unknown"
            title = title.strip()

            # Extract author/foundry
            author_elem = await page.query_selector("a[href*='/fonts/list/foundry/']")
            author = await author_elem.inner_text() if author_elem else "Unknown"
            author = author.strip()
            raw_author_url = await author_elem.get_attribute("href") if author_elem else None
            author_url = f"https://www.fontsquirrel.com{raw_author_url}" if raw_author_url else ""

            # Extract license
            page_text = await page.locator("body").inner_text()
            license_str = self._extract_license(page_text)

            # Extract download URL
            download_elem = await page.query_selector("a[href*='/fonts/download/']")
            raw_download = await download_elem.get_attribute("href") if download_elem else None
            download_url = f"https://www.fontsquirrel.com{raw_download}" if raw_download else None

            # Extract tags
            tags = []
            tag_elems = await page.query_selector_all("a[href*='/fonts/list/tag/']")
            for elem in tag_elems:
                tag = (await elem.inner_text()).strip()
                if tag and tag not in tags:
                    tags.append(tag)

            # Extract preview image
            preview_elem = await page.query_selector("img.font-preview, .font-preview img, .font-image img")
            raw_preview = await preview_elem.get_attribute("src") if preview_elem else None
            preview_url = f"https://www.fontsquirrel.com{raw_preview}" if raw_preview else None

            # Extract description
            desc_elem = await page.query_selector(".font-description, .font-details .description")
            description = (await desc_elem.inner_text()).strip()[:500] if desc_elem else ""

            # Generate ID
            import hashlib

            asset_id = hashlib.md5(page_url.encode()).hexdigest()[:12]

            # Determine license from page text
            license_str = self._extract_license(page_text)

            # Extract download URL
            download_url = await self._extract_download_url(page)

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
                file_formats=[".ttf", ".otf"],
                file_size=None,
                updated=None,
            )
        except Exception:
            return None
        finally:
            await page.close()

    def _extract_license(self, text: str) -> str:
        """Extract license from page text."""
        text_lower = text.lower()
        if "ofl" in text_lower or "open font license" in text_lower or "sil open font" in text_lower:
            return "OFL-1.1"
        if "apache" in text_lower:
            return "Apache-2.0"
        if "mit" in text_lower:
            return "MIT"
        if "cc0" in text_lower or "public domain" in text_lower:
            return "CC0"
        if "cc-by" in text_lower and "sa" not in text_lower:
            return "CC-BY"
        if "cc-by-sa" in text_lower:
            return "CC-BY-SA"
        return "Unknown"

    async def _extract_download_url(self, page: Any) -> str | None:
        """Extract direct download URL from font page."""
        download_elem = await page.query_selector("a[href*='/fonts/download/']")
        if download_elem:
            raw = await download_elem.get_attribute("href")
            if raw:
                return f"https://www.fontsquirrel.com{raw}"
        return None

    async def download_font(
        self,
        asset: AssetMetadata,
        dest_dir: Path,
        resume: bool = True,
    ) -> list[Path]:
        """Download font file directly via HTTP."""
        if not asset.download_url:
            return []

        dest_dir.mkdir(parents=True, exist_ok=True)
        url = str(asset.download_url)
        # Font Squirrel download URLs typically return a zip
        filename = f"{asset.id}.zip"
        filepath = dest_dir / filename
        if resume and filepath.exists() and filepath.stat().st_size > 0:
            return [filepath]

        import httpx

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            filepath.write_bytes(resp.content)

        return [filepath]


async def search_fontsquirrel(
    tags: list[str] | None = None,
    max_results: int = 50,
) -> list[AssetMetadata]:
    """Search Font Squirrel for fonts."""
    source = FontSquirrelSource()
    return await source.search_assets(tags=tags, max_results=max_results)


def search_fontsquirrel_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    return asyncio.run(search_fontsquirrel(*args, **kwargs))


async def download_fontsquirrel_font(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
) -> list[Path]:
    source = FontSquirrelSource()
    return await source.download_font(asset, dest_dir, resume)


def download_fontsquirrel_font_sync(
    asset: AssetMetadata,
    dest_dir: Path,
    resume: bool = True,
) -> list[Path]:
    return asyncio.run(download_fontsquirrel_font(asset, dest_dir, resume))
