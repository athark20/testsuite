from __future__ import annotations

import re
from textwrap import dedent
from typing import List

from ..domain.models import ApiTestCase, ApiTestPlan


PY_TYPE_MAP = {
    "int": "int",
    "str": "str",
    "float": "float",
    "bool": "bool",
    "object": "dict",
    "array": "list",
}


def slugify_identifier(value: str) -> str:
    """
    Turn an arbitrary string (id, scenario name) into a valid Python identifier fragment.

    - Lowercase
    - Replace non [0-9a-zA-Z_] with '_'
    - Collapse multiple '_'
    - Strip leading/trailing '_'
    - Prefix with 'case_' if it starts with a digit or becomes empty
    """
    s = value.lower()
    s = re.sub(r"[^0-9a-zA-Z_]+", "_", s)
    s = re.sub(r"_+", "_", s)
    s = s.strip("_")
    if not s:
        s = "case"
    if s[0].isdigit():
        s = "case_" + s
    return s


def _render_base_case(case: ApiTestCase) -> str:
    """Render the BASE_CASE dict with base_url, path, method, and default params."""
    base = {
        "base_url": case.base_url,
        "path": case.path,
        "method": case.method.value,
        "params": {
            "path": case.params.path,
            "query": case.params.query,
            "headers": case.params.headers,
        },
    }
    return f"BASE_CASE = {base!r}\n"


def _render_common_prelude(test_name: str, overrides: dict) -> List[str]:
    """
    Shared prelude for each generated test:
    - copies BASE_CASE
    - merges overrides into path/query/headers
    - executes the HTTP request
    - parses JSON body (if any)
    """
    lines: List[str] = []

    lines.append("")
    lines.append(f"def {test_name}():")
    lines.append("    case = BASE_CASE.copy()")
    lines.append("    base_url = case['base_url']")
    lines.append("    path = case['path']")
    lines.append("    method = case['method']")
    lines.append("    params = case.get('params', {})")
    lines.append("    path_params = dict(params.get('path', {}))")
    lines.append("    query_params = dict(params.get('query', {}))")
    lines.append("    headers = dict(params.get('headers', {}))")
    lines.append("")
    lines.append(f"    overrides = {overrides!r}")
    lines.append("    for lvl, mapping in overrides.items():")
    lines.append("        if lvl == 'path':")
    lines.append("            path_params.update(mapping)")
    lines.append("        elif lvl == 'query':")
    lines.append("            query_params.update(mapping)")
    lines.append("        elif lvl == 'headers':")
    lines.append("            headers.update(mapping)")
    lines.append("")
    lines.append("    path = path.format(**path_params)")
    lines.append("    url = base_url.rstrip('/') + path")
    lines.append("")
    lines.append("    response = requests.request(method, url, params=query_params, headers=headers)")
    lines.append("    content_type = response.headers.get('Content-Type', '')")
    lines.append("    if 'application/json' in content_type:")
    lines.append("        try:")
    lines.append("            body = response.json()")
    lines.append("        except Exception as e:")
    lines.append("            raise AssertionError(")
    lines.append("                f'Expected JSON response but failed to decode: {e}. '")
    lines.append("                f'Status: {response.status_code}, Text: {response.text[:500]!r}'")
    lines.append("            )")
    lines.append("    else:")
    lines.append("        body = None")
    lines.append("")
    return lines


def _render_status_assertion(status: int) -> List[str]:
    return [
        f"    assert response.status_code == {status}, ("
        f"f\"Expected status {status} but got {{response.status_code}}. URL: {{url}}\")"
    ]


def _render_json_presence_assertion() -> List[str]:
    return [
        "    assert body is not None, "
        "\"Expected JSON body but got None or non-JSON response.\""
    ]


def _render_field_exists_assertions(fields: List[str]) -> List[str]:
    """
    Render assertions for json_field_exists:
    - If body is a list and non-empty → check keys on the FIRST element.
    - If body is a dict → check keys on the dict.
    - Otherwise → raise with a clear error.
    """
    lines: List[str] = []
    lines.append("    # Ensure we are checking fields on an object, not directly on a list")
    lines.append("    keys_source = body[0] if isinstance(body, list) and body else body")
    lines.append("    if not isinstance(keys_source, dict):")
    lines.append("        raise AssertionError(")
    lines.append("            f\"Expected JSON object or list of objects, but got {type(body)}.\"")
    lines.append("        )")
    for field in fields:
        lines.append(
            f"    assert {field!r} in keys_source, "
            f"f\"Expected field {field!r} in response JSON, but it was missing. "
            f"Keys: {{list(keys_source.keys())}}\""
        )
    return lines


