from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from ..executor.pytest_runner import TestRunResult

logger = logging.getLogger(__name__)


def _get_case_evals_file() -> Path:
    """
    Resolve docs/case_evals.md relative to the project root.

    Project root is assumed to be the parent of the `api_testgen` package.
    """
    # .../api-testgen/api_testgen/report/case_logger.py
    here = Path(__file__).resolve()
    project_root = here.parents[2]  # api_testgen/.. → project root

    docs_dir = project_root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    evals_file = docs_dir / "case_evals.md"
    if not evals_file.exists():
        evals_file.write_text(
            "# Real Case Evaluations – api-testgen\n\n",
            encoding="utf-8",
        )

    return evals_file


def append_case_evaluation(
    *,
    input_path: Path,
    input_mode: str,
    succeeded: bool,
    failure_step: Optional[str],
    failure_reason: Optional[str],
    case: Optional[Any],
    plan: Optional[Any],
    summary: Optional[Any],
    run_result: Optional[TestRunResult],
) -> None:
    """
    Append a human-readable evaluation block to docs/case_evals.md
    after each pipeline run.

    This is intentionally simple and non-technical so you can quickly scan
    real-world behavior and decide what to improve next.
    """
    try:
        evals_file = _get_case_evals_file()
    except Exception as exc:  # pragma: no cover
        logger.warning("Could not prepare case_evals.md: %s", exc)
        return

    now = datetime.now().isoformat(timespec="seconds")

    # Basic metadata
    case_id = getattr(case, "id", None) or "unknown"
    case_name = getattr(case, "name", "") or ""
    endpoint = ""
    if case is not None and getattr(case, "base_url", None) and getattr(case, "path", None):
        method_value = getattr(getattr(case, "method", None), "value", "")
        endpoint = f"{method_value} {case.base_url}{case.path}"

    overall_status = None
    if summary is not None:
        overall_status = getattr(summary, "overall_status", None)

    scenario_lines: list[str] = []
    if summary is not None:
        scenarios = getattr(summary, "scenarios", []) or []
        for idx, sc in enumerate(scenarios, start=1):
            sc_name = getattr(sc, "name", f"scenario_{idx}")
            sc_status = getattr(sc, "status", "unknown")
            icon = "✅" if sc_status == "passed" else "❌"
            scenario_lines.append(f"{idx}) {icon} {sc_name} – {sc_status}")

    status_text = "PASSED" if succeeded else "FAILED"

    if not succeeded:
        failure_step_text = failure_step or "unknown step"
        failure_reason_text = failure_reason or "no error message captured"
    else:
        failure_step_text = "n/a"
        failure_reason_text = ""

    lines: list[str] = []
    lines.append("\n---\n")
    lines.append(f"### Run: {now} – {case_id} ({input_mode})\n")
    lines.append(f"**Input file** : `{input_path}`")
    lines.append(f"**Status**     : {status_text}")
    if overall_status:
        lines.append(f"**Overall**    : {overall_status}")
    if endpoint:
        lines.append(f"**Endpoint**   : `{endpoint}`")
    lines.append(f"**Failure step** : {failure_step_text}")
    if not succeeded and failure_reason_text:
        lines.append(f"**Error**        : {failure_reason_text}")
    lines.append("")

    if scenario_lines:
        lines.append("#### Scenarios")
        lines.append("")
        lines.extend([f"- {line}" for line in scenario_lines])
        lines.append("")

    if run_result is not None:
        lines.append("#### Pytest")
        lines.append("")
        lines.append(f"- exit_code: {run_result.exit_code}")
        if run_result.exit_code != 0:
            # Trim stdout to last 40 lines max, to keep this file readable
            stdout_lines = (run_result.stdout or "").splitlines()
            tail = stdout_lines[-40:]
            lines.append("- stdout (trimmed):")
            lines.append("```")
            lines.extend(tail)
            lines.append("```")
        lines.append("")

    try:
        with evals_file.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines))
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to append to case_evals.md: %s", exc)
