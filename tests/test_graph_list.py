"""Coverage boost - graph.py list_types (T020)."""

from typer.testing import CliRunner

from aes_game.commands.graph import app as graph_app


def test_graph_list_types() -> None:
    runner = CliRunner()
    result = runner.invoke(graph_app, ["list-types"])
    assert result.exit_code == 0
    assert "mechanic" in result.output.lower()
    assert "progression" in result.output.lower()
    assert "asset" in result.output.lower()
    assert "narrative" in result.output.lower()
    assert "economy" in result.output.lower()
    assert "ux" in result.output.lower()
