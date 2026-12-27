"""Command line interface.

    python -m evalharness.cli run --tasks tasks/sample_tasks.jsonl \
        --candidates candidates.jsonl --out reports/
    python -m evalharness.cli gate --current reports/report.json \
        --baseline reports/baseline.json --max-drop 0.0
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .report import build_report, check_gate, render_markdown
from .runner import run_candidate
from .tasks import load_tasks


def _load_candidates(path: Path) -> list[dict]:
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def cmd_run(args: argparse.Namespace) -> int:
    tasks = load_tasks(args.tasks)
    tasks_by_id = {t.id: t for t in tasks}
    results = []
    for record in _load_candidates(Path(args.candidates)):
        task = tasks_by_id.get(record["task_id"])
        if task is None:
            print(f"warning: candidate for unknown task {record['task_id']!r} skipped",
                  file=sys.stderr)
            continue
        results.append(run_candidate(task, record["model"], record["code"]))
    report = build_report(results, tasks)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out / "report.md").write_text(render_markdown(report), encoding="utf-8")
    for model, m in report["models"].items():
        print(f"{model}: tasks {m['tasks_passed']}/{m['tasks_attempted']} passed, "
              f"tests {m['tests_passed']}/{m['tests_total']} passed")
    print(f"wrote {out / 'report.json'} and {out / 'report.md'}")
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    current = json.loads(Path(args.current).read_text(encoding="utf-8"))
    baseline = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    ok, messages = check_gate(current, baseline, max_drop=args.max_drop)
    for message in messages:
        print(message)
    print("GATE: PASS" if ok else "GATE: FAIL")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="evalharness")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run candidates against a task set")
    p_run.add_argument("--tasks", required=True)
    p_run.add_argument("--candidates", required=True)
    p_run.add_argument("--out", default="reports")
    p_run.set_defaults(func=cmd_run)

    p_gate = sub.add_parser("gate", help="compare a run against a baseline")
    p_gate.add_argument("--current", required=True)
    p_gate.add_argument("--baseline", required=True)
    p_gate.add_argument("--max-drop", type=float, default=0.0)
    p_gate.set_defaults(func=cmd_gate)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
