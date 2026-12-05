"""Final coverage boost - playwright_runner, assets, init (T020)."""

from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from aes_game.commands.assets import app as assets_app
from aes_game.commands.init import app as init_app
from aes_game.commands.test import app as test_app
from aes_game.commands.verify import app as verify_app
from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.itch import AssetMetadata
from aes_game.scraping.license import LicenseType, validate_license
from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    TestResult,
    TestSuiteResult,
)


def test_playwright_config_full() -> None:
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
    assert config.timeout == 60000
    assert config.screenshot_on_failure is False
    assert config.trace_on_failure is False


def test_test_result_all_fields() -> None:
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


def test_test_suite_result_all_fields() -> None:
    tsr = TestSuiteResult(
        category="smoke",
        tests=[],
        passed=5,
        failed=2,
        total_duration_ms=500.0,
    )
    assert tsr.passed == 5
    assert tsr.failed == 2


def test_assets_catalog_full(tmp_path: Path) -> None:
    db_path = tmp_path / "catalog.db"
    catalog = AssetCatalog(db_path)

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
    catalog.add_asset(asset)
    catalog.mark_downloaded("t1", tmp_path / "sprite.png")
    catalog.record_usage("t1", "game1", "scene1", "player")

    a2 = catalog.get_asset("t1")
    assert a2 is not None
    assert a2.local_path == str(tmp_path / "sprite.png")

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


def test_license_validate_all() -> None:
    for lt in LicenseType:
        result = validate_license(lt.value)
        assert result.license == lt

    result = validate_license("UNKNOWN")
    assert result.allowed is False
    result = validate_license("GPL")
    assert result.allowed is False

    result = validate_license("cc0")
    assert result.allowed is True
    result = validate_license("Cc-By")
    assert result.allowed is True


def test_init_sanitize_all(tmp_path: Path) -> None:
    runner = CliRunner()

    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0

    result = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result.exit_code == 0

    result = runner.invoke(init_app, ["", "--output", str(tmp_path)])
    assert result.exit_code != 0

    result = runner.invoke(init_app, ["A&B", "--output", str(tmp_path)])
    assert result.exit_code != 0


def test_verify_hostile_lint(tmp_path: Path) -> None:
    review = tmp_path / "review.md"
    review.write_text(
        "# Hostile Analysis\n\n## Risk\nThe assumption is risky.\nCost if wrong: high.\nSee src/aes_game/commands/test.py\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(verify_app, ["hostile-lint", str(review)])
    assert result.exit_code == 0
    assert "Hostile lint passed" in result.output


def test_verify_hostile_lint_fail(tmp_path: Path) -> None:
    review = tmp_path / "review.md"
    review.write_text("Just some text without code references.\n", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(verify_app, ["hostile-lint", str(review)])
    assert result.exit_code != 0


def test_test_list_categories() -> None:
    runner = CliRunner()
    result = runner.invoke(test_app, ["list-categories"])
    assert result.exit_code == 0
    assert "smoke" in result.output.lower()
    assert "ux" in result.output.lower()


def test_test_ui_unknown_mode() -> None:
    runner = CliRunner()
    result = runner.invoke(test_app, ["ui", "--mode", "invalid"])
    assert result.exit_code != 0
    assert "Unknown mode" in result.output
