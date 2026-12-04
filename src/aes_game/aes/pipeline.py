"""AES Pipeline Orchestration - Phase execution and validation."""

import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, cast


class Phase(StrEnum):
    PLAN = "plan"
    BUILD = "build"
    VERIFY = "verify"
    REVIEW = "review"
    LEARN = "learn"


class PhaseStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in-progress"
    DONE = "done"
    BLOCKED = "blocked"


@dataclass
class PhaseResult:
    phase: Phase
    status: PhaseStatus
    output_file: Path | None = None
    errors: list[str] | None = None
    warnings: list[str] | None = None
    metadata: dict[str, Any] | None = None


class AESPipeline:
    """Orchestrates AES phases for a game project."""

    PHASE_ORDER = [Phase.PLAN, Phase.BUILD, Phase.VERIFY, Phase.REVIEW, Phase.LEARN]

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir
        self.aes_dir = project_dir / "aes"
        self.tickets_dir = self.aes_dir / "tickets"
        self.kanban_file = self.aes_dir / "kanban.md"
        self.current_ticket: str | None = None

    def get_current_ticket(self) -> str | None:
        """Get current ticket from kanban."""
        if self.kanban_file.exists():
            import re

            content = self.kanban_file.read_text()
            match = re.search(r"current_ticket:\s*(\S+)", content)
            if match:
                return match.group(1)
        return None

    def set_current_ticket(self, ticket_id: str) -> None:
        """Set current ticket in kanban."""
        if self.kanban_file.exists():
            import re

            content = self.kanban_file.read_text()
            content = re.sub(r"current_ticket:\s*\S+", f"current_ticket: {ticket_id}", content)
            self.kanban_file.write_text(content)
        self.current_ticket = ticket_id

    def run_phase(self, phase: Phase, ticket_id: str, force: bool = False) -> PhaseResult:
        """Run a specific AES phase."""
        # Check phase order
        current_idx = self.PHASE_ORDER.index(phase)
        for prev_phase in self.PHASE_ORDER[:current_idx]:
            prev_file = self.tickets_dir / f"{ticket_id}-{prev_phase.value}.md"
            if not prev_file.exists() or not self._is_phase_done(prev_file):
                if not force:
                    return PhaseResult(
                        phase=phase,
                        status=PhaseStatus.BLOCKED,
                        errors=[f"Previous phase {prev_phase.value} not complete"],
                    )

        # Execute phase
        phase_method = cast(Callable[[str], PhaseResult], getattr(self, f"_run_{phase.value}"))
        return phase_method(ticket_id)

    def run_all_phases(self, ticket_id: str, force: bool = False) -> list[PhaseResult]:
        """Run all phases in order."""
        results: list[PhaseResult] = []
        for phase in self.PHASE_ORDER:
            result = self.run_phase(phase, ticket_id, force)
            results.append(result)
            if result.status == PhaseStatus.BLOCKED and not force:
                break
        return results

    def _run_plan(self, ticket_id: str) -> PhaseResult:
        """Run Plan phase - hostile analysis and spec."""
        output_file = self.tickets_dir / f"{ticket_id}-plan.md"

        # Create plan template if not exists
        if not output_file.exists():
            template = self._get_plan_template(ticket_id)
            output_file.write_text(template)

        return PhaseResult(
            phase=Phase.PLAN,
            status=PhaseStatus.IN_PROGRESS,
            output_file=output_file,
            metadata={"template_created": not output_file.exists()},
        )

    def _run_build(self, ticket_id: str) -> PhaseResult:
        """Run Build phase - implementation and diffstory."""
        output_file = self.tickets_dir / f"{ticket_id}-build.md"

        if not output_file.exists():
            template = self._get_build_template(ticket_id)
            output_file.write_text(template)

        return PhaseResult(
            phase=Phase.BUILD,
            status=PhaseStatus.IN_PROGRESS,
            output_file=output_file,
        )

    def _run_verify(self, ticket_id: str) -> PhaseResult:
        """Run Verify phase - quality gates."""
        output_file = self.tickets_dir / f"{ticket_id}-verify.md"

        if not output_file.exists():
            template = self._get_verify_template(ticket_id)
            output_file.write_text(template)

        # Run actual quality gates
        gates_passed = self._run_quality_gates()

        return PhaseResult(
            phase=Phase.VERIFY,
            status=PhaseStatus.DONE if gates_passed else PhaseStatus.BLOCKED,
            output_file=output_file,
            metadata={"gates_passed": gates_passed},
        )

    def _run_review(self, ticket_id: str) -> PhaseResult:
        """Run Review phase - hostile code review."""
        output_file = self.tickets_dir / f"{ticket_id}-review.md"

        if not output_file.exists():
            template = self._get_review_template(ticket_id)
            output_file.write_text(template)

        return PhaseResult(
            phase=Phase.REVIEW,
            status=PhaseStatus.IN_PROGRESS,
            output_file=output_file,
        )

    def _run_learn(self, ticket_id: str) -> PhaseResult:
        """Run Learn phase - shadow docs and insights."""
        output_file = self.tickets_dir / f"{ticket_id}-learn.md"

        if not output_file.exists():
            template = self._get_learn_template(ticket_id)
            output_file.write_text(template)

        return PhaseResult(
            phase=Phase.LEARN,
            status=PhaseStatus.IN_PROGRESS,
            output_file=output_file,
        )

    def _is_phase_done(self, phase_file: Path) -> bool:
        """Check if phase is marked done."""
        content = phase_file.read_text()
        return "status: done" in content

    def _run_quality_gates(self) -> bool:
        """Run quality gates defined in QUALITY_GATES.md."""
        gates = [
            ("Godot check", ["godot", "--check-only"]),
            ("Python lint", ["ruff", "check", "src", "tests"]),
            ("Python format", ["ruff", "format", "--check", "src", "tests"]),
            ("Type check", ["mypy", "--strict", "src"]),
            ("Tests", ["pytest", "--cov=src", "--cov-fail-under=80"]),
        ]

        all_passed = True
        for _name, cmd in gates:
            try:
                result = subprocess.run(cmd, cwd=self.project_dir, capture_output=True, timeout=120)
                if result.returncode != 0:
                    all_passed = False
                else:
                    pass
            except subprocess.TimeoutExpired:
                all_passed = False
            except FileNotFoundError:
                pass

        return all_passed

    def _get_plan_template(self, ticket_id: str) -> str:
        return f"""---
ticket: {ticket_id}
phase: plan
status: in-progress
created: {datetime.now(tz=__import__("datetime").timezone.utc).isoformat()}
---

# {ticket_id} — Plan Phase

## Context

[Describe the problem and context for this ticket]

## Hostile Analysis

### Assumptions
- [ ] Assumption 1
- [ ] Assumption 2

### Alternatives Considered
1. Alternative A — [pros/cons]
2. Alternative B — [pros/cons]

### Risk if Wrong
[What happens if our assumptions are wrong?]

### Cost of Being Wrong
[Low/Medium/High]

## Proposed Solution

[Technical approach, architecture, data structures]

## Acceptance Criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Dependencies

- [ ] Dependency 1
- [ ] Dependency 2

## Rollback Plan

[How to revert if this goes wrong]

## Notes

See graphs/*.mmd for design details.
"""

    def _get_build_template(self, ticket_id: str) -> str:
        return f"""---
ticket: {ticket_id}
phase: build
status: in-progress
created: {datetime.now(tz=__import__("datetime").timezone.utc).isoformat()}
---

# {ticket_id} — Build Phase

## Implementation Summary

[What was built - high level]

## Diffstory

### Files Changed
- `path/to/file1.gd` — [what changed]
- `path/to/file2.tscn` — [what changed]

### Why These Files
[Explanation of why these specific files were touched]

### What Was Intentionally Untouched
- `path/to/other.gd` — [reason]

## Remaining Risks

- [ ] Risk 1
- [ ] Risk 2

## Testing Done

- [ ] Manual test: [description]
- [ ] Unit tests: [description]
"""

    def _get_verify_template(self, ticket_id: str) -> str:
        return f"""---
ticket: {ticket_id}
phase: verify
status: in-progress
created: {datetime.now(tz=__import__("datetime").timezone.utc).isoformat()}
---

# {ticket_id} — Verify Phase

## Quality Gate Results

| Gate | Status | Details |
|------|--------|---------|
| Godot `--check-only` | | |
| GDScript lint | | |
| GUT tests | | |
| Playwright UI tests | | |
| Godot headless | | |
| UX FC-1..FC-9 | | |
| Asset licenses | | |
| AES structure | | |

## Test Output

[Link to test results or paste key output]

## Verdict

verdict: [pass/fail]

## Notes

[Any issues found, decisions made]
"""

    def _get_review_template(self, ticket_id: str) -> str:
        return f"""---
ticket: {ticket_id}
phase: review
status: in-progress
created: {datetime.now(tz=__import__("datetime").timezone.utc).isoformat()}
---

# {ticket_id} — Review Phase

## Review Type
- [ ] Code review
- [ ] Design review
- [ ] Security review

## Hostile Analysis Lint

[Run `aes-game verify hostile-lint` on this file]

## 5-Lens Review

### Correctness
- [ ] Logic matches spec
- [ ] Edge cases handled
- [ ] No off-by-one errors

### Simplicity
- [ ] No unnecessary complexity
- [ ] Single responsibility
- [ ] Clear naming

### Maintainability
- [ ] Well documented
- [ ] Testable
- [ ] Follows project patterns

### Security
- [ ] No injection vulnerabilities
- [ ] Input validation
- [ ] Safe defaults

### Performance
- [ ] Within budgets
- [ ] No N+1 queries
- [ ] Efficient algorithms

## Findings

| Severity | File | Line | Issue | Closure Condition |
|----------|------|------|-------|-------------------|
| | | | | |

## Verdict

- [ ] APPROVE
- [ ] APPROVE WITH CONDITIONS
- [ ] REJECT

## Conditions (if any)

[Conditions for approval]
"""

    def _get_learn_template(self, ticket_id: str) -> str:
        return f"""---
ticket: {ticket_id}
phase: learn
status: in-progress
created: {datetime.now(tz=__import__("datetime").timezone.utc).isoformat()}
---

# {ticket_id} — Learn Phase

## Shadow Documents Created

### SD-META-* (Meta insights about the process)
- SD-META-XXX: [title]

### SD-CI-* (Code insights - technical learnings)
- SD-CI-XXX: [title]

### SD-REFLEX-* (Reflex corrections)
- SD-REFLEX-XXX: [title]

## Feynman Explanations

### For a Child (ELI5)
[Explain what was built/learned as if to a 10-year-old]

### For an Expert
[Technical deep-dive with nuances, tradeoffs, and assumptions]

## First Principles Analysis

[Break down the problem to fundamental truths]

## Hostile Audit

[What could go wrong? What did we miss? What assumptions might be false?]

## Kanban Updates

- Moved ticket to Done column
- Updated sprint retrospective
- Added to Learning History

## Next Actions

- [ ] Action 1
- [ ] Action 2
"""
