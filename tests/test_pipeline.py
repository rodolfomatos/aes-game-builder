"""Coverage boost - aes/pipeline.py (T020)."""

from pathlib import Path

from aes_game.aes.pipeline import (
    AESPipeline,
    Phase,
    PhaseResult,
    PhaseStatus,
)


def test_phase_enum() -> None:
    assert Phase.PLAN == "plan"
    assert Phase.BUILD == "build"
    assert Phase.VERIFY == "verify"
    assert Phase.REVIEW == "review"
    assert Phase.LEARN == "learn"


def test_phase_status_enum() -> None:
    assert PhaseStatus.PENDING == "pending"
    assert PhaseStatus.IN_PROGRESS == "in-progress"
    assert PhaseStatus.DONE == "done"
    assert PhaseStatus.BLOCKED == "blocked"


def test_phase_result_creation() -> None:
    result = PhaseResult(
        phase=Phase.PLAN,
        status=PhaseStatus.DONE,
        output_file=Path("/tmp/plan.md"),
        errors=["error1"],
        warnings=["warning1"],
        metadata={"key": "value"},
    )
    assert result.phase == Phase.PLAN
    assert result.status == PhaseStatus.DONE
    assert result.output_file == Path("/tmp/plan.md")
    assert result.errors == ["error1"]
    assert result.warnings == ["warning1"]
    assert result.metadata == {"key": "value"}


def test_pipeline_init(tmp_path: Path) -> None:
    pipeline = AESPipeline(tmp_path)
    assert pipeline.project_dir == tmp_path
    assert pipeline.aes_dir == tmp_path / "aes"
    assert pipeline.tickets_dir == tmp_path / "aes" / "tickets"
    assert pipeline.kanban_file == tmp_path / "aes" / "kanban.md"
    assert pipeline.current_ticket is None


def test_get_current_ticket_no_file(tmp_path: Path) -> None:
    pipeline = AESPipeline(tmp_path)
    result = pipeline.get_current_ticket()
    assert result is None


def test_get_current_ticket_with_file(tmp_path: Path) -> None:
    aes_dir = tmp_path / "aes"
    aes_dir.mkdir(parents=True)
    kanban = aes_dir / "kanban.md"
    kanban.write_text("current_ticket: T001\nother: value\n", encoding="utf-8")

    pipeline = AESPipeline(tmp_path)
    result = pipeline.get_current_ticket()
    assert result == "T001"


def test_set_current_ticket(tmp_path: Path) -> None:
    aes_dir = tmp_path / "aes"
    aes_dir.mkdir(parents=True)
    kanban = aes_dir / "kanban.md"
    kanban.write_text("current_ticket: T000\n", encoding="utf-8")

    pipeline = AESPipeline(tmp_path)
    pipeline.set_current_ticket("T001")

    assert pipeline.current_ticket == "T001"
    content = kanban.read_text()
    assert "current_ticket: T001" in content


def _setup_pipeline(tmp_path: Path) -> AESPipeline:
    aes_dir = tmp_path / "aes"
    tickets_dir = aes_dir / "tickets"
    tickets_dir.mkdir(parents=True, exist_ok=True)
    return AESPipeline(tmp_path)


def test_run_phase_blocked(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.BUILD, "T001")
    assert result.status == PhaseStatus.BLOCKED
    assert "Previous phase plan not complete" in result.errors[0]


def test_run_phase_not_blocked_with_force(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.BUILD, "T001", force=True)
    assert result.status == PhaseStatus.IN_PROGRESS


def test_run_all_phases_blocked(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    results = pipeline.run_all_phases("T001")
    # PLAN runs first (creates file), BUILD is blocked because plan is IN_PROGRESS not DONE
    assert len(results) == 2
    assert results[0].status == PhaseStatus.IN_PROGRESS
    assert results[1].status == PhaseStatus.BLOCKED


def test_run_plan_creates_file(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.PLAN, "T001", force=True)
    assert result.status == PhaseStatus.IN_PROGRESS
    assert result.output_file is not None
    assert result.output_file.exists()


def test_run_build_creates_file(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.BUILD, "T001", force=True)
    assert result.status == PhaseStatus.IN_PROGRESS
    assert result.output_file is not None
    assert result.output_file.exists()


def test_run_verify_creates_file(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.VERIFY, "T001", force=True)
    # VERIFY calls _run_quality_gates which may return False without pytest
    assert result.status in (PhaseStatus.DONE, PhaseStatus.BLOCKED)
    assert result.output_file is not None
    assert result.output_file.exists()


def test_run_review_creates_file(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.REVIEW, "T001", force=True)
    assert result.status == PhaseStatus.IN_PROGRESS
    assert result.output_file is not None
    assert result.output_file.exists()


def test_run_learn_creates_file(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    result = pipeline.run_phase(Phase.LEARN, "T001", force=True)
    assert result.status == PhaseStatus.IN_PROGRESS
    assert result.output_file is not None
    assert result.output_file.exists()


def test_is_phase_done(tmp_path: Path) -> None:
    pipeline = _setup_pipeline(tmp_path)
    # Create phase file with "done" status
    phase_file = tmp_path / "T001-plan.md"
    phase_file.write_text("status: done\n", encoding="utf-8")
    result = pipeline._is_phase_done(phase_file)
    assert result is True

    # Create phase file with "pending" status
    phase_file.write_text("status: pending\n", encoding="utf-8")
    result = pipeline._is_phase_done(phase_file)
    assert result is False


def test_run_quality_gates(tmp_path: Path) -> None:
    pipeline = AESPipeline(tmp_path)
    result = pipeline._run_quality_gates()
    # Should return a bool
    assert isinstance(result, bool)
