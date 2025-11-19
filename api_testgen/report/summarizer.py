from __future__ import annotations

from typing import Optional

from ..domain.models import ApiTestCase, ApiTestPlan
from ..domain.report_models import (
    AssertionReport,
    ScenarioReport,
    StatusType,
    TestRunSummary,
)
from ..executor.pytest_runner import TestRunResult


def _extract_first_assertion_message(stdout: str) -> Optional[str]:
    """
    Heuristically extract the first AssertionError message from pytest output.
    """
    for line in stdout.splitlines():
        stripped = line.strip()
        if stripped.startswith("E   AssertionError:"):
            return stripped.split("AssertionError:", 1)[1].strip()
    return None


def _overall_status_from_exit_code(code: int) -> StatusType:
    return "passed" if code == 0 else "failed"


def build_test_run_summary(
    case: ApiTestCase,
    plan: ApiTestPlan,
    run: TestRunResult,
) -> TestRunSummary:
    """Aggregate case + plan + pytest run into a TestRunSummary."""
    overall_status = _overall_status_from_exit_code(run.exit_code)
    api_endpoint = f"{case.base_url}{case.path}"

    failure_msg = None
    if overall_status != "passed":
        failure_msg = _extract_first_assertion_message(run.stdout)
        if not failure_msg:
            failure_msg = (
                "Tests failed but no assertion message could be extracted. "
                "Check technical stdout/stderr."
            )

    scenarios: list[ScenarioReport] = []

    for scenario in plan.scenarios:
        scenario_status: StatusType = overall_status
        what = (
            f"Called {case.method.value} {api_endpoint} "
            f"with overrides: {scenario.request_overrides}"
        )

        assertions = [
            AssertionReport(
                description=a.description,
                status=scenario_status,
                technical_detail=str(a.details),
            )
            for a in scenario.assertions
        ]

        s_report = ScenarioReport(
            name=scenario.name,
            description=scenario.description,
            status=scenario_status,
            what_was_done=what,
            assertions=assertions,
            failure_reason=(failure_msg if scenario_status != "passed" else None),
        )
        scenarios.append(s_report)

    return TestRunSummary(
        test_case_id=case.id,
        test_case_name=case.name,
        overall_status=overall_status,
        api_endpoint=api_endpoint,
        http_method=case.method.value,
        scenarios=scenarios,
        technical_exit_code=run.exit_code,
        technical_stdout=run.stdout,
        technical_stderr=run.stderr,
    )
