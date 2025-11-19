from __future__ import annotations

import logging
import time
from typing import Any, Dict, Optional

from strands import Agent
from strands.models.openai import OpenAIModel

from ..config import settings
from ..domain.models import ApiTestCase, ApiTestPlan
from ..errors import PlanningError
from .json_utils import extract_json_from_model_output
from .prompts import PLANNER_SYSTEM_PROMPT, build_planner_prompt

logger = logging.getLogger(__name__)


def _extract_text_from_strands_response(response: Any, context: str) -> str:
    """
    Normalise Strands Agent responses into a plain text string.

    Strands can return:
    - A plain string
    - An object with .message (dict) and message["content"][0]["text"]

    We handle both and fail with a clear error otherwise.
    """
    # Case 1: Strands/Portkey examples – sometimes Agent returns a plain string
    if isinstance(response, str):
        return response

    # Case 2: Response has a `.message` attribute
    message = getattr(response, "message", None)

    # If the attribute itself is already a string, use it directly
    if isinstance(message, str):
        return message

    # Common Strands shape: dict with content list
    if isinstance(message, Dict):
        content = message.get("content")
        if isinstance(content, list) and content:
            first = content[0]
            if isinstance(first, dict):
                # Typical text content
                text = first.get("text") or first.get("input_text")
                if isinstance(text, str):
                    return text

    # If we reach here, we don't understand the shape
    raise PlanningError(
        f"{context}: could not extract text from Strands response. "
        f"Type={type(response)}, message-type={type(message)}"
    )


class ApiTestPlannerAgent:
    """
    Strands + OpenAI-based planner that outputs an ApiTestPlan.

    This is responsible only for "planning" (scenarios + assertions),
    not for code generation or execution.
    """

    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise PlanningError(
                "OPENAI_API_KEY / API_TESTGEN_OPENAI_API_KEY is not set. "
                "Configure it in .env or environment variables."
            )

        # OpenAIModel for Strands – make sure you installed:  strands-agents[openai]
        model = OpenAIModel(
            client_args={"api_key": settings.openai_api_key},
            model_id=settings.openai_model_id,
            params={"temperature": 0.1},
        )

        self._agent = Agent(
            model=model,
            system_prompt=PLANNER_SYSTEM_PROMPT,
        )

    def plan(self, case: ApiTestCase) -> ApiTestPlan:
        """
        Call the planner LLM and validate the ApiTestPlan.

        Any JSON / schema errors become PlanningError.
        """
        prompt = build_planner_prompt(case)
        logger.debug("Planner: built prompt for test_case_id=%s", case.id)

        start = time.monotonic()
        try:
            response = self._agent(prompt)
        except Exception as exc:
            raise PlanningError(f"Strands planner agent call failed: {exc}") from exc
        duration = time.monotonic() - start
        logger.info("Planner: LLM call completed in %.2fs", duration)

        # NEW: robust extraction of text from Strands response
        raw_text = _extract_text_from_strands_response(
            response, context="Planner"
        )

        try:
            json_data = extract_json_from_model_output(raw_text)
        except Exception as exc:
            raise PlanningError(
                f"Planner returned invalid JSON: {exc}\nRaw: {raw_text}"
            ) from exc

        try:
            plan = ApiTestPlan.model_validate(json_data)
        except Exception as exc:
            raise PlanningError(
                f"Planner JSON did not conform to ApiTestPlan schema: {exc}"
            ) from exc

        if plan.test_case_id != case.id:
            raise PlanningError(
                f"Planner returned test_case_id={plan.test_case_id}, expected {case.id}"
            )

        if not plan.scenarios:
            raise PlanningError("Planner returned zero scenarios.")

        total_assertions = sum(len(s.assertions) for s in plan.scenarios)
        logger.debug(
            "Planner: validated ApiTestPlan (scenarios=%d, total_assertions=%d)",
            len(plan.scenarios),
            total_assertions,
        )
        return plan
