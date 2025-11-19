class SpecError(Exception):
    """Problems parsing or validating the spec / Jira text."""


class PlanningError(Exception):
    """Problems calling the LLM or interpreting its output."""


class CodegenError(Exception):
    """Problems turning the plan into executable pytest code."""
