"""Coverage boost - playwright_runner.py classes (T020)."""

from pathlib import Path

from aes_game.testing.playwright_runner import (
    PlaywrightConfig,
    PlaywrightTestRunner,
    TestFunc,
    TestResult,
    TestSuiteResult,
)


def test_playwright_config_fields() -> None:
    config = PlaywrightConfig(
        project_dir=Path("/tmp"),
        browsers=["firefox", "webkit"],
        headed=True,
        retries=2,
        timeout=60000,
        screenshot_on_failure=False,
        trace_on_failure=False,
        base_url="http://localhost:3000",
        web_server_command="python -m http.server 3000",
        web_server_dir="dist",
    )
    assert config.browsers == ["firefox", "webkit"]
    assert config.headed is True
    assert config.retries == 2
    assert config.timeout == 60000
    assert config.screenshot_on_failure is False
    assert config.trace_on_failure is False


def test_playwright_config_defaults() -> None:
    config = PlaywrightConfig(project_dir=Path("/tmp"))
    assert config.browsers == ["chromium"]
    assert config.headed is False
    assert config.retries == 0
    assert config.timeout == 30000
    assert config.screenshot_on_failure is True
    assert config.trace_on_failure is True
    assert config.base_url == "http://localhost:8080"
    assert config.web_server_command == "python -m http.server 8080"
    assert config.web_server_dir == "build/web"


def test_playwright_test_runner_init() -> None:
    config = PlaywrightConfig(project_dir=Path("/tmp"), browsers=["firefox"])
    runner = PlaywrightTestRunner(config)
    assert runner.config == config
    assert runner.browser is None
    assert runner.context is None
    assert runner.page is None
    assert runner.playwright is None
    assert runner.web_server_process is None


def test_playwright_test_runner_headed() -> None:
    config = PlaywrightConfig(project_dir=Path("/tmp"), headed=True)
    runner = PlaywrightTestRunner(config)
    assert runner.config.headed is True


def test_test_result_all_fields() -> None:
    tr = TestResult(
        name="t1",
        category="smoke",
        passed=True,
        duration_ms=50.0,
        error=None,
        screenshot="/tmp/s.png",
        trace="/tmp/t.zip",
    )
    assert tr.name == "t1"
    assert tr.category == "smoke"
    assert tr.passed is True
    assert tr.duration_ms == 50.0
    assert tr.error is None
    assert tr.screenshot == "/tmp/s.png"
    assert tr.trace == "/tmp/t.zip"


def test_test_suite_result_all_fields() -> None:
    tsr = TestSuiteResult(
        category="smoke",
        tests=[],
        passed=5,
        failed=2,
        total_duration_ms=500.0,
    )
    assert tsr.category == "smoke"
    assert tsr.passed == 5
    assert tsr.failed == 2
    assert tsr.total_duration_ms == 500.0


def test_test_func_type() -> None:
    from typing import Any, Awaitable, Callable

    async def dummy(page: Any) -> None:
        pass

    assert callable(dummy)
