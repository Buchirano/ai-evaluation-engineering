# Repository Benchmark Pack

A SWE-bench-style benchmark over a small but real codebase: an
invoicing library (`ledgerlite`) with five modules, a pre-existing test
suite, documented business rules, and six defects, each filed as an
issue the way a user would file it.

Every task carries the pieces a serious repository benchmark needs:

- `issue.md` — the problem statement, written as a bug report
- `gold/` — the reference fix (the module as it should be)
- `tests_hidden.py` — FAIL_TO_PASS tests: fail on the shipped code,
  pass on the gold fix
- the codebase's own suite — PASS_TO_PASS: passes before and after, and
  catches regressions a fix introduces
- `variants/` — known flawed attempts, used to check the pack can tell
  a partial fix from a real one

```bash
python run_pack.py
```

The runner first sanity-checks the pack itself (every task must fail
before, the existing suite must be green before), then grades the
candidates in `candidates.json` and writes `results.json`.

First run: gold 6/6, a strong candidate 4/6, a weak candidate 2/6 with
one regression introduced. The failure classes are written up in
`FAILURE-ANALYSIS.md`.

The two non-gold candidates are hand-built stand-ins at known quality
levels. They exist to prove the pack discriminates before it is pointed
at live models; the runner grades model output in exactly the same
format, one module overlay per task.
