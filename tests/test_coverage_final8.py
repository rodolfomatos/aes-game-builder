"""Coverage boost - brainstorm, build, graph, license, test, verify (T020)."""

from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from aes_game.commands.brainstorm import app as brainstorm_app
from aes_game.commands.build import app as build_app
from aes_game.commands.graph import app as graph_app
from aes_game.commands.test import app as test_app
from aes_game.commands.verify import app as verify_app
from aes_game.scraping.license import LicenseType, validate_license


def test_license_validate_all_types() -> None:
    for lt in LicenseType:
        result = validate_license(lt.value)
        assert result.license == lt


def test_license_case_insensitive() -> None:
    result = validate_license("cc0")
    assert result.allowed is True
    result = validate_license("Cc-By")
    assert result.allowed is True
    result = validate_license("MIT")
    assert result.allowed is True
    result = validate_license("unknown")
    assert result.allowed is False


def test_brainstorm_list_personas() -> None:
    runner = CliRunner()
    result = runner.invoke(brainstorm_app, ["list-personas"])
    assert result.exit_code == 0
    assert "player" in result.output.lower()


def test_graph_list_types() -> None:
    runner = CliRunner()
    result = runner.invoke(graph_app, ["list-types"])
    assert result.exit_code == 0
    assert "mechanic" in result.output.lower()


def test_test_list_categories() -> None:
    runner = CliRunner()
    result = runner.invoke(test_app, ["list-categories"])
    assert result.exit_code == 0
    assert "smoke" in result.output.lower()


def test_verify_list_phases() -> None:
    runner = CliRunner()
    result = runner.invoke(verify_app, ["list-phases"])
    assert result.exit_code == 0
    assert "plan" in result.output.lower()


def test_build_list_targets() -> None:
    runner = CliRunner()
    result = runner.invoke(build_app, ["list-targets"])
    assert result.exit_code == 0
    assert "web" in result.output.lower()


def test_graph_validate_no_graphs(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(graph_app, ["validate", "--input", str(tmp_path)])
    assert result.exit_code != 0
