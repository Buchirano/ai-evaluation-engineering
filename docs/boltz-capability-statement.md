# Boltz Automation LLC — Capability Statement

**AI annotation and evaluation, delivered with software QA discipline.**

Boltz Automation LLC is a Pennsylvania limited liability company
providing B2B software engineering AI annotation, benchmark
development, agent and model evaluation, and test infrastructure for
AI labs and data vendors.

## Services

- **Benchmark development.** Original coding benchmark tasks with
  reference solutions, hidden tests, and grading standards frozen
  before any model output is seen. Candidate defects are screened at
  pinned versions and ungradable tasks are rejected before build-out.
- **Benchmark and dataset auditing.** Existing tasks reviewed for false
  premises, leaked answers, weak tests, and grading gaps, including
  building the obvious wrong fix to expose failure paths a full suite
  misses.
- **Agent and model evaluation.** Trajectory review against session
  evidence, claim verification of final reports, rubric-based scoring,
  and regression testing for model, prompt, and harness changes.
- **Test infrastructure.** Python evaluation harnesses, Dockerized
  benchmark environments, automated scoring, and CI regression gates.

## Proof of work

This repository is the public sample. It includes a working evaluation
harness, a mutation check that judges test suites by what they catch,
a trajectory claim checker, a differential tester, a retrieval
evaluation with failure analysis, and a repository-level benchmark
pack graded in the SWE-bench format (FAIL_TO_PASS / PASS_TO_PASS) with
a published failure analysis.

Aggregate experience behind the methods: 15+ evaluation projects;
benchmark tasks authored across 11 open-source libraries; thousands of
graded runs, checks, and test executions, including differential
analysis at million-check scale and planted-fault suite comparisons.

## Engagement model

Work starts with a scoped pilot: a fixed set of tasks or evaluations, a
written grading standard, and a report a client can act on. Volume and
terms scale from the pilot. Engagements are contracted in writing,
with data handling, retention, and deletion terms agreed up front, and
performed under NDA on request.

## Contact

https://www.boltzautomation.com
