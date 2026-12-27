"""Run aggregation, Markdown reports, and the regression gate."""

from __future__ import annotations

from collections import defaultdict

from .runner import CandidateResult
from .tasks import Task


def build_report(results: list[CandidateResult], tasks: list[Task]) -> dict:
    tags_by_task = {t.id: t.tags for t in tasks}
    models: dict[str, dict] = {}
    per_model_results: dict[str, list[CandidateResult]] = defaultdict(list)
    for r in results:
        per_model_results[r.model].append(r)

    for model, model_results in per_model_results.items():
        total_tests = sum(r.total_tests for r in model_results)
        passed_tests = sum(r.passed_tests for r in model_results)
        tasks_passed = sum(1 for r in model_results if r.fully_passed)
        tag_totals: dict[str, int] = defaultdict(int)
        tag_passed: dict[str, int] = defaultdict(int)
        for r in model_results:
            for tag in tags_by_task.get(r.task_id, []):
                tag_totals[tag] += r.total_tests
                tag_passed[tag] += r.passed_tests
        models[model] = {
            "tasks_attempted": len(model_results),
            "tasks_passed": tasks_passed,
            "task_pass_rate": round(tasks_passed / len(model_results), 4) if model_results else 0.0,
            "tests_passed": passed_tests,
            "tests_total": total_tests,
            "test_pass_rate": round(passed_tests / total_tests, 4) if total_tests else 0.0,
            "per_tag_test_pass_rate": {
                tag: round(tag_passed[tag] / tag_totals[tag], 4) for tag in sorted(tag_totals)
            },
            "per_task": {
                r.task_id: {
                    "passed": r.passed_tests,
                    "total": r.total_tests,
                    "verdict": "pass" if r.fully_passed else "fail",
                    "failed_tests": [
                        {"index": o.index, "error": o.error} for o in r.outcomes if not o.passed
                    ],
                }
                for r in sorted(model_results, key=lambda x: x.task_id)
            },
        }
    return {"models": models}


def render_markdown(report: dict) -> str:
    lines = ["# Evaluation Report", ""]
    for model, m in report["models"].items():
        lines.append(f"## {model}")
        lines.append("")
        lines.append(f"- Tasks passed: {m['tasks_passed']} of {m['tasks_attempted']} "
                     f"({m['task_pass_rate']:.1%})")
        lines.append(f"- Hidden tests passed: {m['tests_passed']} of {m['tests_total']} "
                     f"({m['test_pass_rate']:.1%})")
        if m["per_tag_test_pass_rate"]:
            lines.append("- Per-tag test pass rate:")
            for tag, rate in m["per_tag_test_pass_rate"].items():
                lines.append(f"  - {tag}: {rate:.1%}")
        lines.append("")
        lines.append("| Task | Result | Tests |")
        lines.append("| --- | --- | --- |")
        for task_id, t in m["per_task"].items():
            lines.append(f"| {task_id} | {t['verdict']} | {t['passed']}/{t['total']} |")
        lines.append("")
    return "\n".join(lines)


def check_gate(current: dict, baseline: dict, max_drop: float = 0.0) -> tuple[bool, list[str]]:
    """Fail when a model's test pass rate drops more than max_drop vs baseline."""
    messages: list[str] = []
    ok = True
    for model, base in baseline["models"].items():
        cur = current["models"].get(model)
        if cur is None:
            ok = False
            messages.append(f"{model}: missing from current run")
            continue
        drop = base["test_pass_rate"] - cur["test_pass_rate"]
        if drop > max_drop:
            ok = False
            messages.append(
                f"{model}: test pass rate regressed from {base['test_pass_rate']:.1%} "
                f"to {cur['test_pass_rate']:.1%} (allowed drop {max_drop:.1%})"
            )
        else:
            messages.append(
                f"{model}: test pass rate {cur['test_pass_rate']:.1%} "
                f"vs baseline {base['test_pass_rate']:.1%} (ok)"
            )
    return ok, messages
