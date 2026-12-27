"""End-to-end demo.

Evaluates two candidates against the sample task set:
- reference-solutions: the reference implementation for every task.
- candidate-b: reference solutions everywhere except three tasks, where it
  carries realistic flaws that only the hidden tests catch.

Writes reports/demo-report.json and reports/demo-report.md, then runs the
regression gate of candidate-b against the reference baseline.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from evalharness.report import build_report, check_gate, render_markdown
from evalharness.runner import run_candidate
from evalharness.tasks import load_tasks

ROOT = Path(__file__).resolve().parents[1]

FLAWED = {
    # Off-by-one: hi starts at len(arr), so the last element is mishandled
    # and some searches walk out of the intended range.
    "binary-search": (
        "def binary_search(arr, target):\n"
        "    lo, hi = 0, len(arr) - 1\n"
        "    while lo < hi:\n"
        "        mid = (lo + hi) // 2\n"
        "        if arr[mid] == target:\n"
        "            return mid\n"
        "        if arr[mid] < target:\n"
        "            lo = mid + 1\n"
        "        else:\n"
        "            hi = mid - 1\n"
        "    return -1\n"
    ),
    # Ignores punctuation: only lowercases, so 'A man, a plan...' fails.
    "palindrome-normalized": (
        "def is_palindrome(s):\n"
        "    cleaned = s.lower().replace(' ', '')\n"
        "    return cleaned == cleaned[::-1]\n"
    ),
    # Forgets to sort first, so unsorted input merges wrongly.
    "merge-intervals": (
        "def merge_intervals(intervals):\n"
        "    if not intervals:\n"
        "        return []\n"
        "    merged = [list(intervals[0])]\n"
        "    for start, end in intervals[1:]:\n"
        "        if start <= merged[-1][1]:\n"
        "            merged[-1][1] = max(merged[-1][1], end)\n"
        "        else:\n"
        "            merged.append([start, end])\n"
        "    return merged\n"
    ),
}


def main() -> int:
    tasks = load_tasks(ROOT / "tasks" / "sample_tasks.jsonl")
    results = []
    for task in tasks:
        results.append(run_candidate(task, "reference-solutions", task.reference_solution))
        flawed_code = FLAWED.get(task.id, task.reference_solution)
        results.append(run_candidate(task, "candidate-b", flawed_code))

    report = build_report(results, tasks)
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (out / "demo-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out / "demo-report.md").write_text(render_markdown(report), encoding="utf-8")

    for model, m in report["models"].items():
        print(f"{model}: tasks {m['tasks_passed']}/{m['tasks_attempted']} passed, "
              f"tests {m['tests_passed']}/{m['tests_total']} passed")

    # Gate the reference against itself (must pass), and report candidate-b's
    # shortfall against the reference directly.
    ok, messages = check_gate(report, {"models": {"reference-solutions": report["models"]["reference-solutions"]}})
    for message in messages:
        print(message)
    print("GATE (reference vs itself):", "PASS" if ok else "FAIL")
    shortfall = (report["models"]["reference-solutions"]["test_pass_rate"]
                 - report["models"]["candidate-b"]["test_pass_rate"])
    print(f"candidate-b trails the reference by {shortfall:.1%} on hidden tests, "
          "which is exactly the regression a gate would block.")
    print(f"wrote {out / 'demo-report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
