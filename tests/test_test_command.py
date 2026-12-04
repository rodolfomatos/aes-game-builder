"""Tests for the test command CLI (T017)."""

from pathlib import Path

import yaml
from typer.testing import CliRunner

from aes_game.commands.test import app


def test_ux_command_all_pass(tmp_path: Path) -> None:
    manifests_dir = tmp_path / "docs" / "UX" / "pages"
    manifests_dir.mkdir(parents=True)
    (manifests_dir / "main.yaml").write_text(
        yaml.safe_dump({
            "schema": "aes/ux-v1",
            "page": "Main",
            "route": "/",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "@ds",
        }),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["ux", "--manifests", str(manifests_dir)])

    assert result.exit_code == 0, result.output
    assert "UX validation complete" in result.output
    assert "FC-1" in result.output


def test_ux_command_failure(tmp_path: Path) -> None:
    manifests_dir = tmp_path / "docs" / "UX" / "pages"
    manifests_dir.mkdir(parents=True)
    (manifests_dir / "bad.yaml").write_text(
        yaml.safe_dump({
            "schema": "other/v2",
            "page": "Bad",
            "route": "",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "",
        }),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["ux", "--manifests", str(manifests_dir)])

    assert result.exit_code != 0


def test_ux_command_no_manifests(tmp_path: Path) -> None:
    empty_dir = tmp_path / "no_manifests"
    empty_dir.mkdir()

    runner = CliRunner()
    result = runner.invoke(app, ["ux", "--manifests", str(empty_dir)])

    assert result.exit_code == 0, result.output
    assert "UX validation complete" in result.output


def test_list_categories_command() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["list-categories"])

    assert result.exit_code == 0, result.output
    assert "smoke" in result.output
    assert "ux" in result.output
    assert "all" in result.output
