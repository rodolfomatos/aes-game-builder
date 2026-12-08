"""Tests for the assets command (T016 itch.io scraping + catalog + verify)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.assets import (
    _subdir_for_format,
    app,
    license_type_needs_attribution,
)


def test_subdir_for_format() -> None:
    assert _subdir_for_format(".png") == "sprites"
    assert _subdir_for_format(".jpg") == "sprites"
    assert _subdir_for_format(".ogg") == "audio"
    assert _subdir_for_format(".wav") == "audio"
    assert _subdir_for_format(".ttf") == "fonts"
    assert _subdir_for_format(".otf") == "fonts"
    assert _subdir_for_format(".tres") == "other"
    assert _subdir_for_format(".glb") == "models"
    assert _subdir_for_format(".gltf") == "models"


def test_license_type_needs_attribution() -> None:
    assert license_type_needs_attribution("CC-BY") is True
    assert license_type_needs_attribution("OGA-BY") is True
    assert license_type_needs_attribution("MIT") is True
    assert license_type_needs_attribution("CC0") is False
    assert license_type_needs_attribution("Unknown") is False


def test_discover_no_assets(monkeypatch, tmp_path: Path) -> None:
    """discover with no raw assets reports zero compliant."""
    import aes_game.commands.assets as assets_mod

    def fake_search(*args, **kwargs):
        return []

    monkeypatch.setattr(assets_mod, "search_itch_assets_sync", fake_search)

    catalog = tmp_path / "assets" / "catalog.db"
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["discover", "--tags", "platformer", "--output", str(catalog)],
    )

    assert result.exit_code == 0, result.output
    assert "0 total license-compliant" in result.output
    assert "0 total rejected" in result.output
    assert "itch: 0 compliant, 0 rejected" in result.output


def test_verify_no_manifest(tmp_path: Path) -> None:
    """verify with no manifest exits 0 (nothing to verify)."""
    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--manifest", str(tmp_path / "nonexistent.yaml")])

    assert result.exit_code == 0, result.output
    assert "Manifest not found" in result.output
