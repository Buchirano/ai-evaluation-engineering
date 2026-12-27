"""Candidate execution.

Each hidden test runs in its own subprocess with a timeout, importing the
candidate solution from a temporary directory. One process per test keeps a
hanging or crashing candidate from affecting other tests, and keeps the
harness itself alive no matter what the candidate does.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from .tasks import Task

DEFAULT_TIMEOUT_SECONDS = 10.0


@dataclass
class TestOutcome:
    index: int
    passed: bool
    error: str = ""


@dataclass
class CandidateResult:
    task_id: str
    model: str
    outcomes: list[TestOutcome] = field(default_factory=list)
    duration_seconds: float = 0.0

    @property
    def total_tests(self) -> int:
        return len(self.outcomes)

    @property
    def passed_tests(self) -> int:
        return sum(1 for o in self.outcomes if o.passed)

    @property
    def score(self) -> float:
        if not self.outcomes:
            return 0.0
        return self.passed_tests / len(self.outcomes)

    @property
    def fully_passed(self) -> bool:
        return bool(self.outcomes) and all(o.passed for o in self.outcomes)


def _run_one_test(workdir: Path, test_code: str, timeout: float) -> tuple[bool, str]:
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(workdir)!r})\n"
        "from solution import *\n"
        f"{test_code}\n"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=workdir,
        )
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout}s"
    if proc.returncode == 0:
        return True, ""
    tail = (proc.stderr or "").strip().splitlines()
    return False, tail[-1] if tail else f"exit code {proc.returncode}"


def run_candidate(
    task: Task,
    model: str,
    code: str,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> CandidateResult:
    """Run every hidden test for one task against one candidate solution."""
    started = time.monotonic()
    outcomes: list[TestOutcome] = []
    with tempfile.TemporaryDirectory(prefix="evalharness-") as tmp:
        workdir = Path(tmp)
        (workdir / "solution.py").write_text(code, encoding="utf-8")
        for i, test_code in enumerate(task.tests):
            passed, error = _run_one_test(workdir, test_code, timeout)
            outcomes.append(TestOutcome(index=i, passed=passed, error=error))
    return CandidateResult(
        task_id=task.id,
        model=model,
        outcomes=outcomes,
        duration_seconds=round(time.monotonic() - started, 3),
    )
