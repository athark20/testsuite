# tests/test_pytest_renderer.py
from __future__ import annotations

from types import ModuleType
from typing import Any, Dict

import types

from api_testgen.domain.models import (
    ApiTestCase,
    ApiTestPlan,
    HttpMethod,
    RequestParams,
    TestAssertion,
    TestScenario,
)
from api_testgen.generator.pytest_renderer import render_pytest_file


class DummyResponse:
    """Simple fake `requests` response for testing generated code."""

    def __init__(self, status_code: int, json_body: Dict[str, Any]) -> None:
        self.status_code = status_code
        self._json_body = json_body
        self.headers = {"Content-Type": "application/json"}

    def json(self) -> Dict[str, Any]:
        return self._json_body


def _build_simple_case_and_plan() -> tuple[ApiTestCase, ApiTestPlan]:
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
            ),
            TestAssertion(
                type="json_field_exists",
                description="JSON has id and name",
                details={"fields": ["id", "name"]},
            ),
            TestAssertion(
                type="json_field_type",
                description="id is int",
                details={"field": "id", "expected_type": "int"},
            ),
            TestAssertion(
                type="json_field_type",
                description="name is str",
                details={"field": "name", "expected_type": "str"},
            ),
        ],
    )

    plan = ApiTestPlan(
        test_case_id=case.id,
        scenarios=[scenario],
    )
    return case, plan


def test_render_pytest_file_contains_expected_bits() -> None:
    """Basic sanity check: generated code mentions requests, BASE_CASE, and our scenario."""
    case, plan = _build_simple_case_and_plan()
    code = render_pytest_file(plan, case)

    assert "import requests" in code
    assert "BASE_CASE" in code
    assert "test_get_user_200_valid_user" in code
    assert "requests.request" in code
    assert "jsonplaceholder.typicode.com" in code
    assert "/users/{id}" in code


def test_generated_test_function_executes_successfully() -> None:
    """
    Execute the generated test function in an isolated module, with
    requests.request mocked to return a known response.
    """
    case, plan = _build_simple_case_and_plan()
    code = render_pytest_file(plan, case)

    # Create a dummy module to exec into
    module = ModuleType("generated_tests")

    # Fake requests.request
    def fake_request(method: str, url: str, params=None, headers=None) -> DummyResponse:
        assert method == "GET"
        assert "https://jsonplaceholder.typicode.com" in url
        assert "/users/1" in url
        return DummyResponse(
            status_code=200,
            json_body={"id": 1, "name": "Alice"},
        )

    # Attach fake requests module
    fake_requests = types.SimpleNamespace(request=fake_request)
    module.requests = fake_requests  # type: ignore[attr-defined]

    # Exec code
    exec(code, module.__dict__)

    # Find the generated test function
    fn_name = "test_get_user_200_valid_user"
    assert hasattr(module, fn_name), "Generated test function was not defined"
    fn = getattr(module, fn_name)

    # If the assertions inside fail, this will raise AssertionError and the test will fail
    fn()
