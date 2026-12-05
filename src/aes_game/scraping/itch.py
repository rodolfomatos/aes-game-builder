"""itch.io scraper using Playwright.

The scraper deliberately avoids inventing metadata: search-result cards do not
carry license information, so licenses are only reported after visiting the
asset page. Anything that cannot be verified is reported as ``Unknown``.
"""

import asyncio
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus, urljoin
from urllib.robotparser import RobotFileParser

from playwright.async_api import ElementHandle, Page, async_playwright
from pydantic import BaseModel, HttpUrl
from rich.console import Console


class AssetMetadata(BaseModel):
    """Metadata for a discovered asset."""

    id: str
    title: str
    author: str
    author_url: str
    description: str
    license: str
    tags: list[str]
    preview_images: list[HttpUrl]
    download_url: HttpUrl | None = None
    page_url: HttpUrl
    file_formats: list[str]
    file_size: str | None = None
    updated: str | None = None


console = Console()


# Ordered most-specific first: CC-BY-SA must win over CC-BY, OGA-BY over CC-BY,
# and MIT/GPL must use word boundaries so "submit"/"limited" do not match.
_LICENSE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("CC-BY-SA", re.compile(r"\bcc[-\s]?by[-\s]?sa\b|\bshare[-\s]?alike\b", re.IGNORECASE)),
    ("OGA-BY", re.compile(r"\boga[-\s]?by\b|\bopen\s+game\s+art\b", re.IGNORECASE)),
    ("CC-BY", re.compile(r"\bcc[-\s]?by\b|\bcreative\s+commons\s+attribution\b", re.IGNORECASE)),
    ("CC0", re.compile(r"\bcc[-\s]?0\b|\bpublic[-\s]?domain\b|\bcreative\s+commons\s+zero\b", re.IGNORECASE)),
    ("MIT", re.compile(r"\bmit\b", re.IGNORECASE)),
    ("GPL", re.compile(r"\bgpl(?:v?\d+(?:\.\d+)?)?\b|\bgnu\s+general\s+public\s+license\b", re.IGNORECASE)),
]


def _safe_filename(suggested: str | None, fallback: str) -> str:
    """Return a filesystem-safe filename, never containing path separators."""
    name = (suggested or "").strip().replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^\w.\- ]+", "_", name).strip(" .")
    if not name:
        return f"{fallback}.bin"
    return name


