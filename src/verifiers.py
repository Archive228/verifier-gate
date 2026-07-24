"""Verifiers — the part you write BEFORE the agent runs.

The whole premise: an agent may only advance when a program says it may.
A verifier is any callable that takes candidate source code and returns a Report.
"""
from __future__ import annotations

import traceback
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable


@dataclass
class Report:
    passed: bool
    failures: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.passed


Verifier = Callable[[str], Report]


def _load(source: str, symbol: str) -> Any:
    """Execute candidate source in a fresh namespace and pull out one symbol.

    NOTE: this uses exec(). It is fine for a local demo where you wrote the task,
    and NOT fine for untrusted model output on a machine you care about.
    Run it in a container/VM if the generator is a real model. See README.
    """
    ns: dict[str, Any] = {}
    exec(compile(source, "<candidate>", "exec"), ns)  # noqa: S102
    if symbol not in ns:
        raise NameError(f"candidate does not define {symbol!r}")
    return ns[symbol]


def defines(symbol: str) -> Verifier:
    """Cheapest possible gate: does the code even parse and define the thing."""

    def check(source: str) -> Report:
        try:
            _load(source, symbol)
        except Exception as exc:  # noqa: BLE001
            return Report(False, [f"{type(exc).__name__}: {exc}"])
        return Report(True)

    return check


def passes_cases(symbol: str, cases: Iterable[tuple[Any, Any]]) -> Verifier:
    """The workhorse. Every (input, expected) pair must hold exactly.

    Failures are returned as text because they are fed straight back to the
    generator as the next attempt's context — the loop closes on this string.
    """
    cases = list(cases)

    def check(source: str) -> Report:
        try:
            fn = _load(source, symbol)
        except Exception as exc:  # noqa: BLE001
            return Report(False, [f"{type(exc).__name__}: {exc}"])

        failures: list[str] = []
        for args, expected in cases:
            call_args = args if isinstance(args, tuple) else (args,)
            try:
                got = fn(*call_args)
            except Exception:  # noqa: BLE001
                failures.append(
                    f"{symbol}{call_args!r} raised:\n"
                    + traceback.format_exc(limit=1).strip()
                )
                continue
            if got != expected:
                failures.append(f"{symbol}{call_args!r} -> {got!r}, expected {expected!r}")
        return Report(not failures, failures)

    return check


def all_of(*verifiers: Verifier) -> Verifier:
    """Compose. Stops at the first verifier that fails, so cheap checks go first."""

    def check(source: str) -> Report:
        for verifier in verifiers:
            report = verifier(source)
            if not report.passed:
                return report
        return Report(True)

    return check
