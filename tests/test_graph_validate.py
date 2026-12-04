from pathlib import Path

from typer.testing import CliRunner

from aes_game.__main__ import app

runner = CliRunner()
REPO = Path(__file__).resolve().parent.parent
REFERENCE_GRAPHS = REPO / "graphs"


def test_graph_validate_all_missing_dir(tmp_path):
    result = runner.invoke(app, ["graph", "validate", "--all", "--input", str(tmp_path / "graphs")])
    assert result.exit_code != 0
    assert "No graph files" in result.stdout or "not found" in result.stdout.lower()


def test_reference_graphs_all_pass():
    result = runner.invoke(app, ["graph", "validate", "--all", "--input", str(REFERENCE_GRAPHS)])
    assert result.exit_code == 0, result.stdout
    assert "PASS" in result.stdout


def test_graph_validate_rejects_invalid_graph(tmp_path):
    gdir = tmp_path / "graphs"
    gdir.mkdir()
    for name in ["mechanic", "progression", "asset", "narrative", "economy", "ux"]:
        (gdir / f"{name}.mmd").write_text("graph TD\n    a[Asset .png]\n    b[License]\n    a --> b\n")
    result = runner.invoke(app, ["graph", "validate", "--all", "--input", str(gdir)])
    assert result.exit_code != 0
