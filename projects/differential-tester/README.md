# Differential Tester

When two implementations claim the same contract, do not argue about
which is right. Generate inputs, run both, and let the disagreements
find you. Every mismatch is a defect in at least one of them, with the
failing input already attached.

The demo compares a correct sorted merge against a flawed one that goes
through a set and drops duplicates. Hand-picked examples without
duplicates pass on both. Two thousand generated cases separate them
immediately.

```bash
python difftest.py
```

Useful whenever:
- a model rewrites a function and claims nothing changed
- two models produce different answers and both sound confident
- a reference implementation exists and a candidate needs checking at
  volume, not at anecdote

The generator is seeded, so a run today and a run next month produce the
same cases and the same report.
