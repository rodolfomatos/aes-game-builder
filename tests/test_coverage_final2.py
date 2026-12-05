"""Coverage boost - final push to 80% (T020)."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from aes_game.commands.init import app as init_app
from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.itch import AssetMetadata, ItchScraper
from aes_game.scraping.license import LicenseType, validate_license
from aes_game.testing.godot_headless import GodotHeadlessConfig, GodotHeadlessRunner


def test_itch_scraper_all_methods() -> None:
    """Exercise ItchScraper methods to cover lines."""
    scraper = ItchScraper(headless=False, delay=0.1)

    # Test _detect_license with various inputs
    assert scraper._detect_license(["cc0"]) == "CC0"
    assert scraper._detect_license(["cc-by"]) == "CC-BY"
    assert scraper._detect_license(["mit"]) == "MIT"
    assert scraper._detect_license(["oga-by"]) == "OGA-BY"
    assert scraper._detect_license(["gpl"]) == "GPL"
    assert scraper._detect_license(["unknown"]) == "Unknown"
    assert scraper._detect_license([]) == "Unknown"

    # Test _generate_id
    id1 = scraper._generate_id("test")
    id2 = scraper._generate_id("test")
    id3 = scraper._generate_id("other")
    assert id1 == id2
    assert id1 != id3
    assert len(id1) == 12


def test_asset_metadata_all_fields() -> None:
    asset = AssetMetadata(
        id="id1",
        title="Title",
        author="Author",
        author_url="https://itch.io/user",
        description="Description",
        license="MIT",
        tags=["tag1"],
        preview_images=["https://example.com/img.png"],
        download_url="https://itch.io/download",
        page_url="https://itch.io/game",
        file_formats=[".png"],
        file_size="1.5MB",
        updated="2024-01-01",
    )
    assert asset.id == "id1"
    assert asset.title == "Title"
    assert asset.license == "MIT"
    assert asset.file_size == "1.5MB"


def test_validate_license_all_types() -> None:
    for lt in LicenseType:
        result = validate_license(lt.value)
        assert result.license == lt


def test_catalog_record_and_mark(tmp_path: Path) -> None:
    db_path = tmp_path / "catalog.db"
    catalog = AssetCatalog(db_path)

    asset = AssetMetadata(
        id="t1",
        title="T",
        author="A",
        author_url="https://itch.io/u",
        description="D",
        license="CC0",
        tags=[],
        preview_images=[],
        download_url=None,
        page_url="https://itch.io/g",
        file_formats=[],
    )
    catalog.add_asset(asset)
    catalog.mark_downloaded("t1", tmp_path / "a.png")
    catalog.record_usage("t1", "g1", "s1", "n1")

    a2 = catalog.get_asset("t1")
    assert a2 is not None
    assert a2.local_path == str(tmp_path / "a.png")


def test_godot_headless_runner_all_paths(tmp_path: Path, monkeypatch) -> None:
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

    # run_gut_tests with failure
    result = runner.run_gut_tests()
    assert result.passed is False
    assert result.error == "GUT tests failed with exit code 1"

    # run_single_test with success
    def fake_run_success(*args, **kwargs):
        class FakeProc2:
            returncode = 0
            stdout = "ok"
            stderr = ""

        return FakeProc2()

    monkeypatch.setattr(gh_mod.subprocess, "run", fake_run_success)
    result2 = runner.run_single_test("test")
    assert result2.passed is True


def test_verify_phase_review_all_branches(tmp_path: Path) -> None:
    from aes_game.commands.verify import _check_review_phase

    # No files -> fail
    passed, _ = _check_review_phase(tmp_path)
    assert passed is False

    # Hostile only (in separate subdir)
    docs = tmp_path / "docs_only" / "docs"
    docs.mkdir(parents=True)
    (docs / "HOSTILE_INSIGHTS.md").write_text("# Hostile", encoding="utf-8")
    passed, _ = _check_review_phase(docs.parent)
    assert passed is False

    # Shadow only (in separate subdir)
    shadow = tmp_path / "shadow_only" / "aes" / "shadow"
    shadow.mkdir(parents=True)
    (shadow / "SD-CI.md").write_text("# Shadow", encoding="utf-8")
    passed, _ = _check_review_phase(shadow.parent.parent.parent)
    assert passed is False

    # Both -> pass
    docs2 = tmp_path / "both" / "docs"
    docs2.mkdir(parents=True)
    (docs2 / "HOSTILE_INSIGHTS.md").write_text("# Hostile", encoding="utf-8")
    shadow2 = tmp_path / "both" / "aes" / "shadow"
    shadow2.mkdir(parents=True)
    (shadow2 / "SD-CI.md").write_text("# Shadow", encoding="utf-8")
    passed, _ = _check_review_phase(tmp_path / "both")
    assert passed is True


def test_init_command_various(tmp_path: Path) -> None:
    runner = CliRunner()

    # Bad name
    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0

    # Good name
    result = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result.exit_code == 0

    # Empty name
    result = runner.invoke(init_app, ["", "--output", str(tmp_path)])
    assert result.exit_code != 0
