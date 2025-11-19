from __future__ import annotations

from ..domain.report_models import TestRunSummary


def print_cli_summary(summary: TestRunSummary) -> None:
    """Pretty-print the TestRunSummary to the terminal."""
    icon_map = {
        "passed": "✅",
        "failed": "❌",
        "warning": "⚠️",
    }
    icon = icon_map[summary.overall_status]

    bar = "=" * 65
    print(bar)
    print(f"{icon} API Test Report – {summary.test_case_name}")
    print(bar)
    print()
    print(f"Test Case ID : {summary.test_case_id}")
    print(f"Endpoint     : {summary.http_method} {summary.api_endpoint}")
    print(f"Overall      : {summary.overall_status.upper()}")
    print()
    print("Scenarios")
    print("---------")
    print()

    for idx, s in enumerate(summary.scenarios, start=1):
        s_icon = icon_map[s.status]
        print(f"{idx}) {s_icon} {s.name}")
        print(f"   - Description : {s.description}")
        print(f"   - What we did : {s.what_was_done}")
        print()
        print("   Checks:")
        for a in s.assertions:
            a_icon = icon_map[a.status]
            print(f"     • {a_icon} {a.description}")
        if s.failure_reason:
            print()
            print("   Why this matters:")
            print(f"     {s.failure_reason}")
        print()

    print("-" * 65)
    print("Technical details (for engineers)")
    print("-" * 65)
    print(f"pytest exit code: {summary.technical_exit_code}")
    print()
    print("stdout:")
    if summary.technical_stdout.strip():
        for line in summary.technical_stdout.splitlines():
            print(f"  {line}")
    else:
        print("  (empty)")
    print()
    print("stderr:")
    if summary.technical_stderr.strip():
        for line in summary.technical_stderr.splitlines():
            print(f"  {line}")
    else:
        print("  (empty)")
