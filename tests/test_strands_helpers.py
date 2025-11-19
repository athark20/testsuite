# tests/test_strands_helpers.py
from __future__ import annotations

from typing import Any, Dict

import pytest

from api_testgen.errors import PlanningError
from api_testgen.llm.planner_agent import _extract_text_from_strands_response as planner_extract
from api_testgen.llm.spec_extractor_agent import _extract_text_from_strands_response as extractor_extract


class PlainStringResponse:
    def __init__(self, msg: str) -> None:
        self._msg = msg

    def __str__(self) -> str:  # not used, but here for realism
        return self._msg


class MessageStringResponse:
    def __init__(self, msg: str) -> None:
        self.message = msg


class MessageDictResponse:
    def __init__(self, text: str) -> None:
        self.message: Dict[str, Any] = {
            "content": [
                {
                    "text": text,
                }
            ]
        }


class WeirdResponse:
    def __init__(self) -> None:
        self.message = {"foo": "bar"}  # no content/text


@pytest.mark.parametrize(
    "helper",
    [planner_extract, extractor_extract],
)
def test_extract_text_from_strands_response_plain_string(helper) -> None:
    raw = "just some text"
    # If response itself is a string
    assert helper(raw, context="test") == "just some text"


@pytest.mark.parametrize(
    "helper",
    [planner_extract, extractor_extract],
)
def test_extract_text_from_strands_response_message_string(helper) -> None:
    resp = MessageStringResponse("message text")
    assert helper(resp, context="test") == "message text"


@pytest.mark.parametrize(
    "helper",
    [planner_extract, extractor_extract],
)
def test_extract_text_from_strands_response_message_dict(helper) -> None:
    resp = MessageDictResponse("json payload here")
    assert helper(resp, context="test") == "json payload here"


@pytest.mark.parametrize(
    "helper",
    [planner_extract, extractor_extract],
)
def test_extract_text_from_strands_response_unsupported_shape_raises(helper) -> None:
    resp = WeirdResponse()
    with pytest.raises(PlanningError):
        helper(resp, context="test-weird")
