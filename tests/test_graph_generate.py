"""Tests for graph generate command (T019 graph generation)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.graph import app


def test_graph_generate_creates_files(tmp_path: Path) -> None:
    """graph generate creates .mmd files for all 6 types."""
    output_dir = tmp_path / "graphs"

    runner = CliRunner()
    result = runner.invoke(app, ["generate", "--blank", "--output", str(output_dir)])

    assert result.exit_code == 0, result.output
    assert "graph(s) written" in result.output

    expected = {"mechanic", "progression", "asset", "narrative", "economy", "ux"}
    written = {f.stem for f in output_dir.glob("*.mmd")}
    assert written == expected


def test_graph_generate_valid_outputs(tmp_path: Path) -> None:
    """Generated graphs pass validation."""
    output_dir = tmp_path / "graphs"

    runner = CliRunner()
    result = runner.invoke(app, ["generate", "--blank", "--output", str(output_dir)])

    assert result.exit_code == 0, result.output

    # Validate each generated graph
    from aes_game.graph.validators import validate_graph

    for graph_file in output_dir.glob("*.mmd"):
        content = graph_file.read_text(encoding="utf-8")
        result = validate_graph(graph_file.stem, content)
        errors = [i for i in result.issues if i.severity.value == "ERROR"]
        assert len(errors) == 0, f"{graph_file.name} has errors: {errors}"


def test_graph_generate_with_concept(tmp_path: Path) -> None:
    """graph generate with --concept includes concept in output."""
    output_dir = tmp_path / "graphs"

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["generate", "--concept", "A voxel platformer game", "--blank", "--output", str(output_dir)],
    )

    assert result.exit_code == 0, result.output

    # Check that concept appears in at least one graph
    all_content = ""
    for graph_file in output_dir.glob("*.mmd"):
        all_content += graph_file.read_text(encoding="utf-8")

    assert "voxel" in all_content.lower() or "platformer" in all_content.lower()


def test_graph_generate_specific_types(tmp_path: Path) -> None:
    """graph generate with --types generates only selected types."""
    output_dir = tmp_path / "graphs"

    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "generate",
            "--types",
            "mechanic",
            "--types",
            "progression",
            "--blank",
            "--output",
            str(output_dir),
        ],
    )

    assert result.exit_code == 0, result.output
    written = {f.stem for f in output_dir.glob("*.mmd")}
    assert written == {"mechanic", "progression"}


def test_graph_generate_blank_mode(tmp_path: Path) -> None:
    """graph generate --blank creates graphs without concept."""
    output_dir = tmp_path / "graphs"

    runner = CliRunner()
    result = runner.invoke(app, ["generate", "--blank", "--output", str(output_dir)])

    assert result.exit_code == 0, result.output
    written = {f.stem for f in output_dir.glob("*.mmd")}
    expected = {"mechanic", "progression", "asset", "narrative", "economy", "ux"}
    assert written == expected
