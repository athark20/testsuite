# tests/test_spec_parser.py
from __future__ import annotations

from pathlib import Path

import pytest

from api_testgen.domain.models import HttpMethod
from api_testgen.parser.spec_parser import parse_api_test_case


def test_parse_api_test_case_happy_path(tmp_path: Path) -> None:
    """YAML spec is parsed into a valid ApiTestCase."""
    yaml_content = """
id: get_user_200
name: JSONPlaceholder – Get user returns 200
description: Verify that /users/{id} returns 200 and a valid user object.
base_url: https://jsonplaceholder.typicode.com
path: /users/{id}
method: GET
path_params:
  id: 1
expected_status: 200
json_required_fields:
  - id
  - name
  - username
  - email
json_field_types:
  id: int
  name: str
  username: str
  email: str
    """.strip()

    spec_file = tmp_path / "spec.yaml"
    spec_file.write_text(yaml_content, encoding="utf-8")

    case = parse_api_test_case(spec_file)

    assert case.id == "get_user_200"
    assert case.name.startswith("JSONPlaceholder")
    assert case.base_url == "https://jsonplaceholder.typicode.com"
    assert case.path == "/users/{id}"
    assert case.method == HttpMethod.GET
    assert case.params.path == {"id": 1}
    assert case.expected_status == 200
    assert set(case.json_required_fields) == {"id", "name", "username", "email"}
    assert case.json_field_types["id"] == "int"
    assert case.json_field_types["email"] == "str"


def test_parse_api_test_case_missing_required_field(tmp_path: Path) -> None:
    """Missing required fields in YAML should raise a clear error."""
    yaml_content = """
name: Missing id field
base_url: https://example.com
path: /users/{id}
    """.strip()

    spec_file = tmp_path / "bad_spec.yaml"
    spec_file.write_text(yaml_content, encoding="utf-8")

    with pytest.raises(ValueError) as excinfo:
        parse_api_test_case(spec_file)

    msg = str(excinfo.value)
    assert "Missing required field" in msg or "Missing required" in msg
