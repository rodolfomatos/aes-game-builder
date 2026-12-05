"""Coverage boost - assets.py CLI commands (T020)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.assets import app as assets_app


def test_assets_download_no_manifest(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    catalog = tmp_path / "catalog.db"
    runner = CliRunner()
    result = runner.invoke(
        assets_app,
        ["download", "--manifest", str(manifest), "--catalog", str(catalog)],
    )
    assert result.exit_code != 0
    assert "Manifest not found" in result.output


def test_assets_verify_strict_fail(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        "assets:\n  - id: a1\n    license: GPL\n    download_url: https://example.com/a.png\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(assets_app, ["verify", "--manifest", str(manifest), "--strict"])
    assert result.exit_code != 0
    assert "BLOCKER" in result.output or "non-compliant" in result.output.lower()


def test_assets_verify_lenient_ok(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        "assets:\n  - id: a1\n    license: GPL\n    download_url: https://example.com/a.png\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(assets_app, ["verify", "--manifest", str(manifest), "--lenient"])
    assert result.exit_code == 0
    assert "Non-compliant" in result.output


def test_assets_verify_no_manifest(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(assets_app, ["verify", "--manifest", str(tmp_path / "nonexistent.yaml")])
    assert result.exit_code == 0
