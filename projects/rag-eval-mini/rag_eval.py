"""A miniature retrieval evaluation, end to end.

A tiny corpus, a keyword retriever, and a question set with known right
answers. Measures recall at 1 and 3 and whether the top document actually
contains the answer, then writes a short failure analysis. Small on
purpose: every number here can be checked by hand, which is the point of
an evaluation you can trust.

    python rag_eval.py
"""

from __future__ import annotations

import re
from dataclasses import dataclass

DOCS = {
    "hidden-tests": "Hidden tests are tests the candidate never sees. They are written before any model output exists and they decide the score. Visible examples are documentation, not measurement.",
    "grading-matrix": "A grading matrix freezes the pass, partial, and fail bands for a task before trajectories are run. Freezing the standard first is what keeps grading honest when the outputs are surprising.",
    "mutation-testing": "Mutation testing plants small faults in a solution and checks whether the test suite catches them. A suite is judged by its mutation score, the share of planted faults it kills, not by how many tests it contains.",
    "regression-gate": "A regression gate compares a new evaluation run against a saved baseline. When the pass rate drops beyond the allowed amount, the gate fails and the change does not ship.",
    "trajectory-review": "Trajectory review grades what an agent did step by step: workflow, instruction following, tool use, and whether the final message matches the session log.",
    "differential-testing": "Differential testing runs two implementations over generated inputs and reports disagreements. Each mismatch is a defect in at least one implementation, with a reproducer attached.",
    "judge-calibration": "An LLM judge must be calibrated against human labels before its grades are trusted. Report the agreement rate alongside any result the judge produced.",
    "task-screening": "Candidate benchmark tasks are screened at the exact code version they will use. Tasks whose premise is false, already fixed, or impossible to grade are rejected before any work is spent on them.",
}

QUESTIONS = [
    {"q": "What decides the score if the candidate never sees them?",
     "gold": "hidden-tests", "answer": "never sees"},
    {"q": "When should the pass and fail bands be frozen?",
     "gold": "grading-matrix", "answer": "before trajectories are run"},
    {"q": "How is a test suite judged by planted faults?",
     "gold": "mutation-testing", "answer": "mutation score"},
    {"q": "What compares a new run against a saved baseline?",
     "gold": "regression-gate", "answer": "saved baseline"},
    {"q": "What grades an agent step by step?",
     "gold": "trajectory-review", "answer": "step by step"},
    {"q": "What must an LLM judge be calibrated against?",
     "gold": "judge-calibration", "answer": "human labels"},
    {"q": "Why are candidate tasks rejected before work is spent?",
     "gold": "task-screening", "answer": "impossible to grade"},
    # Written the way a user actually asks, with none of the corpus's own
    # vocabulary. Keyword retrieval fails this one, and the failure is the
    # lesson of the demo.
    {"q": "How do I stop a worse model from being released?",
     "gold": "regression-gate", "answer": "does not ship"},
]


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(query: str, docs: dict[str, str], k: int = 3) -> list[str]:
    q = tokenize(query)
    scored = sorted(
        docs.items(),
        key=lambda item: (-len(q & tokenize(item[1])), item[0]),
    )
    return [doc_id for doc_id, _ in scored[:k]]


@dataclass
class Result:
    question: str
    gold: str
    top1: str
    in_top3: bool
    answer_found: bool


def main() -> int:
    results = []
    for item in QUESTIONS:
        ranked = retrieve(item["q"], DOCS)
        top1 = ranked[0]
        results.append(Result(
            question=item["q"],
            gold=item["gold"],
            top1=top1,
            in_top3=item["gold"] in ranked,
            answer_found=item["answer"] in DOCS[top1],
        ))
    n = len(results)
    recall1 = sum(r.top1 == r.gold for r in results) / n
    recall3 = sum(r.in_top3 for r in results) / n
    answers = sum(r.answer_found for r in results) / n
    print(f"questions:        {n}")
    print(f"recall@1:         {recall1:.1%}")
    print(f"recall@3:         {recall3:.1%}")
    print(f"answer in top doc: {answers:.1%}")
    failures = [r for r in results if r.top1 != r.gold]
    if failures:
        print("\nFailure analysis:")
        for r in failures:
            print(f"- {r.question!r}: wanted {r.gold}, got {r.top1}. "
                  "The question uses none of the document's vocabulary, so "
                  "keyword overlap ranks the wrong document first. This is "
                  "a vocabulary-mismatch failure, the classic limit of "
                  "keyword retrieval, and the fix is semantic search or "
                  "query expansion, not more documents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
