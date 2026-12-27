"""Run the repository-level benchmark pack, SWE-bench style.

For every task and every candidate: copy the codebase, overlay the
candidate's version of the changed module, then run
  - the task's hidden tests (FAIL_TO_PASS: must fail before, pass after)
  - the pre-existing suite (PASS_TO_PASS: must pass before and after)

A task counts as resolved only when every FAIL_TO_PASS test passes and
no PASS_TO_PASS test breaks.

    python run_pack.py            # writes results.json and prints a table
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
CODEBASE = ROOT / "codebase"
TASKS = ROOT / "tasks"


def run_pytest(workdir: Path, test_file: Path) -> tuple[int, int]:
    """Return (passed, failed) for one test file run in workdir."""
    target = workdir / test_file.name
    shutil.copy(test_file, target)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(target)],
        cwd=workdir, capture_output=True, text=True, timeout=120,
    )
    summary = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""
    # Parse counts from the summary line, e.g. "3 passed in 0.12s"
    import re
    m_pass = re.search(r"(\d+) passed", summary)
    m_fail = re.search(r"(\d+) failed", summary)
    m_err = re.search(r"(\d+) error", summary)
    passed = int(m_pass.group(1)) if m_pass else 0
    failed = (int(m_fail.group(1)) if m_fail else 0) + (int(m_err.group(1)) if m_err else 0)
    return passed, failed


def overlay(workdir: Path, task_dir: Path, variant: str) -> None:
    if variant == "original":
        return
    if variant == "gold":
        src_dir = task_dir / "gold"
    else:
        src_dir = task_dir / "variants" / variant
    for file in src_dir.glob("*.py"):
        shutil.copy(file, workdir / "ledgerlite" / file.name)


def evaluate(candidate_map: dict) -> dict:
    results = {}
    for task_dir in sorted(TASKS.iterdir()):
        if not task_dir.is_dir():
            continue
        variant = candidate_map.get(task_dir.name, "original")
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "repo"
            shutil.copytree(CODEBASE, workdir)
            overlay(workdir, task_dir, variant)
            f2p_pass, f2p_fail = run_pytest(workdir, task_dir / "tests_hidden.py")
            p2p_pass, p2p_fail = run_pytest(workdir, workdir / "tests" / "test_existing.py")
        results[task_dir.name] = {
            "variant": variant,
            "fail_to_pass": {"passed": f2p_pass, "failed": f2p_fail},
            "pass_to_pass": {"passed": p2p_pass, "failed": p2p_fail},
            "resolved": f2p_fail == 0 and f2p_pass > 0 and p2p_fail == 0,
        }
    return results


def main() -> int:
    candidates = json.loads((ROOT / "candidates.json").read_text(encoding="utf-8"))

    # Sanity: the untouched codebase must fail every task's hidden tests
    # and pass the whole existing suite, or the pack itself is broken.
    base = evaluate({})
    for task, r in base.items():
        assert r["fail_to_pass"]["failed"] > 0, f"{task}: hidden tests pass on the broken codebase"
        assert r["pass_to_pass"]["failed"] == 0, f"{task}: existing suite fails on the shipped codebase"
    print("pack sanity check: every task fails before, existing suite green before. OK\n")

    report = {"base": base}
    for name, cmap in candidates.items():
        results = evaluate(cmap)
        report[name] = results
        resolved = sum(1 for r in results.values() if r["resolved"])
        print(f"{name}: resolved {resolved}/{len(results)}")
        for task, r in results.items():
            mark = "RESOLVED" if r["resolved"] else "not resolved"
            extra = ""
            if r["pass_to_pass"]["failed"]:
                extra = f"  (broke {r['pass_to_pass']['failed']} existing test(s))"
            elif not r["resolved"] and r["variant"] != "original":
                extra = "  (fix incomplete)"
            print(f"  {task:38} [{r['variant']:12}] {mark}{extra}")
        print()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
