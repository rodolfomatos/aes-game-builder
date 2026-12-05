"""Final coverage push - itch.py, playwright_runner.py, assets.py (T020)."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from aes_game.commands.assets import app as assets_app
from aes_game.scraping.itch import AssetMetadata, ItchScraper
from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    PlaywrightTestRunner,
    TestResult,
    TestSuiteResult,
)


def test_itch_scraper_rate_limit_detail() -> None:
    import asyncio
    import time

    from aes_game.scraping.itch import ItchScraper

    scraper = ItchScraper(delay=0.01)

    async def run_many():
        for _ in range(5):
            await scraper._rate_limit()

    start = time.time()
    asyncio.run(run_many())
    elapsed = time.time() - start
    # 5 calls * 0.01s delay = at least 0.04s (4 intervals)
    assert elapsed >= 0.03


def test_asset_metadata_roundtrip() -> None:
    asset = AssetMetadata(
        id="r1",
        title="Roundtrip",
        author="Auth",
        author_url="https://itch.io/user",
        description="Desc",
        license="CC-BY",
        tags=["t1", "t2"],
        preview_images=["https://example.com/1.png"],
        download_url="https://itch.io/download/1",
        page_url="https://itch.io/game/1",
        file_formats=[".png", ".json"],
        file_size="2MB",
        updated="2024-06-01",
    )
    # Verify all fields are accessible
    d = asset.model_dump()
    assert d["id"] == "r1"
    assert d["license"] == "CC-BY"
    assert d["file_size"] == "2MB"


def test_playwright_config_and_results() -> None:
    from pathlib import Path

    config = PlaywrightConfig(
        project_dir=Path("/tmp/test"),
        browsers=["firefox", "webkit"],
        headed=True,
        retries=2,
        timeout=60000,
        screenshot_on_failure=False,
        trace_on_failure=False,
        base_url="http://localhost:3000",
        web_server_command="python -m http.server 3000",
        web_server_dir="dist",
    )
    assert config.browsers == ["firefox", "webkit"]
    assert config.headed is True
    assert config.retries == 2

    tr = TestResult(
        name="t1",
        category="smoke",
        passed=True,
        duration_ms=50.0,
        error=None,
        screenshot="/tmp/s.png",
        trace="/tmp/t.zip",
    )
    assert tr.name == "t1"
    assert tr.passed is True

    tsr = TestSuiteResult(
        category="smoke",
        tests=[tr],
        passed=1,
        failed=0,
        total_duration_ms=50.0,
    )
    assert tsr.passed == 1
    assert tsr.failed == 0


def test_assets_command_invalid_manifest(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        assets_app,
        ["verify", "--manifest", str(tmp_path / "nonexistent.yaml")],
    )
    assert result.exit_code == 0  # No manifest -> exit 0


def test_itch_scraper_can_fetch_default() -> None:
    scraper = ItchScraper()
    # No robots checked yet -> permissive default
    assert scraper.can_fetch("https://example.com/page") is True


def test_validate_license_case_insensitive_full() -> None:
    from aes_game.scraping.license import LicenseType, validate_license

    allowed = {LicenseType.CC0, LicenseType.CC_BY, LicenseType.MIT, LicenseType.OGA_BY}
    for lt in allowed:
        result = validate_license(lt.value.lower())
        assert result.license == lt
        assert result.allowed is True

        result = validate_license(lt.value.upper())
        assert result.license == lt
        assert result.allowed is True

    # UNKNOWN and GPL should not be allowed
    result = validate_license("UNKNOWN")
    assert result.allowed is False
    result = validate_license("GPL")
    assert result.allowed is False
