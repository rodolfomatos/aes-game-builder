"""Coverage boost - brainstorm, build list commands (T020)."""

from typer.testing import CliRunner

from aes_game.commands.brainstorm import app as brainstorm_app
from aes_game.commands.build import app as build_app


def test_brainstorm_list_personas() -> None:
    runner = CliRunner()
    result = runner.invoke(brainstorm_app, ["list-personas"])
    assert result.exit_code == 0
    assert "player" in result.output.lower()


def test_build_list_targets() -> None:
    runner = CliRunner()
    result = runner.invoke(build_app, ["list-targets"])
    assert result.exit_code == 0
    assert "web" in result.output.lower()
