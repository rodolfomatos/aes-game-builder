"""Coverage boost - test.py list_categories (T020)."""

from typer.testing import CliRunner

from aes_game.commands.test import app as test_app


def test_test_list_categories() -> None:
    runner = CliRunner()
    result = runner.invoke(test_app, ["list-categories"])
    assert result.exit_code == 0
    assert "smoke" in result.output.lower()
    assert "ux" in result.output.lower()
    assert "all" in result.output.lower()


def test_test_ui_unknown_mode() -> None:
    runner = CliRunner()
    result = runner.invoke(test_app, ["ui", "--mode", "invalid"])
    assert result.exit_code != 0
    assert "Unknown mode" in result.output
