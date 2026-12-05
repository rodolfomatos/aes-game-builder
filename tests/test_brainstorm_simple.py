"""Coverage boost - brainstorm.py list-personas (T020)."""

from typer.testing import CliRunner

from aes_game.commands.brainstorm import app as brainstorm_app


def test_brainstorm_list_personas() -> None:
    runner = CliRunner()
    result = runner.invoke(brainstorm_app, ["list-personas"])
    assert result.exit_code == 0
    assert "player" in result.output.lower()
    assert "educator" in result.output.lower()
    assert "accessibility" in result.output.lower()