def _render_field_type_assertion(field: str, expected_type: str) -> List[str]:
    """
    Render assertions for json_field_type:
    - Same list-vs-dict handling as json_field_exists.
    """
    py_type = PY_TYPE_MAP.get(expected_type, "object")
    lines: List[str] = []
    lines.append("    # Check type for a specific field, handling list-of-objects responses")
    lines.append("    value_source = body[0] if isinstance(body, list) and body else body")
    lines.append("    if not isinstance(value_source, dict):")
    lines.append("        raise AssertionError(")
    lines.append("            f\"Expected JSON object or list of objects, but got {type(body)}.\"")
    lines.append("        )")
    lines.append(
        f"    assert {field!r} in value_source, "
        f"f\"Expected field {field!r} to be present for type check. "
        f"Keys: {{list(value_source.keys())}}\""
    )
    lines.append(
        f"    assert isinstance(value_source[{field!r}], {py_type}), "
        f"f\"Expected field {field!r} to be of type {py_type}, "
        f"but got {{type(value_source[{field!r}])}}.\""
    )
    return lines


def _render_custom_assertion(expression: str) -> List[str]:
    """
    Render a placeholder for a custom assertion in plain English.
    You can later translate this into concrete checks if needed.
    """
    return [
        f"    # Custom expectation (not enforced programmatically): {expression!r}"
    ]


def _render_assertions_for_scenario(plan: ApiTestPlan, index: int) -> List[str]:
    scenario = plan.scenarios[index]
    lines: List[str] = []

    # Status assertion first if present
    for assertion in scenario.assertions:
        if assertion.type == "status":
            expected = assertion.details.get("expected")
            if expected is not None:
                lines.extend(_render_status_assertion(expected))
            break

    # JSON presence if there are JSON-based checks
    has_json_checks = any(
        a.type in ("json_field_exists", "json_field_type") for a in scenario.assertions
    )
    if has_json_checks:
        lines.extend(_render_json_presence_assertion())

    # Other assertions
    for assertion in scenario.assertions:
        if assertion.type == "status":
            continue
        elif assertion.type == "json_field_exists":
            fields = assertion.details.get("fields", []) or []
            if fields:
                lines.extend(_render_field_exists_assertions(fields))
        elif assertion.type == "json_field_type":
            field = assertion.details.get("field")
            expected_type = assertion.details.get("expected_type")
            if field and expected_type:
                lines.extend(_render_field_type_assertion(field, expected_type))
        elif assertion.type == "custom":
            expr = assertion.details.get("expression", "")
            if expr:
                lines.extend(_render_custom_assertion(expr))

    return lines


def render_pytest_file(plan: ApiTestPlan, case: ApiTestCase) -> str:
    """
    Render a complete pytest module as a string for the given plan and case.

    - One BASE_CASE shared across tests.
    - One test function per scenario in the plan.
    - Assertions respect list-vs-dict responses to avoid silly failures when
      the API returns a list of objects instead of a single object.
    """
    parts: List[str] = []

    # Module header
    parts.append(
        dedent(
            """\
            import requests

            """
        )
    )

    # BASE_CASE
    parts.append(_render_base_case(case))

    # One test per scenario
    for idx, scenario in enumerate(plan.scenarios):
        case_slug = slugify_identifier(case.id)
        scenario_slug = slugify_identifier(scenario.name)
        test_name = f"test_{case_slug}_{scenario_slug}"

        # request_overrides is a dict with keys: path, query, headers
        ro = scenario.request_overrides or {}
        overrides = {
            "path": ro.get("path", {}) if isinstance(ro, dict) else {},
            "query": ro.get("query", {}) if isinstance(ro, dict) else {},
            "headers": ro.get("headers", {}) if isinstance(ro, dict) else {},
        }

        parts.extend(_render_common_prelude(test_name, overrides))
        parts.extend(_render_assertions_for_scenario(plan, idx))
        parts.append("")

    return "\n".join(parts)
