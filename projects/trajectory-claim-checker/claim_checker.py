"""Trajectory claim checker.

Agent final messages make numeric claims: tests added, files changed,
lines added, how long something took. This tool verifies those claims
against the ground-truth run data instead of trusting the summary.

    python claim_checker.py truth.json summary.txt

Exit code is 0 when every claim checks out, 1 when any claim is wrong or
a metric in the ground truth is never mentioned.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# metric name -> (regex with one capture group, tolerance)
PATTERNS = {
    "tests_added": (r"added (\d+) tests", 0),
    "files_changed": (r"(\d+) files", 0),
    "lines_added": (r"([\d,]+) lines added", 0),
    "lines_removed": (r"([\d,]+) lines removed", 0),
    "duration_seconds": (r"(\d+(?:\.\d+)?) seconds", 1.0),
}


def check(truth: dict, summary: str) -> list[dict]:
    results = []
    for metric, (pattern, tolerance) in PATTERNS.items():
        if metric not in truth:
            continue
        actual = truth[metric]
        match = re.search(pattern, summary)
        if match is None:
            results.append({"metric": metric, "status": "not mentioned",
                            "claimed": None, "actual": actual})
            continue
        claimed = float(match.group(1).replace(",", ""))
        ok = abs(claimed - actual) <= tolerance
        results.append({"metric": metric, "status": "ok" if ok else "WRONG",
                        "claimed": claimed, "actual": actual})
    return results


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    truth = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    summary = Path(argv[2]).read_text(encoding="utf-8")
    results = check(truth, summary)
    bad = 0
    for r in results:
        if r["status"] != "ok":
            bad += 1
        print(f"{r['metric']:18} claimed={r['claimed']} actual={r['actual']}  {r['status']}")
    print(f"\n{len(results) - bad}/{len(results)} claims verified")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
