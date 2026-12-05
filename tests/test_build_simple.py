"""Coverage boost - build.py list_targets (T020)."""

from typer.testing import CliRunner

from aes_game.commands.build import app as build_app


def test_build_list_targets() -> None:
    runner = CliRunner()
    result = runner.invoke(build_app, ["list-targets"])
    assert result.exit_code == 0
    assert "web" in result.output.lower()
    assert "windows" in result.output.lower()
    assert "linux" in result.output.lower()
    assert "macos" in result.output.lower()