class ItchScraper:
    """Playwright-based scraper for itch.io free assets."""

    BASE_URL = "https://itch.io"
    SEARCH_URL = "https://itch.io/game-assets/free"

    # Rate limiting
    MIN_DELAY = 2.0  # seconds between requests
    MAX_CONCURRENT = 3

    def __init__(self, headless: bool = True, delay: float = 2.0) -> None:
        self.headless = headless
        self.delay = max(delay, self.MIN_DELAY)
        self._last_request = 0.0
        self._robots_parser: RobotFileParser | None = None
        self._robots_checked = False

    async def _rate_limit(self) -> None:
        """Enforce minimum delay between requests."""
        now = asyncio.get_event_loop().time()
        elapsed = now - self._last_request
        if elapsed < self.delay:
            await asyncio.sleep(self.delay - elapsed)
        self._last_request = asyncio.get_event_loop().time()

    async def _ensure_robots_checked(self) -> None:
        """Fetch and parse itch.io robots.txt (lazy, once)."""
        if self._robots_checked:
            return
        self._robots_checked = True
        try:
            import httpx

            resp = httpx.get("https://itch.io/robots.txt", timeout=10.0)
            parser = RobotFileParser()
            parser.parse(resp.text.splitlines())
            self._robots_parser = parser
        except Exception:
            # If we can't fetch robots.txt, keep the permissive default but let
            # the caller surface the uncertainty.
            self._robots_parser = None

    async def _check_robots_compliance(self, page: Page) -> bool:
        """Return True if scraping appears restricted by robots.txt."""
        await self._ensure_robots_checked()
        if self._robots_parser is None:
            return False
        return not self._robots_parser.can_fetch("*", self.SEARCH_URL)

    def can_fetch(self, url: str) -> bool:
        """Return True if ``url`` may be fetched per robots.txt."""
        if self._robots_parser is None:
            return True  # Unknown → permissive default
        return self._robots_parser.can_fetch("*", url)

    async def _has_next_page(self, page: Page) -> bool:
        """Check if there's a next page."""
        next_btn = await page.query_selector(".next_page, .pagination .next")
        return next_btn is not None

    async def _extract_asset_cards(self, page: Page) -> list[AssetMetadata]:
        """Extract asset metadata from a search results page."""
        assets: list[AssetMetadata] = []

        await page.wait_for_selector(".game_cell", timeout=10000)
        cards = await page.query_selector_all(".game_cell")

        for card in cards:
            try:
                asset = await self._parse_asset_card(card)
                if asset:
                    assets.append(asset)
            except Exception:
                continue

        return assets

    async def _parse_asset_card(self, card: ElementHandle) -> AssetMetadata | None:
        """Parse a single asset card from a search results page.

        itch.io does not expose license info on cards; the license field is
        ``Unknown`` until ``get_asset_details`` visits the asset page.
        """
        title_elem = await card.query_selector(".game_title a.title.game_link")
        if not title_elem:
            return None

        title = await title_elem.inner_text()
        raw_page_url = await title_elem.get_attribute("href")
        if not raw_page_url:
            return None
        page_url = urljoin(self.BASE_URL, raw_page_url)

        author_elem = await card.query_selector(".game_author a")
        author = await author_elem.inner_text() if author_elem else "Unknown"
        raw_author_url = await author_elem.get_attribute("href") if author_elem else None
        author_url = urljoin(self.BASE_URL, raw_author_url) if raw_author_url else ""

        tags: list[str] = []

        img_elem = await card.query_selector(".game_thumb img")
        preview = await img_elem.get_attribute("src") if img_elem else None
        preview_images = [HttpUrl(preview)] if preview else []

        asset_id = self._generate_id(page_url or title)

        return AssetMetadata(
            id=asset_id,
            title=title.strip(),
            author=author.strip(),
            author_url=author_url,
            description="",
            license="Unknown",
            tags=tags,
            preview_images=preview_images,
            download_url=None,
            page_url=page_url,
            file_formats=[],
            file_size=None,
            updated=None,
        )

    async def _enrich_asset_on_page(self, page: Page, asset: AssetMetadata) -> AssetMetadata:
        """Populate an asset from its detail page using an already-open page."""
        await page.goto(str(asset.page_url), wait_until="networkidle", timeout=60000)

        page_text = await page.locator("body").inner_text()
        license_info = self._detect_license_from_text(page_text)
        asset.license = license_info

        download_elem = await page.query_selector('a[href*="/download"], a[href*="/file/"]')
        if download_elem:
            download_url = await download_elem.get_attribute("href")
            if download_url and not download_url.startswith("javascript"):
                asset.download_url = HttpUrl(urljoin(self.BASE_URL, download_url))

        format_elems = await page.query_selector_all(".game_file_type, .file_format")
        formats = []
        for elem in format_elems:
            text = (await elem.inner_text()).strip()
            if text and len(text) <= 40:
                formats.append(text)
        if formats:
            asset.file_formats = formats

        tag_elems = await page.query_selector_all(".game_tags a.tag, a.tag")
        tags = []
        for elem in tag_elems:
            text = (await elem.inner_text()).strip()
            if text and text not in tags:
                tags.append(text)
        if tags:
            asset.tags = tags

        img_elems = await page.query_selector_all(".screenshot img, .game_image img")
        preview_srcs = [await img.get_attribute("src") for img in img_elems]
        previews = [HttpUrl(urljoin(self.BASE_URL, src)) for src in preview_srcs if src]
        if previews:
            asset.preview_images = previews[:5]

        desc_elem = await page.query_selector(".game_description, .game_text, .description")
        if desc_elem:
            desc_text = (await desc_elem.inner_text()).strip()
            if desc_text:
                asset.description = desc_text

        return asset

    async def _get_asset_details(self, asset: AssetMetadata) -> AssetMetadata:
        """Fetch detailed asset information in a dedicated browser."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            try:
                await self._rate_limit()
                return await self._enrich_asset_on_page(page, asset)
            finally:
                await browser.close()

    def _detect_license_from_text(self, text: str) -> str:
        """Detect a license from free text, returning ``Unknown`` when unsure."""
        for license_name, pattern in _LICENSE_PATTERNS:
            if pattern.search(text):
                return license_name
        return "Unknown"

    def _detect_license(self, tags: list[str]) -> str:
        """Detect license from tags (convenience wrapper)."""
        return self._detect_license_from_text(" ".join(tags))

    def _generate_id(self, source: str) -> str:
        """Generate a stable asset ID from its source URL or title."""
        import hashlib

        return hashlib.md5(source.encode()).hexdigest()[:12]

    async def _enrich_assets(
        self,
        assets: list[AssetMetadata],
        max_results: int | None,
        enrich_limit: int | None,
    ) -> list[AssetMetadata]:
        """Visit asset pages sequentially and return the enriched candidates.

        License filtering is left to the caller so it can report how many
        candidates were found, accepted, and rejected.
        """
        seen_ids: set[str] = set()
        candidates: list[AssetMetadata] = []
        for asset in assets:
            if asset.id in seen_ids:
                continue
            seen_ids.add(asset.id)
            candidates.append(asset)

        if enrich_limit is not None:
            candidates = candidates[:enrich_limit]

        results: list[AssetMetadata] = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            try:
                for asset in candidates:
                    await self._rate_limit()
                    try:
                        enriched = await self._enrich_asset_on_page(page, asset)
                    except Exception:
                        continue
                    results.append(enriched)
                    if max_results is not None and len(results) >= max_results:
                        break
            finally:
                await browser.close()
        return results

    async def search_assets(
        self,
        tags: list[str] | None = None,
        genre: str | None = None,
        licenses: list[str] | None = None,
        max_pages: int = 5,
        enrich: bool = True,
        max_results: int | None = None,
        enrich_limit: int | None = None,
    ) -> list[AssetMetadata]:
        """Search for assets matching criteria.

        When ``enrich`` is true (default) each candidate's page is visited so
        the license is real rather than ``Unknown``. Enrichment is sequential,
        rate-limited, and stops as soon as ``max_results`` compliant assets are
        collected. ``enrich_limit`` caps how many pages are visited.
        """
        query_parts: list[str] = []
        if tags:
            query_parts.extend(tags)
        if genre:
            query_parts.append(genre)

        query = " ".join(query_parts) if query_parts else "game assets"
        search_url = f"{self.SEARCH_URL}?q={quote_plus(query)}"

        assets: list[AssetMetadata] = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()
            try:
                for page_num in range(1, max_pages + 1):
                    page_url = f"{search_url}&page={page_num}" if page_num > 1 else search_url

                    await self._rate_limit()
                    await page.goto(page_url, wait_until="networkidle", timeout=60000)

                    if await self._check_robots_compliance(page):
                        console.print("[yellow]⚠ robots.txt may restrict scraping[/yellow]")

                    page_assets = await self._extract_asset_cards(page)
                    assets.extend(page_assets)

                    if not await self._has_next_page(page):
                        break
            finally:
                await browser.close()

        if enrich:
            enriched = await self._enrich_assets(assets, max_results, enrich_limit)
            if licenses:
                allowed_lower = {lic.lower() for lic in licenses}
                enriched = [a for a in enriched if a.license.lower() in allowed_lower]
            if max_results is not None:
                enriched = enriched[:max_results]
            return enriched

        if licenses:
            allowed_lower = {lic.lower() for lic in licenses}
            assets = [a for a in assets if a.license.lower() in allowed_lower]
        if max_results is not None:
            assets = assets[:max_results]
        return assets

    async def get_asset_details(self, asset: AssetMetadata) -> AssetMetadata:
        """Fetch detailed asset information from its page."""
        return await self._get_asset_details(asset)

    async def download_asset(
        self,
        page_url: str,
        dest_dir: Path,
        asset_id: str,
        resume: bool = True,
    ) -> list[Path]:
        """Download the primary file of a free/pay-what-you-want itch.io asset.

        The itch.io flow is: page → ``/purchase`` → "No thanks" → download page
        → JS-triggered download button. Playwright captures the actual file as
        a browser download. Returns the saved paths (empty if unavailable).
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        saved: list[Path] = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(accept_downloads=True)
            page = await context.new_page()
            try:
                await self._rate_limit()
                purchase_url = page_url.rstrip("/") + "/purchase"
                await page.goto(purchase_url, wait_until="domcontentloaded", timeout=60000)

                # Pay-what-you-want pages expose a "No thanks, just take me to
                # the downloads" link. Paid assets simply do not have it.
                direct = page.locator("a.direct_download_btn").first
                try:
                    if await direct.count():
                        await direct.click()
                        await page.wait_for_load_state("domcontentloaded", timeout=30000)
                except Exception:
                    pass

                download_btn = page.locator("a.download_btn[data-upload_id]").first
                try:
                    await download_btn.wait_for(state="visible", timeout=30000)
                except Exception:
                    return saved

                async with page.expect_download(timeout=120000) as info:
                    await download_btn.click()
                download = await info.value

                filename = _safe_filename(download.suggested_filename, asset_id)
                target = dest_dir / filename
                if resume and target.exists() and target.stat().st_size > 0:
                    return [target]

                await download.save_as(target)
                saved.append(target)
            finally:
                await browser.close()

        return saved


async def search_itch_assets(
    tags: list[str] | None = None,
    genre: str | None = None,
    licenses: list[str] | None = None,
    max_results: int = 50,
    enrich: bool = True,
) -> list[AssetMetadata]:
    """Search itch.io assets, optionally enriching each result's license."""
    scraper = ItchScraper()
    max_pages = (max_results // 20) + 1
    return await scraper.search_assets(
        tags=tags,
        genre=genre,
        licenses=licenses,
        max_pages=max_pages,
        enrich=enrich,
        max_results=max_results if enrich else None,
        enrich_limit=max_results if enrich else None,
    )


def search_itch_assets_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    """Synchronous wrapper for :func:`search_itch_assets`."""
    return asyncio.run(search_itch_assets(*args, **kwargs))


def download_itch_asset_sync(
    page_url: str,
    dest_dir: Path,
    asset_id: str,
    resume: bool = True,
) -> list[Path]:
    """Synchronous wrapper for :meth:`ItchScraper.download_asset`."""
    scraper = ItchScraper()
    return asyncio.run(scraper.download_asset(page_url, dest_dir, asset_id, resume))
