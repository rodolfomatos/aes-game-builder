"""Coverage boost - playwright_runner.py runner methods (T020)."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    PlaywrightTestRunner,
    TestResult,
    TestSuiteResult,
    run_playwright_tests,
)


class FakePage:
    def __init__(self):
        self.url = ""

    async def goto(self, url, **kwargs):
        self.url = url

    async def wait_for_selector(self, selector, timeout=None):
        pass

    async def query_selector(self, selector):
        return None

    async def query_selector_all(self, selector):
        return []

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


class FakeBrowser:
    def __init__(self):
        self.context = None

    async def new_context(self):
        return FakeContext()


class FakeContext:
    def __init__(self):
        self.page = None

    async def new_page(self):
        self.page = FakePage()
        return self.page

    async def close(self):
        pass

    async def tracing(self):
        return FakeTracing()


class FakeTracing:
    async def start(self, **kwargs):
        pass

    async def stop(self, path=None):
        pass


class FakePlaywright:
    def __init__(self):
        self.chromium = FakeBrowser()

    async def start(self):
        return self


def test_playwright_test_runner_init() -> None:
    """Test PlaywrightTestRunner init without browser launch."""
    config = PlaywrightConfig(project_dir=Path("/tmp"), browsers=["firefox"])
    runner = PlaywrightTestRunner(config)
    assert runner.config == config
    assert runner.browser is None
    assert runner.context is None
    assert runner.page is None
    assert runner.playwright is None
    assert runner.web_server_process is None


def test_test_result_serialization() -> None:
    tr = TestResult(
        name="test_login",
        category="mechanic",
        passed=False,
        duration_ms=1250.0,
        error="AssertionError: button not found",
        screenshot="/tmp/screenshots/test_login.png",
        trace="/tmp/traces/test_login.zip",
    )
    data = tr.model_dump()
    assert data["name"] == "test_login"
    assert data["category"] == "mechanic"
    assert data["passed"] is False
    assert data["error"] == "AssertionError: button not found"


def test_test_suite_result_computation() -> None:
    results = [
        TestResult(name="t1", category="smoke", passed=True, duration_ms=100.0),
        TestResult(name="t2", category="smoke", passed=False, duration_ms=200.0),
        TestResult(name="t3", category="smoke", passed=True, duration_ms=150.0),
    ]
    tsr = TestSuiteResult(
        category="smoke",
        tests=results,
        passed=sum(1 for t in results if t.passed),
        failed=sum(1 for t in results if not t.passed),
        total_duration_ms=sum(t.duration_ms for t in results),
    )
    assert tsr.passed == 2
    assert tsr.failed == 1
    assert tsr.total_duration_ms == 450.0
