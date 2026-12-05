"""Boost coverage for multiple modules (T020)."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from aes_game.commands.test import app as test_app
from aes_game.scraping.itch import ItchScraper
from aes_game.scraping.license import LicenseType, LicenseValidator, validate_license


def test_test_ui_web_playwright_error(tmp_path: Path) -> None:
    """Force the Playwright error path in test ui --mode web."""

    def fake_run(*args, **kwargs):
        raise ImportError("Playwright not installed")

    import aes_game.commands.test as tm

    original = tm.run_playwright_tests
    tm.run_playwright_tests = fake_run
    try:
        runner = CliRunner()
        result = runner.invoke(
            test_app,
            ["ui", "--mode", "web", "--project", str(tmp_path)],
        )
        assert result.exit_code != 0
        assert "Playwright error" in result.output
    finally:
        tm.run_playwright_tests = original


def test_verify_phase_review_phase(tmp_path: Path) -> None:
    from aes_game.commands.verify import _check_review_phase

    # No hostile insights, no shadow -> should fail
    passed, detail = _check_review_phase(tmp_path)
    assert passed is False

    # With hostile insights only (in separate subdir to avoid contamination)
    docs_dir = tmp_path / "docs_only"
    docs_dir.mkdir(parents=True)
    (docs_dir / "HOSTILE_INSIGHTS.md").write_text("# Hostile Insights", encoding="utf-8")
    passed, detail = _check_review_phase(docs_dir.parent)
    assert passed is False

    # With shadow only (in separate subdir)
    shadow_dir = tmp_path / "shadow_only" / "aes" / "shadow"
    shadow_dir.mkdir(parents=True)
    (shadow_dir / "SD-CI.md").write_text("# Shadow", encoding="utf-8")
    passed, detail = _check_review_phase(shadow_dir.parent.parent.parent)
    assert passed is False


def test_license_validator_all_licenses() -> None:
    validator = LicenseValidator()
    for lt in LicenseType:
        result = validator.validate(lt.value)
        assert result.license == lt


def test_validate_license_case_insensitive() -> None:
    result = validate_license("cc0")
    assert result.allowed is True

    result = validate_license("Cc-By")
    assert result.allowed is True

    result = validate_license("Mit")
    assert result.allowed is True


def test_itch_scraper_robots_check(monkeypatch: pytest.MonkeyPatch) -> None:
    from urllib.robotparser import RobotFileParser

    scraper = ItchScraper()
    parser = RobotFileParser()
    parser.parse([
        "User-agent: *",
        "Disallow: /private/",
        "Allow: /",
    ])
    scraper._robots_parser = parser
    scraper._robots_checked = True

    result = scraper.can_fetch("https://itch.io/game-assets/free")
    assert result is True  # /game-assets/free is not disallowed

    result = scraper.can_fetch("https://itch.io/private/thing")
    assert result is False  # /private/ is disallowed
