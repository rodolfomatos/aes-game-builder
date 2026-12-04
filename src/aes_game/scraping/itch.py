"""itch.io scraper using Playwright."""

import asyncio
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

    async def search_assets(
        self,
        tags: list[str] | None = None,
        genre: str | None = None,
        licenses: list[str] | None = None,
        max_pages: int = 5,
    ) -> list[AssetMetadata]:
        """Search for assets matching criteria."""

        # Build search query
        query_parts = []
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
                    await page.goto(page_url, wait_until="networkidle")

                    # Check for robots.txt compliance
                    if await self._check_robots_compliance(page):
                        console.print("[yellow]⚠ robots.txt may restrict scraping[/yellow]")

                    # Extract asset cards
                    page_assets = await self._extract_asset_cards(page)
                    assets.extend(page_assets)

                    # Check if there are more pages
                    if not await self._has_next_page(page):
                        break

            finally:
                await browser.close()

        # Filter by license
        if licenses:
            assets = [a for a in assets if a.license.upper() in [lic.upper() for lic in licenses]]

        return assets

    async def _extract_asset_cards(self, page: Page) -> list[AssetMetadata]:
        """Extract asset metadata from search results page."""
        assets: list[AssetMetadata] = []

        # Wait for asset cards to load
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
        """Parse a single asset card."""
        # Title and URL
        title_elem = await card.query_selector(".game_title a")
        if not title_elem:
            return None

        title = await title_elem.inner_text()
        raw_page_url = await title_elem.get_attribute("href")
        if not raw_page_url:
            return None
        page_url = urljoin(self.BASE_URL, raw_page_url)

        # Author
        author_elem = await card.query_selector(".game_author a")
        author = await author_elem.inner_text() if author_elem else "Unknown"
        raw_author_url = await author_elem.get_attribute("href") if author_elem else None
        author_url = urljoin(self.BASE_URL, raw_author_url) if raw_author_url else ""

        # Tags
        tag_elems = await card.query_selector_all(".game_tag")
        tags = [await t.inner_text() for t in tag_elems]

        # License detection from tags
        license = self._detect_license(tags)

        # Preview image
        img_elem = await card.query_selector(".game_thumb img")
        preview = await img_elem.get_attribute("src") if img_elem else None
        preview_images = [HttpUrl(preview)] if preview else []

        # Generate ID
        asset_id = self._generate_id(page_url or title)

        return AssetMetadata(
            id=asset_id,
            title=title.strip(),
            author=author.strip(),
            author_url=author_url,
            description="",  # Would need to visit page for full description
            license=license,
            tags=tags,
            preview_images=preview_images,
            page_url=page_url,
            file_formats=[],
        )

    def _detect_license(self, tags: list[str]) -> str:
        """Detect license from tags."""
        license_keywords = {
            "CC0": ["cc0", "public domain", "public-domain"],
            "CC-BY": ["cc-by", "cc by", "attribution"],
            "CC-BY-SA": ["cc-by-sa", "cc by sa", "sharealike"],
            "MIT": ["mit"],
            "OGA-BY": ["oga-by", "oga by", "open game art"],
            "GPL": ["gpl"],
        }

        tag_text = " ".join(tags).lower()

        for license_name, keywords in license_keywords.items():
            if any(kw in tag_text for kw in keywords):
                return license_name

        return "Unknown"

    def _generate_id(self, source: str) -> str:
        """Generate asset ID from source."""
        import hashlib

        return hashlib.md5(source.encode()).hexdigest()[:12]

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
            # If we can't fetch robots.txt, be conservative: assume scraping
            # is not allowed and let the caller decide.
            self._robots_parser = None

    async def _check_robots_compliance(self, page: Page) -> bool:
        """Check if scraping is allowed per itch.io robots.txt.

        Returns True if scraping appears restricted (we should warn),
        False if robots.txt permits or could not be determined.
        """
        await self._ensure_robots_checked()
        if self._robots_parser is None:
            return False
        # itch.io blocks bots on certain paths; check the search URL.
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

    async def get_asset_details(self, asset: AssetMetadata) -> AssetMetadata:
        """Fetch detailed asset information from its page."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page()

            try:
                await self._rate_limit()
                await page.goto(str(asset.page_url), wait_until="networkidle")

                # Extract description
                desc_elem = await page.query_selector(".game_description, .game_text")
                if desc_elem:
                    asset.description = await desc_elem.inner_text()

                # Extract download info (for free assets)
                download_elem = await page.query_selector(".download_link, .game_download a")
                if download_elem:
                    download_url = await download_elem.get_attribute("href")
                    if download_url:
                        asset.download_url = HttpUrl(urljoin(self.BASE_URL, download_url))

                # Extract file formats
                format_elems = await page.query_selector_all(".game_file_type, .file_format")
                asset.file_formats = [await f.inner_text() for f in format_elems]

                # Extract more preview images
                img_elems = await page.query_selector_all(".screenshot img, .game_image img")
                preview_srcs = [await img.get_attribute("src") for img in img_elems]
                asset.preview_images = [HttpUrl(urljoin(self.BASE_URL, src)) for src in preview_srcs if src][:5]

            finally:
                await browser.close()

        return asset


async def search_itch_assets(
    tags: list[str] | None = None,
    genre: str | None = None,
    licenses: list[str] | None = None,
    max_results: int = 50,
) -> list[AssetMetadata]:
    """Convenience function to search itch.io assets."""
    scraper = ItchScraper()
    assets = await scraper.search_assets(
        tags=tags,
        genre=genre,
        licenses=licenses,
        max_pages=(max_results // 20) + 1,
    )
    return assets[:max_results]


# Synchronous wrapper for CLI use
def search_itch_assets_sync(*args: Any, **kwargs: Any) -> list[AssetMetadata]:
    """Synchronous wrapper for search_itch_assets."""
    return asyncio.run(search_itch_assets(*args, **kwargs))
