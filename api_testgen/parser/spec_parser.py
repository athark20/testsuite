from __future__ import annotations

from pathlib import Path
from typing import Union
from .jira_postprocess import post_process_extracted_case


import yaml

from ..domain.models import ApiTestCase, HttpMethod, RequestParams


def parse_api_test_case(path: Union[str, Path]) -> ApiTestCase:
    """
    Load a YAML spec file from disk and convert it into an ApiTestCase.

    Strict, deterministic – no LLM involved.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Spec file not found: {p}")

    raw = yaml.safe_load(p.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Spec file must start with a YAML mapping at top level.")

    params = RequestParams(
        path=raw.get("path_params") or {},
        query=raw.get("query_params") or {},
        headers=raw.get("headers") or {},
    )

    try:
        case = ApiTestCase(
            id=str(raw["id"]),
            name=str(raw.get("name", raw["id"])),
            description=raw.get("description"),
            base_url=str(raw["base_url"]),
            path=str(raw["path"]),
            method=HttpMethod(str(raw.get("method", "GET")).upper()),
            params=params,
            expected_status=int(raw.get("expected_status", 200)),
            json_required_fields=list(raw.get("json_required_fields") or []),
            json_field_types=dict(raw.get("json_field_types") or {}),
        )
    except KeyError as exc:
        raise ValueError(f"Missing required field in spec: {exc}") from exc

    return case
