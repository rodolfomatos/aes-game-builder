"""Godot headless test runner for GUT framework integration."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class GodotTestResult:
    """Result of a Godot headless test run."""

    name: str
    passed: bool
    duration_ms: float
    output: str = ""
    error: str | None = None


@dataclass
class GodotHeadlessConfig:
    """Configuration for Godot headless tests."""

    project_dir: Path
    godot_binary: str = "godot"
    gut_addon_path: str = "res://addons/gut/gut_cmdln.gd"
    headless: bool = True


class GodotHeadlessRunner:
    """Runs Godot GUT tests in headless mode."""

    def __init__(self, config: GodotHeadlessConfig) -> None:
        self.config = config

    def run_gut_tests(self) -> GodotTestResult:
        """Run GUT tests headless."""
        import time

        start = time.time()

        if not self._godot_available():
            return GodotTestResult(
                name="godot_headless",
                passed=False,
                duration_ms=0.0,
                output="",
                error="Godot binary not found",
            )

        cmd = [
            self.config.godot_binary,
            "--headless",
            "--path",
            str(self.config.project_dir),
            "-s",
            self.config.gut_addon_path,
        ]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=self.config.project_dir,
            )
            passed = proc.returncode == 0
            output = proc.stdout + proc.stderr
            error = None if passed else f"GUT tests failed with exit code {proc.returncode}"
        except subprocess.TimeoutExpired:
            passed = False
            output = ""
            error = "GUT tests timed out after 120s"
        except Exception as e:
            passed = False
            output = ""
            error = str(e)

        duration_ms = (time.time() - start) * 1000

        return GodotTestResult(
            name="godot_headless",
            passed=passed,
            duration_ms=duration_ms,
            output=output,
            error=error,
        )

    def _godot_available(self) -> bool:
        """Check if Godot binary is available."""
        try:
            subprocess.run(
                [self.config.godot_binary, "--version"],
                capture_output=True,
                timeout=5,
            )
            return True
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False

    def run_single_test(self, test_name: str) -> GodotTestResult:
        """Run a single GUT test by name."""
        import time

        start = time.time()

        if not self._godot_available():
            return GodotTestResult(
                name=test_name,
                passed=False,
                duration_ms=0.0,
                output="",
                error="Godot binary not found",
            )

        cmd = [
            self.config.godot_binary,
            "--headless",
            "--path",
            str(self.config.project_dir),
            "-s",
            self.config.gut_addon_path,
            "--test",
            test_name,
        ]

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=self.config.project_dir,
            )
            passed = proc.returncode == 0
            output = proc.stdout + proc.stderr
            error = None if passed else f"Test '{test_name}' failed with exit code {proc.returncode}"
        except subprocess.TimeoutExpired:
            passed = False
            output = ""
            error = f"Test '{test_name}' timed out after 120s"
        except Exception as e:
            passed = False
            output = ""
            error = str(e)

        duration_ms = (time.time() - start) * 1000

        return GodotTestResult(
            name=test_name,
            passed=passed,
            duration_ms=duration_ms,
            output=output,
            error=error,
        )


def run_godot_headless_tests(
    project_dir: Path,
    godot_binary: str = "godot",
) -> GodotTestResult:
    """Convenience function to run Godot headless tests."""
    config = GodotHeadlessConfig(project_dir=project_dir, godot_binary=godot_binary)
    runner = GodotHeadlessRunner(config)
    return runner.run_gut_tests()
