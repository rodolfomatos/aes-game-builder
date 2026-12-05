"""Coverage boost - itch.py and playwright_runner.py (T020)."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from aes_game.scraping.itch import AssetMetadata, ItchScraper
from aes_game.scraping.license import LicenseType, validate_license
from aes_game.testing.godot_headless import GodotHeadlessConfig, GodotHeadlessRunner


def test_itch_scraper_full_coverage() -> None:
    """Cover ItchScraper methods."""
    scraper = ItchScraper(headless=False, delay=0.1)

    # _detect_license
    assert scraper._detect_license(["cc0"]) == "CC0"
    assert scraper._detect_license(["cc-by"]) == "CC-BY"
    assert scraper._detect_license(["mit"]) == "MIT"
    assert scraper._detect_license(["oga-by"]) == "OGA-BY"
    assert scraper._detect_license(["gpl"]) == "GPL"
    assert scraper._detect_license(["unknown"]) == "Unknown"
    assert scraper._detect_license([]) == "Unknown"
    assert scraper._detect_license(["CC0", "MIT"]) == "CC0"  # first match

    # _generate_id
    id1 = scraper._generate_id("test")
    id2 = scraper._generate_id("test")
    id3 = scraper._generate_id("other")
    assert id1 == id2
    assert id1 != id3
    assert len(id1) == 12

    # AssetMetadata with all fields
    asset = AssetMetadata(
        id="id1",
        title="Title",
        author="Author",
        author_url="https://itch.io/user",
        description="Description",
        license="MIT",
        tags=["tag1", "tag2"],
        preview_images=["https://example.com/img.png"],
        download_url="https://itch.io/download",
        page_url="https://itch.io/game",
        file_formats=[".png", ".json"],
        file_size="1.5MB",
        updated="2024-01-01",
    )
    assert asset.id == "id1"
    assert asset.title == "Title"
    assert asset.license == "MIT"
    assert len(asset.tags) == 2
    assert len(asset.preview_images) == 1
    assert len(asset.file_formats) == 2
    assert asset.file_size == "1.5MB"
    assert asset.updated == "2024-01-01"


def test_itch_scraper_rate_limit_timing() -> None:
    import asyncio
    import time

    from aes_game.scraping.itch import ItchScraper

    scraper = ItchScraper(delay=0.05)

    async def run_twice():
        await scraper._rate_limit()
        await scraper._rate_limit()

    start = time.time()
    asyncio_run = asyncio.run(run_twice())
    elapsed = time.time() - start
    # Should have waited at least 0.05s on second call
    assert elapsed >= 0.04


def test_asset_catalog_full(tmp_path: Path) -> None:
    from aes_game.scraping.catalog import AssetCatalog

    db_path = tmp_path / "catalog.db"
    catalog = AssetCatalog(db_path)

    from aes_game.scraping.itch import AssetMetadata

    asset = AssetMetadata(
        id="t1",
        title="Test Asset",
        author="Author",
        author_url="https://itch.io/user",
        description="Description",
        license="CC0",
        tags=["pixel-art"],
        preview_images=["https://example.com/img.png"],
        download_url=None,
        page_url="https://itch.io/game/1",
        file_formats=[".png"],
        file_size="1MB",
        updated="2024-01-01",
    )

    # add_asset
    result = catalog.add_asset(asset)
    assert result is True

    # get_asset
    retrieved = catalog.get_asset("t1")
    assert retrieved is not None
    assert retrieved.id == "t1"
    assert retrieved.title == "Test Asset"

    # mark_downloaded
    catalog.mark_downloaded("t1", tmp_path / "sprite.png")
    retrieved2 = catalog.get_asset("t1")
    assert retrieved2.local_path == str(tmp_path / "sprite.png")

    # record_usage
    catalog.record_usage("t1", "game1", "scene1", "player")
    retrieved3 = catalog.get_asset("t1")
    assert retrieved3 is not None

    # search_assets with filters
    results = catalog.search_assets(licenses=["CC0"])
    assert len(results) == 1

    results = catalog.search_assets(licenses=["MIT"])
    assert len(results) == 0

    results = catalog.search_assets(tags=["pixel-art"])
    assert len(results) == 1

    results = catalog.search_assets(tags=["nonexistent"])
    assert len(results) == 0

    results = catalog.search_assets(author="Author")
    assert len(results) == 1


def test_validate_license_all() -> None:
    from aes_game.scraping.license import LicenseValidator

    validator = LicenseValidator()
    for lt in LicenseType:
        result = validator.validate(lt.value)
        assert result.license == lt

    validator_gpl = LicenseValidator(allowed_licenses={LicenseType.GPL})
    result = validator_gpl.validate("GPL")
    assert result.allowed is True
    result = validator_gpl.validate("CC0")
    assert result.allowed is False


def test_godot_headless_all_paths(tmp_path: Path, monkeypatch) -> None:
    import subprocess

    import aes_game.testing.godot_headless as gh_mod

    class FakeProc:
        returncode = 1
        stdout = "out"
        stderr = "err"

    def fake_run(*args, **kwargs):
        return FakeProc()

    monkeypatch.setattr(gh_mod.subprocess, "run", fake_run)

    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="godot")
    runner = GodotHeadlessRunner(config)

    result = runner.run_gut_tests()
    assert result.passed is False
    assert result.error == "GUT tests failed with exit code 1"

    def fake_run_success(*args, **kwargs):
        class FakeProc2:
            returncode = 0
            stdout = "ok"
            stderr = ""

        return FakeProc2()

    monkeypatch.setattr(gh_mod.subprocess, "run", fake_run_success)
    result2 = runner.run_single_test("test")
    assert result2.passed is True