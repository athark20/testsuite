from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class HttpMethod(str, Enum):
    """Supported HTTP methods."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class RequestParams(BaseModel):
    """Default request parameters for the API under test."""

    path: Dict[str, Any] = Field(default_factory=dict)
    query: Dict[str, Any] = Field(default_factory=dict)
    headers: Dict[str, Any] = Field(default_factory=dict)


class ApiTestCase(BaseModel):
    """
    Canonical representation of a single API test specification.

    Common structured form, regardless of source (YAML or Jira-style text).
    """

    id: str
    name: str
    description: Optional[str] = None

    base_url: str
    path: str
    method: HttpMethod = HttpMethod.GET
    params: RequestParams = Field(default_factory=RequestParams)

    expected_status: int = 200
    json_required_fields: List[str] = Field(default_factory=list)
    json_field_types: Dict[str, str] = Field(default_factory=dict)


class TestAssertion(BaseModel):
    """
    Single assertion in a scenario, produced by the planner.
    """
    __test__ = False  # tell pytest this is NOT a test class

    type: Literal["status", "json_field_exists", "json_field_type", "custom"]
    description: str
    details: Dict[str, Any] = Field(default_factory=dict)


class TestScenario(BaseModel):
    """
    One scenario corresponds to one pytest test function.
    """
    __test__ = False  # tell pytest this is NOT a test class

    name: str
    description: str
    # e.g. {"path": {"id": 1}, "query": {...}, "headers": {...}}
    request_overrides: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    assertions: List[TestAssertion] = Field(default_factory=list)


class ApiTestPlan(BaseModel):
    """
    Planner output – a group of scenarios to generate tests from.
    """

    test_case_id: str
    scenarios: List[TestScenario] = Field(default_factory=list)
