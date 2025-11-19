from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union

from strands import Agent
from strands.models.openai import OpenAIModel

from ..config import settings
from ..domain.models import ApiTestCase, HttpMethod, RequestParams
from ..errors import PlanningError
from .json_utils import extract_json_from_model_output

logger = logging.getLogger(__name__)


_EXTRACTOR_SYSTEM_PROMPT = """
You are an expert test engineer.

You are given a MANUAL test case description that was written for Jira.
It may contain:
- ID / Title
- Preconditions
- Steps
- Expected result

Your job is to convert this into a STRICT JSON object matching this schema:

{
  "id": "string, test case id (if not found, infer from context or use a short slug)",
  "name": "string, human-readable name of the test",
  "description": "string",
  "base_url": "string, full base URL for the API, e.g. https://api.example.com",
  "path": "string, request path with {placeholders} for path params, e.g. /users/{id}",
  "method": "GET | POST | PUT | PATCH | DELETE",
  "path_params": { "param": value, ... },
  "query_params": { "param": value, ... },
  "headers": { "Header-Name": "value", ... },
  "expected_status": 200,
  "json_required_fields": ["field1", "field2", ...],
  "json_field_types": {
    "field1": "int | str | bool | float",
    "field2": "int | str | bool | float"
  }
}

Rules:
- ONLY use information that is clearly implied by the test case description and steps.
- If the method is not explicitly stated, infer it from phrases like "send a GET request" etc.
- If the base URL is mentioned, use it. If not, infer a reasonable base URL from the path
  (but NEVER invent a completely unrelated domain).
- If there are no query params, use {}.
- If not specified, headers can be {}.
- expected_status must be set, defaulting to 200 if the steps/expected result clearly indicate success.
- json_required_fields must contain any fields explicitly mentioned in the expected result.
- json_field_types must be set for any fields where a type is clearly indicated (e.g. "id is an integer").

If the description truly does NOT describe an API call (no URL, no path, no request),
respond with a JSON object:

{
  "error": "NO_API",
  "reason": "Explain briefly why this test case cannot be mapped to an API test."
}

IMPORTANT:
- Respond with JSON ONLY. No markdown, no comments, no extra text.
"""


def _extract_text_from_strands_response(response: Any, context: str) -> str:
    """
    Normalise Strands Agent responses into a plain text string.

    Strands can return:
    - A plain string
    - An object with .message (dict) and message["content"][0]["text"]

    We handle both and fail with a clear error otherwise.
    """
    # Case 1: plain string (common in simple examples)
    if isinstance(response, str):
        return response

    # Case 2: Response has a `.message` attribute
    message = getattr(response, "message", None)

    # If the attribute itself is already a string, use it
    if isinstance(message, str):
        return message

    # Common Strands shape: dict with content list
    if isinstance(message, Dict):
        content = message.get("content")
        if isinstance(content, list) and content:
            first = content[0]
            if isinstance(first, dict):
                text = first.get("text") or first.get("input_text")
                if isinstance(text, str):
                    return text

    raise PlanningError(
        f"{context}: could not extract text from Strands response. "
        f"Type={type(response)}, message-type={type(message)}"
    )


class JiraLikeSpecExtractor:
    """
    LLM-based extractor that converts Jira-style manual test text into ApiTestCase.

    Future Jira connector will:
    Jira REST → build text → JiraLikeSpecExtractor → ApiTestCase.
    """

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise PlanningError(
                "OPENAI_API_KEY / API_TESTGEN_OPENAI_API_KEY is not set. "
                "Configure it in .env or environment variables."
            )

        # OpenAIModel for Strands – requires:  strands-agents[openai]
        model = OpenAIModel(
            client_args={"api_key": settings.openai_api_key},
            model_id=settings.openai_model_id,
            params={"temperature": 0.0},  # deterministic extraction
        )

        self._agent = Agent(
            model=model,
            system_prompt=_EXTRACTOR_SYSTEM_PROMPT,
        )

    def extract_from_text(
        self,
        text: str,
        fallback_id: Optional[str] = None,
    ) -> ApiTestCase:
        """
        Convert Jira-style text into an ApiTestCase.

        Raises PlanningError if extraction fails or if the LLM reports NO_API.
        """
        logger.info("Spec extractor: interpreting Jira-style test case text")

        try:
            response = self._agent(text)
        except Exception as exc:
            raise PlanningError(f"Spec extractor LLM call failed: {exc}") from exc

        # NEW: robust extraction of text from Strands response
        raw_text = _extract_text_from_strands_response(
            response, context="Spec extractor"
        )

        try:
            data: Dict[str, Any] = extract_json_from_model_output(raw_text)
        except Exception as exc:
            raise PlanningError(
                f"Spec extractor returned invalid JSON: {exc}\nRaw: {raw_text}"
            ) from exc

        # Explicit "NO_API" error
        if isinstance(data, dict) and data.get("error") == "NO_API":
            reason = data.get("reason", "Unknown reason")
            raise PlanningError(
                f"Spec extractor: test case cannot be mapped to API. Reason: {reason}"
            )

        try:
            params = RequestParams(
                path=data.get("path_params") or {},
                query=data.get("query_params") or {},
                headers=data.get("headers") or {},
            )

            method_str = str(data.get("method", "GET")).upper()

            case = ApiTestCase(
                id=str(data.get("id") or fallback_id or "jira_case"),
                name=str(
                    data.get("name")
                    or data.get("id")
                    or fallback_id
                    or "Jira test"
                ),
                description=data.get("description"),
                base_url=str(data["base_url"]),
                path=str(data["path"]),
                method=HttpMethod(method_str),
                params=params,
                expected_status=int(data.get("expected_status", 200)),
                json_required_fields=list(data.get("json_required_fields") or []),
                json_field_types=dict(data.get("json_field_types") or {}),
            )
        except KeyError as exc:
            raise PlanningError(
                f"Spec extractor JSON missing required key: {exc}"
            ) from exc
        except Exception as exc:
            raise PlanningError(
                f"Failed to map extractor JSON to ApiTestCase: {exc}"
            ) from exc

        logger.info(
            "Spec extractor: built ApiTestCase "
            "(id=%s, name=%s, endpoint=%s %s)",
            case.id,
            case.name,
            case.method.value,
            f"{case.base_url}{case.path}",
        )
        return case

    def extract_from_file(self, path: Union[str, Path]) -> ApiTestCase:
        """Load Jira-style text from a file and extract ApiTestCase."""
        p = Path(path)
        text = p.read_text(encoding="utf-8")
        fallback_id = p.stem
        return self.extract_from_text(text, fallback_id=fallback_id)
