import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from evalharness.report import build_report, check_gate
from evalharness.runner import run_candidate
from evalharness.tasks import load_tasks

ROOT = Path(__file__).resolve().parents[1]


def _tasks():
    return load_tasks(ROOT / "tasks" / "sample_tasks.jsonl")


def test_task_set_loads_and_validates():
    tasks = _tasks()
    assert len(tasks) >= 10
    assert len({t.id for t in tasks}) == len(tasks)


def test_reference_solutions_pass_every_hidden_test():
    for task in _tasks():
        result = run_candidate(task, "reference", task.reference_solution)
        assert result.fully_passed, f"{task.id}: {[o.error for o in result.outcomes if not o.passed]}"


def test_flawed_solution_is_caught():
    task = next(t for t in _tasks() if t.id == "binary-search")
    flawed = (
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
    )
    result = run_candidate(task, "flawed", flawed)
    assert not result.fully_passed
    assert result.score < 1.0


def test_crashing_candidate_does_not_break_harness():
    task = _tasks()[0]
    result = run_candidate(task, "crasher", "raise RuntimeError('boom')\n")
    assert result.passed_tests == 0
    assert all(not o.passed for o in result.outcomes)


def test_every_flawed_variant_is_caught():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "flawed_variants", ROOT / "examples" / "flawed_variants.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for task in _tasks():
        mutant = module.FLAWED_VARIANTS.get(task.id)
        assert mutant is not None, f"{task.id}: no flawed variant"
        result = run_candidate(task, "flawed", mutant)
        assert not result.fully_passed, f"{task.id}: flawed variant survived"


def test_report_and_gate():
    tasks = _tasks()
    results = [run_candidate(t, "reference", t.reference_solution) for t in tasks]
    report = build_report(results, tasks)
    m = report["models"]["reference"]
    assert m["task_pass_rate"] == 1.0
    assert m["test_pass_rate"] == 1.0
    ok, _ = check_gate(report, report)
    assert ok
    worse = {"models": {"reference": dict(m, test_pass_rate=0.5)}}
    ok, messages = check_gate(worse, report)
    assert not ok
    assert any("regressed" in msg for msg in messages)
