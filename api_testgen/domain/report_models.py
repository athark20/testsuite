from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel

StatusType = Literal["passed", "failed", "warning"]


class AssertionReport(BaseModel):
    """Human-readable status of a single assertion."""

    description: str
    status: StatusType
    technical_detail: Optional[str] = None


class ScenarioReport(BaseModel):
    """Human-readable status of a single scenario."""

    name: str
    description: str
    status: StatusType
    what_was_done: str
    assertions: List[AssertionReport]
    failure_reason: Optional[str] = None


class TestRunSummary(BaseModel):
    """
    Aggregated report for a test case run, suitable for CLI output or logging.
    """

    test_case_id: str
    test_case_name: str
    overall_status: StatusType
    api_endpoint: str
    http_method: str
    scenarios: List[ScenarioReport]

    technical_exit_code: int
    technical_stdout: str
    technical_stderr: str
