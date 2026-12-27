"""Benchmark task loading and validation.

A task is one JSON object per line:

    {"id": "binary-search", "title": "...", "prompt": "...",
     "entry_point": "binary_search",
     "reference_solution": "def binary_search(arr, target): ...",
     "tests": ["assert binary_search([1,2,3], 2) == 1", ...],
     "tags": ["algorithms"], "difficulty": "easy"}
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Task:
    id: str
    title: str
    prompt: str
    entry_point: str
    reference_solution: str
    tests: list[str]
    tags: list[str] = field(default_factory=list)
    difficulty: str = "medium"

    def validate(self) -> None:
        if not self.id:
            raise ValueError("task id is required")
        if not self.tests:
            raise ValueError(f"task {self.id}: at least one hidden test is required")
        if self.entry_point not in self.reference_solution:
            raise ValueError(
                f"task {self.id}: reference solution does not define {self.entry_point}"
            )


def load_tasks(path: str | Path) -> list[Task]:
    tasks: list[Task] = []
    seen: set[str] = set()
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
        task = Task(
            id=raw["id"],
            title=raw.get("title", raw["id"]),
            prompt=raw.get("prompt", ""),
            entry_point=raw["entry_point"],
            reference_solution=raw["reference_solution"],
            tests=list(raw["tests"]),
            tags=list(raw.get("tags", [])),
            difficulty=raw.get("difficulty", "medium"),
        )
        task.validate()
        if task.id in seen:
            raise ValueError(f"duplicate task id: {task.id}")
        seen.add(task.id)
        tasks.append(task)
    if not tasks:
        raise ValueError(f"no tasks found in {path}")
    return tasks
