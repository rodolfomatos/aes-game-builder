"""Tests for T027: real license detection, manifest writing and download routing."""

from pathlib import Path

from typer.testing import CliRunner

import aes_game.commands.assets as assets_mod
from aes_game.commands.assets import (
    _asset_to_manifest_entry,
    _looks_like_direct_file,
    app,
)
from aes_game.scraping.itch import AssetMetadata, ItchScraper, _safe_filename


def _asset(**overrides: object) -> AssetMetadata:
    data: dict[str, object] = {
        "id": "abc123",
        "title": "Test Asset",
        "author": "Test Author",
        "author_url": "https://itch.io/user",
        "description": "A test asset",
        "license": "CC0",
        "tags": ["pixel-art"],
        "preview_images": [],
        "download_url": None,
        "page_url": "https://itch.io/game",
        "file_formats": ["PNG"],
        "file_size": None,
        "updated": None,
    }
    data.update(overrides)
    return AssetMetadata(**data)  # type: ignore[arg-type]


def test_detect_license_ignores_substrings() -> None:
    scraper = ItchScraper()
    # "mit" inside submit / limited / transmit must not be read as MIT.
    assert scraper._detect_license_from_text("Please submit before the limited deadline") == "Unknown"
    assert scraper._detect_license_from_text("You may not transmit this") == "Unknown"


def test_detect_license_explicit_values() -> None:
    scraper = ItchScraper()
    assert scraper._detect_license_from_text("Licensed under the MIT License") == "MIT"
    assert scraper._detect_license_from_text("Released as GPLv3") == "GPL"
    assert scraper._detect_license_from_text("License: CC0 1.0") == "CC0"
    assert scraper._detect_license_from_text("Licensed CC BY 4.0") == "CC-BY"
    assert scraper._detect_license_from_text("Shared under CC BY-SA 4.0") == "CC-BY-SA"


def test_detect_license_cc_by_sa_precedence() -> None:
    scraper = ItchScraper()
    # CC-BY-SA must not be downgraded to CC-BY.
    assert scraper._detect_license_from_text("CC-BY-SA") == "CC-BY-SA"


def test_safe_filename_strips_paths() -> None:
    assert _safe_filename("../../etc/passwd", "fallback") == "passwd"
    assert _safe_filename("pack.zip", "fallback") == "pack.zip"
    assert _safe_filename(None, "fallback") == "fallback.bin"
    assert _safe_filename("", "fallback") == "fallback.bin"


def test_asset_to_manifest_entry_preserves_attribution() -> None:
    entry = _asset_to_manifest_entry(_asset(license="CC-BY"))
    assert entry["id"] == "abc123"
    assert entry["author"] == "Test Author"
    assert entry["author_url"] == "https://itch.io/user"
    assert entry["license"] == "CC-BY"
    assert entry["page_url"] == "https://itch.io/game"
    assert entry["download_url"] is None


def test_looks_like_direct_file() -> None:
    assert _looks_like_direct_file("https://img.itch.zone/abc/pack.zip") is True
    assert _looks_like_direct_file("https://example.com/file.png?token=1") is True
    assert _looks_like_direct_file("https://dev.itch.io/game/purchase") is False
    assert _looks_like_direct_file("https://dev.itch.io/game/download/secret") is False
    assert _looks_like_direct_file("https://dev.itch.io/game") is False


def test_discover_writes_manifest(monkeypatch, tmp_path: Path) -> None:
    """discover must persist the asset plus a manifest with attribution."""
    monkeypatch.setattr(
        assets_mod,
        "search_itch_assets_sync",
        lambda *args, **kwargs: [_asset(license="CC0")],
    )

    catalog = tmp_path / "assets" / "catalog.db"
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["discover", "--tags", "platformer", "--output", str(catalog)],
    )

    assert result.exit_code == 0, result.output
    assert "1 total license-compliant" in result.output
    assert "itch: 1 compliant, 0 rejected" in result.output

    manifest = tmp_path / "assets" / "manifest.yaml"
    assert manifest.exists()
    text = manifest.read_text(encoding="utf-8")
    assert "schema: aes/assets-v1" in text
    assert "id: abc123" in text
    assert "license: CC0" in text
    assert "author: Test Author" in text


def test_discover_does_not_write_noncompliant(monkeypatch, tmp_path: Path) -> None:
    """An asset with an unknown/non-permissive license must not reach the manifest."""
    monkeypatch.setattr(
        assets_mod,
        "search_itch_assets_sync",
        lambda *args, **kwargs: [_asset(license="Unknown")],
    )

    catalog = tmp_path / "assets" / "catalog.db"
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["discover", "--tags", "platformer", "--output", str(catalog)],
    )

    assert result.exit_code == 0, result.output
    assert "0 total license-compliant" in result.output
    assert "itch: 0 compliant, 1 rejected" in result.output

    manifest = tmp_path / "assets" / "manifest.yaml"
    text = manifest.read_text(encoding="utf-8")
    assert "assets: []" in text
