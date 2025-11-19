# tests/test_json_utils.py
from __future__ import annotations

import json

import pytest

from api_testgen.llm.json_utils import extract_json_from_model_output


def test_extract_json_from_pure_json() -> None:
    raw = '{"a": 1, "b": "x"}'
    result = extract_json_from_model_output(raw)
    assert isinstance(result, dict)
    assert result["a"] == 1
    assert result["b"] == "x"


def test_extract_json_from_text_wrapped_json() -> None:
    raw = """
Some preamble text the model might add.

{
  "id": "GET-USER-200",
  "value": 42
}

Some trailing explanation that must be ignored.
"""
    result = extract_json_from_model_output(raw)
    assert isinstance(result, dict)
    assert result["id"] == "GET-USER-200"
    assert result["value"] == 42


def test_extract_json_raises_on_invalid_json() -> None:
    raw = "this is not json at all {not:valid}"
    with pytest.raises(Exception):
        _ = extract_json_from_model_output(raw)
