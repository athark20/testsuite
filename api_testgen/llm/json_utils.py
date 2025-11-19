from __future__ import annotations

import json
from typing import Any, Dict


def extract_json_from_model_output(text: str) -> Dict[str, Any]:
    """
    Extract a JSON object from raw LLM output.

    Handles outputs wrapped in markdown fences like:

        ```json
        { ... }
        ```

    or

        ```
        { ... }
        ```

    Falls back to the substring between the first '{' and last '}'.
    Raises json.JSONDecodeError if JSON cannot be parsed.
    """
    stripped = text.strip()

    # Strip markdown fences if present
    if stripped.startswith("```"):
        first_newline = stripped.find("\n")
        if first_newline != -1:
            stripped = stripped[first_newline + 1 :]
        if stripped.endswith("```"):
            stripped = stripped[: -3]

        stripped = stripped.strip()

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        core = stripped[start : end + 1]
        return json.loads(core)
