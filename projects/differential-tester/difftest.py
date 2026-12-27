"""Differential tester.

Run two implementations of the same contract over many generated inputs
and report where they disagree. Agreement on hand-picked examples proves
little; disagreement on generated cases is a defect with a reproducer
attached.

    python difftest.py

The demo compares a correct merge of two sorted lists against a flawed
one that routes through a set and silently drops duplicates.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field


@dataclass
class DiffReport:
    total: int = 0
    mismatches: int = 0
    examples: list = field(default_factory=list)

    @property
    def agreement_rate(self) -> float:
        return 1.0 - (self.mismatches / self.total) if self.total else 1.0


def differential_test(fn_a, fn_b, inputs, max_examples: int = 3) -> DiffReport:
    report = DiffReport()
    for args in inputs:
        report.total += 1
        try:
            out_a = fn_a(*args)
            err_a = None
        except Exception as exc:  # noqa: BLE001 - an exception is a result here
            out_a, err_a = None, type(exc).__name__
        try:
            out_b = fn_b(*args)
            err_b = None
        except Exception as exc:  # noqa: BLE001
            out_b, err_b = None, type(exc).__name__
        if out_a != out_b or err_a != err_b:
            report.mismatches += 1
            if len(report.examples) < max_examples:
                report.examples.append(
                    {"input": args, "a": (out_a, err_a), "b": (out_b, err_b)}
                )
    return report


def merge_sorted_correct(a, b):
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def merge_sorted_flawed(a, b):
    # Looks reasonable, passes examples without duplicates, and is wrong:
    # the set silently drops every repeated value.
    return sorted(set(a) | set(b))


def generated_inputs(count: int = 2000, seed: int = 42):
    rng = random.Random(seed)
    for _ in range(count):
        a = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        b = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 8)))
        yield (a, b)


def main() -> int:
    report = differential_test(
        merge_sorted_correct, merge_sorted_flawed, generated_inputs()
    )
    print(f"cases run:        {report.total}")
    print(f"mismatches:       {report.mismatches}")
    print(f"agreement rate:   {report.agreement_rate:.1%}")
    for ex in report.examples:
        print(f"\ninput:  {ex['input']}")
        print(f"correct: {ex['a'][0]}")
        print(f"flawed:  {ex['b'][0]}")
    if report.mismatches:
        print("\nThe implementations disagree. At least one is wrong, "
              "and every mismatch above is a ready-made failing test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
