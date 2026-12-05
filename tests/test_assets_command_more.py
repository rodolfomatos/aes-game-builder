"""Additional tests for commands/assets.py (T020 coverage)."""

from pathlib import Path

import yaml
from typer.testing import CliRunner

from aes_game.commands.assets import app


def test_assets_verify_with_manifest(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        yaml.safe_dump({
            "assets": [
                {"id": "a1", "license": "CC0", "download_url": "https://example.com/a.png"},
                {"id": "a2", "license": "CC-BY", "download_url": "https://example.com/b.png"},
            ]
        }),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--manifest", str(manifest)])

    assert result.exit_code == 0, result.output
    assert "Verification complete" in result.output


def test_assets_verify_non_compliant_strict(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        yaml.safe_dump({
            "assets": [
                {"id": "a1", "license": "GPL", "download_url": "https://example.com/a.png"},
            ]
        }),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--manifest", str(manifest), "--strict"])

    assert result.exit_code != 0
    assert "BLOCKER" in result.output


def test_assets_verify_non_compliant_lenient(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        yaml.safe_dump({
            "assets": [
                {"id": "a1", "license": "GPL", "download_url": "https://example.com/a.png"},
            ]
        }),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--manifest", str(manifest), "--lenient"])

    assert result.exit_code == 0
    assert "Non-compliant" in result.output


def test_assets_download_no_manifest(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    catalog = tmp_path / "assets" / "catalog.db"

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["download", "--manifest", str(manifest), "--catalog", str(catalog)],
    )

    assert result.exit_code != 0
    assert "Manifest not found" in result.output
