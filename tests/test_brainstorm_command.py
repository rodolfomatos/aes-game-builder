"""Behavioural tests for the brainstorm command (T004 regressions)."""

from pathlib import Path

from typer.testing import CliRunner

import aes_game.commands.brainstorm as mod


def test_persona_prompt_receives_resolved_defaults(monkeypatch) -> None:
    """The prompt must not contain ``None`` when only --concept is given.

    Regression: the command formatted the raw CLI options into the persona
    prompt while the resolved defaults lived in a different local, so callers
    that omitted --genre/--theme/--target-age/--core-mechanic got the string
    "None" in the prompt.
    """
    captured: dict[str, str] = {}

    async def fake_invoke(persona_name: str, prompt: str, persona_def: object) -> mod.PersonaResult:
        captured[persona_name] = prompt
        return mod.PersonaResult(persona=persona_name)

    monkeypatch.setattr(mod, "_invoke_persona", fake_invoke)

    result = CliRunner().invoke(
        mod.app,
        ["brainstorm", "--concept", "Neon Fox", "--personas", "player", "--no-synthesize"],
    )

    assert result.exit_code == 0, result.output
    prompt = captured["player"]
    assert "CONCEPT: Neon Fox" in prompt
    assert "GENRE: platformer" in prompt
    assert "THEME: adventure" in prompt
    assert "TARGET AGE: 10+" in prompt
    assert "CORE MECHANIC: jump and dash" in prompt


def test_brainstorm_writes_graphs_from_persona_fragments(tmp_path: Path) -> None:
    """Persona graph fragments must reach disk instead of only being counted.

    Regression: fragments were produced per persona but never attached to any
    insight, so the synthesizer emitted no graphs while the CLI reported that
    six had been written.
    """
    result = CliRunner().invoke(
        mod.app,
        [
            "brainstorm",
            "--concept",
            "Neon Fox",
            "--personas",
            "player",
            "--output",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 0, result.output

    written = sorted(path.name for path in (tmp_path / "graphs").glob("*.mmd"))
    assert written == ["mechanic.mmd", "progression.mmd", "ux.mmd"]
    assert "Sample mechanic" in (tmp_path / "graphs" / "mechanic.mmd").read_text()
    assert "3 Mermaid graphs written" in result.output
