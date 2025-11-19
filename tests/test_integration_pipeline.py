# tests/test_integration_pipeline.py
from __future__ import annotations

from pathlib import Path

import pytest

from api_testgen.config import settings
from api_testgen.executor.pytest_runner import run_pytest_on_file
from api_testgen.generator.pytest_renderer import render_pytest_file
from api_testgen.llm.planner_agent import ApiTestPlannerAgent
from api_testgen.llm.spec_extractor_agent import JiraLikeSpecExtractor


@pytest.mark.integration
def test_end_to_end_jira_like_pipeline(tmp_path: Path) -> None:
    """
    Full pipeline test:
    Jira-style text -> extractor -> planner -> codegen -> pytest -> pass.

    This requires a valid OpenAI API key and live HTTP access.
    """
    if not settings.openai_api_key:
        pytest.skip("API_TESTGEN_OPENAI_API_KEY not set; skipping integration test")

    jira_like_text = """
Test Case ID: GET-USER-200
Title: Get user returns 200 for valid id

Preconditions:
- JSONPlaceholder API is available.
- User with id=1 exists.

Steps:
1. Send a GET request to https://jsonplaceholder.typicode.com/users/1
2. Observe the response status code and body.

Expected Result:
- Status code is 200.
- Response JSON contains fields: id, name, username, email.
- 'id' is an integer, 'name' and 'username' and 'email' are strings.
""".strip()

    # STEP 1: Extract structured API test case
    extractor = JiraLikeSpecExtractor()
    case = extractor.extract_from_text(jira_like_text, fallback_id="GET-USER-200")

    # STEP 2: Plan scenarios and assertions
    planner = ApiTestPlannerAgent()
    plan = planner.plan(case)

    # STEP 3: Generate pytest code
    test_file_path = tmp_path / "test_generated_integration.py"
    code = render_pytest_file(plan, case)
    test_file_path.write_text(code, encoding="utf-8")

    # STEP 4: Run pytest on generated code
    run_result = run_pytest_on_file(test_file_path)

    assert (
        run_result.exit_code == 0
    ), f"Generated tests failed.\nstdout:\n{run_result.stdout}\nstderr:\n{run_result.stderr}"
