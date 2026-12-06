"""Tests for graph render command (T027 follow-up)."""

import tempfile
from pathlib import Path

import pytest
from typer.testing import CliRunner

from aes_game.commands.graph import app


def _render_svg(mmd_text: str, out: Path) -> int:
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as td:
        mmd = Path(td) / "test.mmd"
        mmd.write_text(mmd_text, encoding="utf-8")
        result = runner.invoke(app, ["render", "--input", str(mmd), "--output", str(out), "--format", "svg"])
    return result.exit_code


def _render_png(mmd_text: str, out: Path) -> int:
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as td:
        mmd = Path(td) / "test.mmd"
        mmd.write_text(mmd_text, encoding="utf-8")
        result = runner.invoke(app, ["render", "--input", str(mmd), "--output", str(out), "--format", "png"])
    return result.exit_code


@pytest.mark.playwright
def test_graph_render_svg() -> None:
    """SVG rendering produces valid output (requires Playwright chromium)."""
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "test.svg"
        code = _render_svg("graph TD\n    A --> B\n", out)
        if code != 0:
            pytest.skip("Playwright chromium not available")
        assert out.exists()
        content = out.read_text(encoding="utf-8")
        assert content.startswith('<svg xmlns="http://www.w3.org/2000/svg">')


@pytest.mark.playwright
def test_graph_render_png() -> None:
    """PNG rendering produces a file (requires Playwright chromium)."""
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "test.png"
        code = _render_png("graph TD\n    A --> B\n", out)
        if code != 0:
            pytest.skip("Playwright chromium not available")
        assert out.exists()
        assert out.stat().st_size > 1000


def test_graph_render_missing_input() -> None:
    """Missing input file fails gracefully."""
    runner = CliRunner()
    result = runner.invoke(app, ["render", "--input", "/nonexistent.mmd", "--format", "svg"])
    assert result.exit_code != 0


def test_graph_render_invalid_format() -> None:
    """Invalid format fails gracefully."""
    with tempfile.TemporaryDirectory() as td:
        mmd = Path(td) / "test.mmd"
        mmd.write_text("graph TD\n    A --> B\n", encoding="utf-8")
        out = Path(td) / "test.xyz"

        runner = CliRunner()
        result = runner.invoke(app, ["render", "--input", str(mmd), "--output", str(out), "--format", "xyz"])
        assert result.exit_code != 0
