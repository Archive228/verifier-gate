"""Tests for the gate itself — not for the generated code.

The thing that has to be trustworthy here is the gate: it must reject what
fails, accept what passes, stop at the budget, and hand failures forward.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.duration import CANDIDATES, TASK
from src.gate import Task, run_gate
from src.generators import ScriptedGenerator
from src.verifiers import all_of, defines, passes_cases

GOOD = "def f(x):\n    return x + 1\n"
BAD = "def f(x):\n    return x - 1\n"
BROKEN = "def f(x)\n    return x\n"

SIMPLE = Task(
    name="increment",
    brief="add one",
    symbol="f",
    verifier=all_of(defines("f"), passes_cases("f", [(1, 2), (0, 1), (-1, 0)])),
)


class TestVerifiers(unittest.TestCase):
    def test_defines_rejects_syntax_error(self):
        self.assertFalse(defines("f")(BROKEN))

    def test_defines_rejects_missing_symbol(self):
        self.assertFalse(defines("f")("g = 1"))

    def test_passes_cases_reports_every_failure(self):
        report = passes_cases("f", [(1, 2), (0, 1), (-1, 0)])(BAD)
        self.assertFalse(report.passed)
        self.assertEqual(len(report.failures), 3)

    def test_all_of_short_circuits(self):
        report = all_of(defines("f"), passes_cases("f", [(1, 2)]))(BROKEN)
        self.assertEqual(len(report.failures), 1)  # never reached the cases


class TestGate(unittest.TestCase):
    def test_accepts_on_first_pass(self):
        result = run_gate(SIMPLE, ScriptedGenerator([GOOD]))
        self.assertTrue(result.accepted)
        self.assertEqual(result.cost, 1)

    def test_rejects_when_budget_runs_out(self):
        result = run_gate(SIMPLE, ScriptedGenerator([BAD]), max_attempts=3)
        self.assertFalse(result.accepted)
        self.assertEqual(result.cost, 3)
        self.assertIsNone(result.source)

    def test_retries_then_accepts(self):
        result = run_gate(SIMPLE, ScriptedGenerator([BAD, GOOD]))
        self.assertTrue(result.accepted)
        self.assertEqual(result.cost, 2)

    def test_failures_are_handed_to_the_next_attempt(self):
        seen: list[list[str]] = []

        def spy(task, feedback):
            seen.append(list(feedback))
            return GOOD if seen[-1] else BAD

        run_gate(SIMPLE, spy, max_attempts=2)
        self.assertEqual(seen[0], [])          # first attempt gets nothing
        self.assertTrue(seen[1])               # second gets the failures

    def test_example_task_is_honest(self):
        """The shipped demo must really fail first and really pass second."""
        result = run_gate(TASK, ScriptedGenerator(CANDIDATES))
        self.assertTrue(result.accepted)
        self.assertEqual(result.cost, 2)
        self.assertFalse(result.attempts[0].report.passed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
