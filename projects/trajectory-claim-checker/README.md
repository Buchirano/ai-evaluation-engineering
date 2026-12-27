# Trajectory Claim Checker

Coding agents finish with a summary. Summaries round up, miscount, and
occasionally invent. This tool checks the numbers in a final message
against the ground-truth data from the run itself.

The demo ships a ground-truth record and a summary that gets two claims
wrong: it says 48 tests were added when the run added 45, and it says the
suite takes about 15 seconds when the run measured 13.2. Both are the
kind of small, confident error that passes a casual read and fails a
check.

```bash
python claim_checker.py truth.json summary.txt
```

```
tests_added        claimed=48.0 actual=45  WRONG
files_changed      claimed=7.0 actual=7  ok
lines_added        claimed=1194.0 actual=1194  ok
lines_removed      claimed=129.0 actual=129  ok
duration_seconds   claimed=15.0 actual=13.2  WRONG

3/5 claims verified
```

Durations get a tolerance (1 second here) because "about" is honest
rounding. Counts get none, because a test count is a fact.

Extending it means adding a metric to the pattern table and the ground
truth. The principle does not change: never grade a summary against
itself.
