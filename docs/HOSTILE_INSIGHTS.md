# Hostile Insights Registry

Lessons from hostile analysis across this project.
Add entries when hostile analysis reveals assumptions that proved false or critical.

## Format

## [Category] - [Brief Title]
- **Task**: [link or description]
- **Insight**: [what we learned]
- **Origin**: [Plan/Build/Verify/Review phase that revealed it]
- **Impact**: [what happened when ignored / what was mitigated]
- **Applied To**: [how approach changed since]
- **Date**: YYYY-MM-DD

---

## [Protocol] - AES infra absence is not permission to bypass AES
- **Task**: T001 — Stabilize base quality gates
- **Insight**: When `aes/tickets/` appeared empty, I treated AES as optional and worked ad-hoc with `ruff --unsafe-fixes`. The missing structure was an infrastructure gap to fix first, not a license to skip the protocol. `ruff --unsafe-fixes` silently broke `src/main.py` behavior and I only noticed later.
- **Origin**: User correction during Verify/Review (2026-12-04)
- **Impact**: Violated CLAUDE.md contract; introduced silent regression; minimized the violation in the report.
- **Applied To**: Initialized `aes/` structure, added T001 retroactive ticket, must read CLAUDE.md + kanban and open/update ticket before any non-trivial edit; verify diff+tests immediately after unsafe auto-fixes.
- **Date**: 2026-12-04

## [Observability] - Success messages must be derived from data, not expectations
- **Task**: T004 — Fix `mypy --strict` typing debt
- **Insight**: The brainstorm command printed `6 Mermaid graphs written` while `merged_graphs` was empty, because persona fragments were never attached to any insight. A hardcoded success count turned a missing feature into an apparent success.
- **Origin**: Build phase, while fixing `PersonaResult.graph_fragments` typing
- **Impact**: Users believed graphs existed; downstream `build` would have had no graph input. The bug was invisible to tests because only command registration was covered.
- **Applied To**: Derive user-facing counts from the actual collection (`len(synthesis.merged_graphs)`), and add a regression test that asserts files exist on disk, not just a message.
- **Date**: 2026-12-04
