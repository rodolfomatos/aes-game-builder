"""Tests for scraping/itch.py (T020 coverage)."""

import pytest

from aes_game.scraping.itch import (
    AssetMetadata,
    ItchScraper,
    search_itch_assets_sync,
)


def test_asset_metadata_creation() -> None:
    asset = AssetMetadata(
        id="abc123",
        title="Test Asset",
        author="Test Author",
        author_url="https://itch.io/user",
        description="A test asset",
        license="CC0",
        tags=["pixel-art", "platformer"],
        preview_images=["https://example.com/img.png"],
        download_url="https://itch.io/download",
        page_url="https://itch.io/game",
        file_formats=[".png"],
        file_size="1MB",
        updated="2024-01-01",
    )
    assert asset.id == "abc123"
    assert asset.title == "Test Asset"
    assert asset.license == "CC0"


def test_itch_scraper_init() -> None:
    scraper = ItchScraper(headless=True, delay=2.0)
    assert scraper.headless is True
    assert scraper.delay == 2.0
    assert scraper.MIN_DELAY == 2.0
    assert scraper.MAX_CONCURRENT == 3
    assert scraper.BASE_URL == "https://itch.io"
    assert scraper.SEARCH_URL == "https://itch.io/game-assets/free"


def test_itch_scraper_delay_minimum() -> None:
    scraper = ItchScraper(headless=True, delay=0.5)
    assert scraper.delay == 2.0  # Should be clamped to MIN_DELAY


def test_detect_license() -> None:
    scraper = ItchScraper()
    assert scraper._detect_license(["cc0", "public-domain"]) == "CC0"
    assert scraper._detect_license(["cc-by", "attribution"]) == "CC-BY"
    assert scraper._detect_license(["mit"]) == "MIT"
    assert scraper._detect_license(["oga-by"]) == "OGA-BY"
    assert scraper._detect_license(["gpl"]) == "GPL"
    assert scraper._detect_license(["unknown-license"]) == "Unknown"


def test_generate_id() -> None:
    scraper = ItchScraper()
    id1 = scraper._generate_id("https://itch.io/game/123")
    id2 = scraper._generate_id("https://itch.io/game/123")
    id3 = scraper._generate_id("https://itch.io/game/456")
    assert id1 == id2
    assert id1 != id3
    assert len(id1) == 12


def test_search_itch_assets_sync_mocked(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_search(*args, **kwargs):
        return [
            AssetMetadata(
                id="test1",
                title="Test Asset",
                author="Test Author",
                author_url="https://itch.io/user",
                description="Test",
                license="CC0",
                tags=[],
                preview_images=[],
                download_url=None,
                page_url="https://itch.io/game",
                file_formats=[],
                file_size=None,
                updated=None,
            )
        ]

    monkeypatch.setattr("aes_game.scraping.itch.search_itch_assets", fake_search)

    results = search_itch_assets_sync(tags=["platformer"], max_results=10)
    assert len(results) == 1
    assert results[0].id == "test1"
    assert results[0].license == "CC0"


def test_itch_scraper_can_fetch() -> None:
    scraper = ItchScraper()
    # Before robots check, should default to permissive
    assert scraper.can_fetch("https://itch.io/game-assets/free") is True
