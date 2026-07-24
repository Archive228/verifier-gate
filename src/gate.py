"""The gate loop: generate -> verify -> accept or feed the failure back.

Nothing is accepted because it looked right. It is accepted because a program
said so. That is the entire idea.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .verifiers import Report, Verifier


@dataclass
class Task:
    name: str
    brief: str           # what the generator is asked for
    symbol: str          # the callable the candidate must define
    verifier: Verifier   # written BEFORE any generation happens


@dataclass
class Attempt:
    n: int
    source: str
    report: Report


@dataclass
class GateResult:
    task: str
    accepted: bool
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def source(self) -> str | None:
        return self.attempts[-1].source if self.accepted and self.attempts else None

    @property
    def cost(self) -> int:
        """How many generations it took. The number the loop is judged on."""
        return len(self.attempts)


# A generator sees the task and everything that failed so far.
Generator = Callable[[Task, list[str]], str]


def run_gate(
    task: Task,
    generator: Generator,
    max_attempts: int = 5,
    on_event: Callable[[str], None] | None = None,
) -> GateResult:
    """Run until the verifier passes or the budget runs out.

    The budget matters: without it a loop that cannot satisfy its own verifier
    spins forever. Failing closed after N attempts is the honest outcome.
    """
    emit = on_event or (lambda _msg: None)
    result = GateResult(task=task.name, accepted=False)
    feedback: list[str] = []

    for n in range(1, max_attempts + 1):
        source = generator(task, feedback)
        report = task.verifier(source)
        result.attempts.append(Attempt(n=n, source=source, report=report))

        if report.passed:
            emit(f"attempt {n}: PASS")
            result.accepted = True
            return result

        emit(f"attempt {n}: FAIL ({len(report.failures)})")
        for failure in report.failures:
            emit(f"    {failure}")
        feedback = report.failures

    emit(f"rejected after {max_attempts} attempts — nothing accepted")
    return result
