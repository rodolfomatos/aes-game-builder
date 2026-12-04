"""Testing module for AES Game Builder."""

from aes_game.testing.godot_headless import (
    GodotHeadlessConfig,
    GodotHeadlessRunner,
    GodotTestResult,
    run_godot_headless_tests,
)
from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    PlaywrightTestRunner,
    TestFunc,
    TestResult,
    TestSuiteResult,
    run_playwright_tests,
)
from aes_game.testing.ux_checks import UXCheckResult, UXManifest, UXValidator

__all__ = [
    "PlaywrightConfig",
    "PlaywrightTestRunner",
    "TestFunc",
    "TestResult",
    "TestSuiteResult",
    "run_playwright_tests",
    "GodotHeadlessConfig",
    "GodotHeadlessRunner",
    "GodotTestResult",
    "run_godot_headless_tests",
    "UXCheckResult",
    "UXManifest",
    "UXValidator",
]
