"""Coverage boost - graph.py validate and list (T020)."""

from pathlib import Path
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


def test_graph_validate_with_graphs(tmp_path: Path) -> None:
    graphs_dir = tmp_path / "graphs"
    graphs_dir.mkdir(parents=True)
    (graphs_dir / "mechanic.mmd").write_text(
        "graph TD\n    A[Core] --> B[Mechanic]\n    B --> C[Mechanic 2]\n",
        encoding="utf-8",
    )
    (graphs_dir / "progression.mmd").write_text(
        "graph LR\n    Start[Start] --> L1[Level 1]\n    L1 --> L2[Level 2]\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(graph_app, ["validate", "--input", str(graphs_dir)])
    assert result.exit_code == 0
    assert "PASS" in result.output
