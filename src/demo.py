"""Runnable demo. `./run.sh` lands here."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.duration import CANDIDATES, TASK  # noqa: E402
from src.gate import run_gate  # noqa: E402
from src.generators import ClaudeGenerator, ScriptedGenerator  # noqa: E402

BAR = "─" * 62


def main(argv: list[str]) -> int:
    use_claude = "--claude" in argv
    generator = ClaudeGenerator() if use_claude else ScriptedGenerator(CANDIDATES)

    print(BAR)
    print(f"task     {TASK.name}")
    print("gate     composed verifier, written before generation")
    print(f"source   {'claude' if use_claude else 'scripted (offline)'}")
    print(BAR)

    result = run_gate(TASK, generator, max_attempts=5, on_event=print)

    print(BAR)
    if result.accepted:
        print(f"ACCEPTED after {result.cost} attempt(s)")
        print()
        print(result.source)
    else:
        print(f"REJECTED after {result.cost} attempt(s) — nothing shipped")
    print(BAR)
    return 0 if result.accepted else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
