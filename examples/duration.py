"""Example task: parse "1h52m" into seconds.

Chosen because it is the exact shape of thing an agent gets right at a glance
and wrong at the edges — bare "45s", a lone "2h", zero, and the case that
catches almost everyone: minutes that overflow an hour ("90m").

The verifier is written here, first. The generator never sees these cases —
it only ever sees the failures they produce.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.gate import Task  # noqa: E402
from src.verifiers import all_of, defines, passes_cases  # noqa: E402

SYMBOL = "parse_duration"

CASES = [
    ("1h52m", 6720),
    ("30m", 1800),
    ("2h", 7200),
    ("45s", 45),
    ("1h2m3s", 3723),
    ("90m", 5400),     # minutes past an hour
    ("0s", 0),
    ("10h", 36000),
]

TASK = Task(
    name="parse_duration",
    brief=(
        "Write a Python function that converts a compact duration string into a "
        "whole number of seconds. The string is made of number+unit pairs using "
        "h, m and s, in that order, and any of them may be missing. "
        'Examples of the format: "1h52m", "30m", "45s", "1h2m3s".'
    ),
    symbol=SYMBOL,
    verifier=all_of(defines(SYMBOL), passes_cases(SYMBOL, CASES)),
)


# --- Scripted candidates, for the offline demo -----------------------------
# Attempt 1 is what a confident model hands you: a clean regex that is correct
# on every case a human would think to try — and blows up on "0s", because
# `if seconds:` is False for the string "0" and the `or int(text)` fallback
# then runs on the whole input. You do not catch this by reading the diff.
ATTEMPT_1 = '''
import re

def parse_duration(text):
    match = re.match(r"(?:(\\d+)h)?(?:(\\d+)m)?(?:(\\d+)s)?", text)
    hours, minutes, seconds = match.groups()
    total = 0
    if hours:
        total += int(hours) * 3600
    if minutes:
        total += int(minutes) * 60
    if seconds:
        total += int(seconds)
    return total or int(text)
'''.strip()

# Attempt 2, written against the failures the verifier reported.
ATTEMPT_2 = '''
import re

_PATTERN = re.compile(r"(\\d+)\\s*([hms])")
_SCALE = {"h": 3600, "m": 60, "s": 1}

def parse_duration(text):
    pairs = _PATTERN.findall(text.strip().lower())
    if not pairs:
        raise ValueError(f"not a duration: {text!r}")
    return sum(int(amount) * _SCALE[unit] for amount, unit in pairs)
'''.strip()

CANDIDATES = [ATTEMPT_1, ATTEMPT_2]
