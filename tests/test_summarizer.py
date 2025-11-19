# tests/test_summarizer.py
from __future__ import annotations

from pathlib import Path

from api_testgen.domain.models import (
    ApiTestCase,
    ApiTestPlan,
    HttpMethod,
    RequestParams,
    TestAssertion,
    TestScenario,
)
from api_testgen.executor.pytest_runner import TestRunResult
from api_testgen.report.summarizer import build_test_run_summary


def _build_case_and_plan_for_summary() -> tuple[ApiTestCase, ApiTestPlan]:
    case = ApiTestCase(
        id="get_user_200",
        name="Get user returns 200",
        description="Simple test case",
        base_url="https://jsonplaceholder.typicode.com",
        path="/users/{id}",
        method=HttpMethod.GET,
        params=RequestParams(path={"id": 1}),
        expected_status=200,
        json_required_fields=["id", "name"],
        json_field_types={"id": "int", "name": "str"},
    )

    scenario = TestScenario(
        name="valid_user",
        description="Valid user id returns 200 and correct JSON fields",
        request_overrides={"path": {"id": 1}},
        assertions=[
            TestAssertion(
                type="status",
                description="Status should be 200",
                details={"expected": 200},
            )
        ],
    )

    plan = ApiTestPlan(
        test_case_id=case.id,
        scenarios=[scenario],
    )
    return case, plan


def test_build_test_run_summary_passed() -> None:
    """Exit code 0 should lead to 'passed' overall status."""
    case, plan = _build_case_and_plan_for_summary()

    run = TestRunResult(
        exit_code=0,
        stdout=".  [100%]\n1 passed in 0.10s\n",
        stderr="",
        test_file_path=Path("dummy.py"),
    )

    summary = build_test_run_summary(case, plan, run)

    assert summary.overall_status == "passed"
    assert summary.test_case_id == case.id
    assert len(summary.scenarios) == 1
    scenario_report = summary.scenarios[0]
    assert scenario_report.status == "passed"
    assert scenario_report.failure_reason is None
    assert "jsonplaceholder.typicode.com" in summary.api_endpoint


def test_build_test_run_summary_failed_extracts_reason() -> None:
    """Non-zero exit code should lead to 'failed' and try to extract the AssertionError."""
    case, plan = _build_case_and_plan_for_summary()

    stdout = """
_____________________ test_get_user_200_valid_user ______________________

E   AssertionError: Expected status 200 but got 500. URL: https://jsonplaceholder.typicode.com/users/1
"""

    run = TestRunResult(
        exit_code=1,
        stdout=stdout,
        stderr="some internal error\n",
        test_file_path=Path("dummy.py"),
    )

    summary = build_test_run_summary(case, plan, run)

    assert summary.overall_status == "failed"
    scenario_report = summary.scenarios[0]
    assert scenario_report.status == "failed"
    assert scenario_report.failure_reason is not None
    assert "Expected status 200 but got 500" in scenario_report.failure_reason
    assert "jsonplaceholder.typicode.com" in scenario_report.failure_reason
