from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any, Optional

from .config import configure_logging
from .domain.models import ApiTestCase, ApiTestPlan
from .executor.pytest_runner import TestRunResult, run_pytest_on_file
from .generator.pytest_renderer import render_pytest_file
from .llm.planner_agent import ApiTestPlannerAgent
from .llm.spec_extractor_agent import JiraLikeSpecExtractor
from .parser.spec_parser import parse_api_test_case
from .report.case_logger import append_case_evaluation
from .report.summarizer import build_test_run_summary

logger = logging.getLogger(__name__)


def _parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="api-testgen",
        description="LLM-assisted API test generator (Strands + OpenAI + pytest)",
    )
    parser.add_argument(
        "spec_path",
        help="Path to YAML spec or Jira-style test case text file.",
    )
    parser.add_argument(
        "--mode",
        required=True,
        choices=["yaml", "jira-text"],
        help="Input mode: 'yaml' for structured API spec, 'jira-text' for manual Jira-style test case text.",
    )
    parser.add_argument(
        "--no-run",
        action="store_true",
        help="Only generate the pytest file, do not execute pytest.",
    )
    return parser.parse_args(argv)


def _print_summary(summary: Any, run_result: Optional[TestRunResult]) -> None:
    """
    Simple human-friendly CLI output from the summary object.

    This intentionally keeps the format straightforward so non-technical
    people can understand what happened.
    """
    print()
    print("=" * 65)
    icon = "✅" if summary.overall_status == "passed" else "❌"
    title = f"{icon} API Test Report – {summary.test_case_name}"
    print(title)
    print("=" * 65)
    print()
    print(f"Test Case ID : {summary.test_case_id}")
    print(f"Endpoint     : {summary.api_endpoint}")
    print(f"Overall      : {summary.overall_status.upper()}")
    print()
    print("Scenarios")
    print("---------")
    print()

    for idx, sc in enumerate(summary.scenarios, start=1):
        sc_icon = "✅" if sc.status == "passed" else "❌"
        print(f"{idx}) {sc_icon} {sc.name}")
        if getattr(sc, "description", None):
            print(f"   - Description : {sc.description}")
        if sc.status != "passed" and getattr(sc, "failure_reason", None):
            print(f"   - Failure     : {sc.failure_reason}")
        print()

    print("-----------------------------------------------------------------")
    print("Technical details (for engineers)")
    print("-----------------------------------------------------------------")
    if run_result is not None:
        print(f"pytest exit code: {run_result.exit_code}")
        print()
        print("stdout:")
        print("  " + "\n  ".join((run_result.stdout or "").splitlines() or ["(empty)"]))
        print()
        print("stderr:")
        print("  " + "\n  ".join((run_result.stderr or "").splitlines() or ["(empty)"]))
    else:
        print("pytest not executed (--no-run).")


def _post_process_extracted_case(case: ApiTestCase, source_text: str) -> ApiTestCase:
    """
    Fix obvious extractor mistakes from Jira-style text.

    Concrete problem you just hit:
    - Jira text: "If the API returns a JSON error body, it should contain 'error' or 'message'..."
      → This is OPTIONAL behaviour.
      → Extractor wrongly treated 'error' and 'message' as REQUIRED json fields.

    This helper:
    - Looks at the original Jira text.
    - If it sees conditional error-body wording, it removes 'error' and 'message'
      from json_required_fields and json_field_types so they are NOT asserted
      as mandatory.
    """
    text_lower = source_text.lower()

    optional_error_markers = [
        "if the api returns a json error body",
        "if the api returns an error body",
        "if the api returns a json error",
        "if an error body is returned",
        "if the api returns a json error response",
    ]

    has_optional_error_clause = any(m in text_lower for m in optional_error_markers)

    if has_optional_error_clause:
        # Strip 'error' and 'message' from required fields/types.
        new_required = [f for f in case.json_required_fields if f not in ("error", "message")]
        new_types = {k: v for k, v in case.json_field_types.items() if k not in ("error", "message")}

        if len(new_required) != len(case.json_required_fields) or len(new_types) != len(
            case.json_field_types
        ):
            logger.info(
                "Post-processing Jira extract: treating 'error'/'message' as OPTIONAL "
                "for test case %s (removed from json_required_fields/json_field_types).",
                case.id,
            )
            case = case.model_copy(
                update={
                    "json_required_fields": new_required,
                    "json_field_types": new_types,
                }
            )

    return case


