"""Tests for Godot headless test runner (T017)."""

from dataclasses import dataclass
from pathlib import Path

from aes_game.testing.godot_headless import GodotHeadlessConfig, GodotHeadlessRunner


@dataclass
class _FakeCompletedProcess:
    returncode: int
    stdout: str = ""
    stderr: str = ""


def test_godot_headless_runner_godot_not_available(tmp_path: Path) -> None:
    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="nonexistent-godot")
    runner = GodotHeadlessRunner(config)
    result = runner.run_gut_tests()
    assert result.passed is False
    assert result.error == "Godot binary not found"


def test_godot_headless_runner_passed(tmp_path: Path, monkeypatch) -> None:
    def fake_run(*args, **kwargs):
        return _FakeCompletedProcess(returncode=0, stdout="OK", stderr="")

    monkeypatch.setattr("aes_game.testing.godot_headless.subprocess.run", fake_run)

    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="godot")
    runner = GodotHeadlessRunner(config)
    result = runner.run_gut_tests()
    assert result.passed is True
    assert result.error is None


def test_godot_headless_runner_failed(tmp_path: Path, monkeypatch) -> None:
    def fake_run(*args, **kwargs):
        return _FakeCompletedProcess(returncode=1, stdout="", stderr="test failed")

    monkeypatch.setattr("aes_game.testing.godot_headless.subprocess.run", fake_run)

    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="godot")
    runner = GodotHeadlessRunner(config)
    result = runner.run_gut_tests()
    assert result.passed is False
    assert "exit code 1" in result.error


def test_godot_headless_runner_timeout(tmp_path: Path, monkeypatch) -> None:
    import subprocess

    call_count = {"n": 0}

    def fake_run(*args, **kwargs):
        call_count["n"] += 1
        # First call is --version (godot_available) → succeed
        # Second call is the actual test → timeout
        if call_count["n"] == 1:
            return _FakeCompletedProcess(returncode=0, stdout="Godot 4.3", stderr="")
        raise subprocess.TimeoutExpired([], 5)

    monkeypatch.setattr("aes_game.testing.godot_headless.subprocess.run", fake_run)

    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="godot")
    runner = GodotHeadlessRunner(config)
    result = runner.run_gut_tests()
    assert result.passed is False
    assert "timed out" in result.error
