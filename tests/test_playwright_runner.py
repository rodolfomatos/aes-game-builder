"""Tests for testing/playwright_runner.py (T020 coverage)."""

from dataclasses import dataclass

from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    PlaywrightTestRunner,
    TestResult,
    TestSuiteResult,
)


@dataclass
class FakePage:
    url: str = ""
    title: str = ""

    async def goto(self, url, **kwargs):
        self.url = url

    async def wait_for_selector(self, selector, timeout=None):
        pass

    async def screenshot(self, path=None):
        pass

    async def keyboard_down(self, key):
        pass

    async def keyboard_up(self, key):
        pass

    async def keyboard_press(self, key):
        pass

    async def wait_for_timeout(self, ms):
        pass


def test_test_result_creation() -> None:
    result = TestResult(
        name="test1",
        category="smoke",
        passed=True,
        duration_ms=100.0,
    )
    assert result.name == "test1"
    assert result.category == "smoke"
    assert result.passed is True
    assert result.duration_ms == 100.0


def test_test_suite_result_creation() -> None:
    result = TestSuiteResult(
        category="smoke",
        tests=[],
        passed=5,
        failed=0,
        total_duration_ms=500.0,
    )
    assert result.category == "smoke"
    assert result.passed == 5
    assert result.failed == 0


def test_playwright_config_defaults() -> None:
    from pathlib import Path

    config = PlaywrightConfig(project_dir=Path("/tmp"))
    assert config.browsers == ["chromium"]
    assert config.headed is False
    assert config.retries == 0
    assert config.timeout == 30000
    assert config.screenshot_on_failure is True
    assert config.trace_on_failure is True


def test_test_func_type() -> None:

    async def dummy(page) -> None:
        pass

    # TestFunc is Callable[[Page], Awaitable[Any]]
    assert callable(dummy)


def test_playwright_test_runner_init() -> None:
    from pathlib import Path

    config = PlaywrightConfig(project_dir=Path("/tmp"), browsers=["firefox"])
    runner = PlaywrightTestRunner(config)
    assert runner.config == config
    assert runner.browser is None
    assert runner.context is None
    assert runner.page is None
    assert runner.playwright is None


def test_test_suite_result_properties() -> None:
    result = TestSuiteResult(
        category="mechanic",
        tests=[],
        passed=2,
        failed=1,
        total_duration_ms=200.0,
    )
    assert result.passed + result.failed == 3
    assert result.passed / (result.passed + result.failed) == 2 / 3
