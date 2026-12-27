"""Scoring and the optional LLM-as-judge interface.

Test outcomes are the source of truth in this harness. The judge interface
exists for rubric dimensions that tests cannot cover, such as readability or
approach. Two rules are enforced by design:

1. A judge score never overrides a test result.
2. Any report that uses a judge must say so, and should record how the judge
   was calibrated (for example, agreement with human labels on a sample).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .runner import CandidateResult


@dataclass
class Score:
    correctness: float  # fraction of hidden tests passed, 0.0 to 1.0
    verdict: str  # "pass" only when every hidden test passed


def score_result(result: CandidateResult) -> Score:
    return Score(
        correctness=result.score,
        verdict="pass" if result.fully_passed else "fail",
    )


class Judge(Protocol):
    """An LLM-as-judge (or human judge) for rubric dimensions beyond tests."""

    name: str

    def grade(self, prompt: str, candidate_code: str, rubric: str) -> dict:
        """Return rubric grades, for example {"readability": 4, "approach": 3}.

        Implementations should be calibrated against human labels before
        their grades are trusted, and the calibration should be reported
        alongside any results that use them.
        """
        ...