def main(argv: Optional[list[str]] = None) -> int:
    configure_logging()
    args = _parse_args(argv)

    spec_path = Path(args.spec_path)
    input_mode: str = args.mode
    execute: bool = not args.no_run

    logger.info("Starting api-testgen")
    logger.info("Spec file : %s", spec_path)
    logger.info("Input mode: %s", input_mode)
    logger.info("Execute   : %s", "yes" if execute else "no")

    current_step: Optional[str] = None
    case: Optional[ApiTestCase] = None
    plan: Optional[ApiTestPlan] = None
    run_result: Optional[TestRunResult] = None
    summary: Optional[Any] = None

    try:
        # STEP 1 – Read and understand the test case
        current_step = "STEP 1 (spec/Jira parse)"
        logger.info("STEP 1/4: Reading and understanding the test case")

        if input_mode == "yaml":
            case = parse_api_test_case(spec_path)

        elif input_mode == "jira-text":
            extractor = JiraLikeSpecExtractor()
            text = spec_path.read_text(encoding="utf-8")
            raw_case = extractor.extract_from_text(text, fallback_id=spec_path.stem)

            # Post-process to fix optional error-body expectations
            case = _post_process_extracted_case(raw_case, text)

        else:
            raise ValueError(f"Unsupported input mode: {input_mode}")

        logger.info(
            "STEP 1/4: Done. Test case: id=%s, name=%s, endpoint=%s %s",
            case.id,
            case.name,
            case.method.value,
            f"{case.base_url}{case.path}",
        )

        # STEP 2 – Plan scenarios and assertions
        current_step = "STEP 2 (planning)"
        logger.info("STEP 2/4: Asking LLM to design API test scenarios")

        planner = ApiTestPlannerAgent()
        plan = planner.plan(case)

        total_assertions = sum(len(s.assertions) for s in plan.scenarios)
        logger.info(
            "STEP 2/4: Done. Scenarios created: %d, total checks: %d",
            len(plan.scenarios),
            total_assertions,
        )

        # STEP 3 – Generate pytest code
        current_step = "STEP 3 (codegen)"
        logger.info("STEP 3/4: Generating pytest test code")

        code = render_pytest_file(plan, case)

        out_dir = Path("generated_tests")
        out_dir.mkdir(exist_ok=True)
        test_file_path = out_dir / f"test_{case.id.lower()}.py"
        test_file_path.write_text(code, encoding="utf-8")

        logger.info(
            "STEP 3/4: Done. Generated test file %s with %d lines",
            test_file_path,
            len(code.splitlines()),
        )

        # STEP 4 – Run pytest
        if execute:
            current_step = "STEP 4 (pytest)"
            logger.info("STEP 4/4: Running pytest on generated tests")

            run_result = run_pytest_on_file(test_file_path)
            logger.info(
                "STEP 4/4: Pytest finished with exit code %d", run_result.exit_code
            )

            summary = build_test_run_summary(case, plan, run_result)
            logger.info(
                "SUMMARY: Overall result = %s, scenarios = %d",
                summary.overall_status,
                len(summary.scenarios),
            )

            _print_summary(summary, run_result)

            logger.info("Pipeline completed successfully.")
            print("}✅ Pipeline completed successfully.")
            succeeded = True
        else:
            # no-run mode – still build a synthetic summary object
            run_result = None
            fake_result = TestRunResult(
                exit_code=0,
                stdout="(pytest not executed; --no-run)",
                stderr="",
                test_file_path=test_file_path,
            )
            summary = build_test_run_summary(case, plan, fake_result)
            _print_summary(summary, run_result)
            succeeded = True

    except Exception as exc:
        failure_step = current_step or "unknown step"
        logger.error("Stopped at %s – %s", failure_step, exc)
        print(
            f"}}❌ Pipeline failed at {failure_step}.\n"
            f"   Reason: {exc}"
        )

        try:
            append_case_evaluation(
                input_path=spec_path,
                input_mode=input_mode,
                succeeded=False,
                failure_step=failure_step,
                failure_reason=str(exc),
                case=case,
                plan=plan,
                summary=summary,
                run_result=run_result,
            )
        except Exception as log_exc:  # pragma: no cover
            logger.warning("Failed to append case evaluation: %s", log_exc)

        return 1

    # Success path – append evaluation
    try:
        append_case_evaluation(
            input_path=spec_path,
            input_mode=input_mode,
            succeeded=succeeded,
            failure_step=None if succeeded else current_step,
            failure_reason=None,
            case=case,
            plan=plan,
            summary=summary,
            run_result=run_result,
        )
    except Exception as log_exc:  # pragma: no cover
        logger.warning("Failed to append case evaluation: %s", log_exc)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
