from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)


@dataclass
class TestRunResult:
    """Raw pytest execution result for the generated test file."""
    __test__ = False  # tell pytest this is NOT a test class

    exit_code: int
    stdout: str
    stderr: str
    test_file_path: Path


def run_pytest_on_file(
    test_file_path: Path,
    extra_args: Optional[List[str]] = None,
) -> TestRunResult:
    """
    Run pytest on the given test file in a subprocess and capture output.

    This keeps test execution isolated from the main process and gives us
    a clean TestRunResult object for reporting.
    """
    path = Path(test_file_path)
    if not path.exists():
        raise FileNotFoundError(f"Test file not found: {path}")

    cmd: List[str] = ["pytest", str(path), "-q"]
    if extra_args:
        cmd.extend(extra_args)

    logger.info("Running pytest on %s", path)

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    logger.debug("Pytest finished for %s with code %s", path, proc.returncode)
    if proc.stdout:
        logger.debug("Pytest stdout:\n%s", proc.stdout)
    if proc.stderr:
        logger.debug("Pytest stderr:\n%s", proc.stderr)

    return TestRunResult(
        exit_code=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        test_file_path=path,
    )
