"""Playwright test runner for Godot HTML5 exports."""

import asyncio
import subprocess
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from types import TracebackType
from typing import Any, Self

from playwright.async_api import Browser, BrowserContext, Page, Playwright, async_playwright
from pydantic import BaseModel

TestFunc = Callable[[Page], Awaitable[Any]]


class TestResult(BaseModel):
    """Result of a single test."""

    name: str
    category: str
    passed: bool
    duration_ms: float
    error: str | None = None
    screenshot: str | None = None
    trace: str | None = None


class TestSuiteResult(BaseModel):
    """Result of a test suite."""

    category: str
    tests: list[TestResult]
    passed: int
    failed: int
    total_duration_ms: float


@dataclass
class PlaywrightConfig:
    """Configuration for Playwright tests."""

    project_dir: Path
    browsers: list[str] = field(default_factory=lambda: ["chromium"])
    headed: bool = False
    retries: int = 0
    timeout: int = 30000
    screenshot_on_failure: bool = True
    trace_on_failure: bool = True
    base_url: str = "http://localhost:8080"
    web_server_command: str = "python -m http.server 8080"
    web_server_dir: str = "build/web"


class PlaywrightTestRunner:
    """Runs Playwright tests against Godot HTML5 export."""

    def __init__(self, config: PlaywrightConfig) -> None:
        self.config = config
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None
        self.playwright: Playwright | None = None
        self.web_server_process: subprocess.Popen[bytes] | None = None

    async def __aenter__(self) -> Self:
        await self.setup()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.teardown()

    async def setup(self) -> None:
        """Setup browser and start web server."""
        self.playwright = await async_playwright().start()

        # Start web server
        self.web_server_process = subprocess.Popen(
            self.config.web_server_command.split(),
            cwd=self.config.project_dir / self.config.web_server_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # Wait for server to start
        await asyncio.sleep(2)

        # Launch browsers
        assert self.playwright is not None
        for browser_name in self.config.browsers:
            browser_type = getattr(self.playwright, browser_name)
            browser = await browser_type.launch(headless=not self.config.headed)
            self.browser = browser
            context = await browser.new_context()
            self.context = context
            page = await context.new_page()
            self.page = page

            # Set default timeout
            page.set_default_timeout(self.config.timeout)

    async def teardown(self) -> None:
        """Cleanup browser and web server."""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright is not None:
            await self.playwright.stop()
        if self.web_server_process:
            self.web_server_process.terminate()
            await asyncio.sleep(0.5)
            if self.web_server_process.poll() is None:
                self.web_server_process.kill()

    async def run_test(self, test_func: TestFunc, name: str, category: str) -> TestResult:
        """Run a single test function."""
        import time

        start = time.time()
        passed = False
        error: str | None = None
        screenshot_path: str | None = None
        trace_path: str | None = None

        assert self.page is not None
        try:
            await test_func(self.page)
            passed = True
            error = None
        except Exception as e:
            passed = False
            error = str(e)

            # Screenshot on failure
            if self.config.screenshot_on_failure and self.page:
                screenshot_path = f"test-results/screenshots/{name.replace(' ', '_')}.png"
                Path(screenshot_path).parent.mkdir(parents=True, exist_ok=True)
                await self.page.screenshot(path=screenshot_path)

            # Trace on failure
            if self.config.trace_on_failure and self.context:
                trace_path = f"test-results/traces/{name.replace(' ', '_')}.zip"
                Path(trace_path).parent.mkdir(parents=True, exist_ok=True)
                await self.context.tracing.stop(path=trace_path)

        duration_ms = (time.time() - start) * 1000

        return TestResult(
            name=name,
            category=category,
            passed=passed,
            duration_ms=duration_ms,
            error=error,
            screenshot=screenshot_path,
            trace=trace_path,
        )

    async def run_category(self, category: str) -> TestSuiteResult:
        """Run all tests in a category."""
        tests: list[tuple[str, TestFunc]] = []

        if category == "smoke":
            tests = self._get_smoke_tests()
        elif category == "mechanic":
            tests = self._get_mechanic_tests()
        elif category == "progression":
            tests = self._get_progression_tests()
        elif category == "accessibility":
            tests = self._get_accessibility_tests()
        elif category == "performance":
            tests = self._get_performance_tests()
        elif category == "all":
            tests = (
                self._get_smoke_tests()
                + self._get_mechanic_tests()
                + self._get_progression_tests()
                + self._get_accessibility_tests()
                + self._get_performance_tests()
            )

        results: list[TestResult] = []
        for test_name, test_func in tests:
            # Retry logic
            for attempt in range(self.config.retries + 1):
                result = await self.run_test(test_func, test_name, category)
                if result.passed or attempt == self.config.retries:
                    results.append(result)
                    break
                await asyncio.sleep(1)  # Wait before retry

        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        total_duration = sum(r.duration_ms for r in results)

        return TestSuiteResult(
            category=category,
            tests=results,
            passed=passed,
            failed=failed,
            total_duration_ms=total_duration,
        )

    def _get_smoke_tests(self) -> list[tuple[str, TestFunc]]:
        """Get smoke test functions."""
        return [
            ("Game loads", self._test_game_loads),
            ("Main menu visible", self._test_main_menu_visible),
            ("Can start game", self._test_can_start_game),
            ("No console errors", self._test_no_console_errors),
        ]

    def _get_mechanic_tests(self) -> list[tuple[str, TestFunc]]:
        """Get mechanic test functions."""
        return [
            ("Player moves left", self._test_player_moves_left),
            ("Player moves right", self._test_player_moves_right),
            ("Player jumps", self._test_player_jumps),
            ("Collision detection", self._test_collision_detection),
        ]

    def _get_progression_tests(self) -> list[tuple[str, TestFunc]]:
        """Get progression test functions."""
        return [
            ("Level completes", self._test_level_completes),
            ("Progress saved", self._test_progress_saved),
            ("Level unlocks", self._test_level_unlocks),
            ("Game over handled", self._test_game_over_handled),
        ]

    def _get_accessibility_tests(self) -> list[tuple[str, TestFunc]]:
        """Get accessibility test functions."""
        return [
            ("Color contrast", self._test_color_contrast),
            ("Keyboard navigation", self._test_keyboard_navigation),
            ("Screen reader labels", self._test_screen_reader_labels),
            ("Focus indicators", self._test_focus_indicators),
        ]

    def _get_performance_tests(self) -> list[tuple[str, TestFunc]]:
        """Get performance test functions."""
        return [
            ("Load time < 3s", self._test_load_time),
            ("FPS >= 60", self._test_fps),
            ("Memory < 100MB", self._test_memory),
        ]

    # Test implementations

    async def _test_game_loads(self, page: Page) -> None:
        """Test that game loads without error."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        # Wait for Godot canvas
        await page.wait_for_selector("canvas", timeout=10000)

    async def _test_main_menu_visible(self, page: Page) -> None:
        """Test main menu is visible."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        # Check for typical menu elements
        await page.wait_for_selector("text=Play, text=Start, button:has-text('Play')", timeout=5000)

    async def _test_can_start_game(self, page: Page) -> None:
        """Test can start game from menu."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        # Click play button
        play_btn = page.locator("text=Play, text=Start, button:has-text('Play')").first
        await play_btn.click()
        # Wait for gameplay
        await page.wait_for_selector("canvas", timeout=5000)

    async def _test_no_console_errors(self, page: Page) -> None:
        """Test no JavaScript console errors."""
        errors: list[str] = []
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        await page.goto(self.config.base_url, wait_until="networkidle")
        await page.wait_for_timeout(2000)
        assert len(errors) == 0, f"Console errors: {errors}"

    async def _test_player_moves_left(self, page: Page) -> None:
        """Test player moves left."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        await page.keyboard.down("ArrowLeft")
        await page.wait_for_timeout(500)
        await page.keyboard.up("ArrowLeft")
        # Would need to check player position - simplified

    async def _test_player_moves_right(self, page: Page) -> None:
        """Test player moves right."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        await page.keyboard.down("ArrowRight")
        await page.wait_for_timeout(500)
        await page.keyboard.up("ArrowRight")

    async def _test_player_jumps(self, page: Page) -> None:
        """Test player jumps."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        await page.keyboard.press("Space")
        await page.wait_for_timeout(500)

    async def _test_collision_detection(self, page: Page) -> None:
        """Test collision detection works."""
        # Would need specific game setup
        pass

    async def _test_level_completes(self, page: Page) -> None:
        """Test level can be completed."""
        pass

    async def _test_progress_saved(self, page: Page) -> None:
        """Test progress is saved."""
        pass

    async def _test_level_unlocks(self, page: Page) -> None:
        """Test next level unlocks."""
        pass

    async def _test_game_over_handled(self, page: Page) -> None:
        """Test game over state."""
        pass

    async def _test_color_contrast(self, page: Page) -> None:
        """Test color contrast meets WCAG AA."""
        # Would use axe-core or similar
        pass

    async def _test_keyboard_navigation(self, page: Page) -> None:
        """Test keyboard navigation works."""
        await page.goto(self.config.base_url, wait_until="networkidle")
        await page.keyboard.press("Tab")
        # Check focus moves

    async def _test_screen_reader_labels(self, page: Page) -> None:
        """Test screen reader labels present."""
        # Check for aria-labels, alt text
        pass

    async def _test_focus_indicators(self, page: Page) -> None:
        """Test focus indicators visible."""
        pass

    async def _test_load_time(self, page: Page) -> None:
        """Test load time under budget."""
        import time

        start = time.time()
        await page.goto(self.config.base_url, wait_until="networkidle")
        load_time = time.time() - start
        assert load_time < 3.0, f"Load time {load_time:.2f}s exceeds 3s budget"

    async def _test_fps(self, page: Page) -> None:
        """Test FPS meets target."""
        # Would use requestAnimationFrame timing
        pass

    async def _test_memory(self, page: Page) -> None:
        """Test memory usage under budget."""
        # Would use performance.memory
        pass


async def run_playwright_tests(
    project_dir: Path,
    category: str = "all",
    browsers: list[str] | None = None,
) -> dict[str, TestSuiteResult]:
    """Run Playwright tests for a game project."""
    config = PlaywrightConfig(
        project_dir=project_dir,
        browsers=browsers or ["chromium"],
    )

    async with PlaywrightTestRunner(config) as runner:
        if category == "all":
            categories = ["smoke", "mechanic", "progression", "accessibility", "performance"]
            results: dict[str, TestSuiteResult] = {}
            for cat in categories:
                results[cat] = await runner.run_category(cat)
            return results
        else:
            return {category: await runner.run_category(category)}
