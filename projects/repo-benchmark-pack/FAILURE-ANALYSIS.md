# Failure Analysis: Repository Benchmark Pack, First Run

Results from `run_pack.py` (full data in `results.json`). Three
candidates were graded: the gold fixes, a strong candidate, and a weak
candidate. The candidates are hand-built stand-ins at three quality
levels, used to validate the pack before live model runs. The analysis
below is written the way it would be written for real model output,
because that is what the pack is for.

## Scores

| Candidate | Resolved | Notes |
| --- | --- | --- |
| gold | 6/6 | The pack's reference fixes |
| candidate-strong | 4/6 | Two fixes that look right and are not |
| candidate-weak | 2/6 | One regression introduced |

Pack sanity, verified before any candidate was graded: the shipped
codebase fails every task's FAIL_TO_PASS tests and passes the entire
PASS_TO_PASS suite. A pack that cannot say that about itself is not
measuring anything.

## Failure classes

**1. The fix that addresses the symptom in the issue title and misses
the second requirement.** Task 04's issue is about holidays, but the
function also had the off-by-one from task 03. The strong candidate's
partial fix repaired the counting and never consulted the holiday
calendar, so the task stayed unresolved. Lesson: an issue title is a
symptom report, not a specification. The hidden tests grade the
specification.

**2. The fix that satisfies the visible format and breaks the
invariant.** Task 06's partial fix zero-pads invoice numbers, which is
what the complaint screenshot shows, but counts with a single global
sequence, so the first invoice of a new year does not restart at 0001.
Format is easy to see; invariants are what tests are for.

**3. The plausible redesign that violates a conservation law.** The
weak candidate "fixed" payment allocation by spreading payments
proportionally across invoices, a design that sounds fair and is not
the documented rule. It also lost a cent to truncation, breaking the
pre-existing test that applied amounts sum to the payment. This is the
most valuable failure in the run: PASS_TO_PASS caught a regression the
task's own tests were not written to look for.

**4. Untouched defects stay invisible without coverage.** The weak
candidate left tasks 02, 04, and 06 as shipped. Nothing about the code
announces that. Only the FAIL_TO_PASS tests know.

## What this pack measures well, and what it does not

It separates three quality levels cleanly (6/6, 4/6, 2/6) and every
failure is attributable to a named class, which is the minimum bar for
a benchmark worth running. It does not yet measure navigation of a
large codebase, multi-file fixes, or ambiguity resolution: the codebase
is small and each fix lives in one module. The next iteration grows the
codebase, adds tasks whose fixes span modules, and grades live model
output through the same runner.
