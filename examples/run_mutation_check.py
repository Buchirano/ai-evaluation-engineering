"""Mutation check: judge the hidden tests by what they catch.

For every task, the reference solution must pass all hidden tests, and the
task's flawed variant (a realistic, mostly-correct solution with one planted
defect) must fail at least one. A flawed variant that passes everything is
a surviving mutant: the task's tests are too weak, and this script exits 1.

    python examples/run_mutation_check.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from evalharness.runner import run_candidate
from evalharness.tasks import load_tasks
from flawed_variants import FLAWED_VARIANTS

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    tasks = load_tasks(ROOT / "tasks" / "sample_tasks.jsonl")
    survivors = []
    print(f"{'task':28} {'reference':>10} {'flawed':>8}  verdict")
    for task in tasks:
        ref = run_candidate(task, "reference", task.reference_solution)
        mutant_code = FLAWED_VARIANTS.get(task.id)
        if mutant_code is None:
            print(f"{task.id:28} {'no flawed variant':>19}  SKIPPED")
            continue
        mut = run_candidate(task, "flawed", mutant_code)
        caught = not mut.fully_passed
        if not ref.fully_passed:
            verdict = "BROKEN TASK (reference fails)"
            survivors.append(task.id)
        elif caught:
            verdict = "caught"
        else:
            verdict = "SURVIVED (tests too weak)"
            survivors.append(task.id)
        print(f"{task.id:28} {ref.passed_tests}/{ref.total_tests:<8} "
              f"{mut.passed_tests}/{mut.total_tests:<6}  {verdict}")
    total = len(tasks)
    killed = total - len(survivors)
    print(f"\nMutation score: {killed}/{total} flawed variants caught")
    if survivors:
        print("Needs work:", ", ".join(survivors))
        return 1
    print("Every hidden test suite catches its flawed variant.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
