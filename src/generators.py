"""Generators. Two of them, same signature — the gate does not care which.

ScriptedGenerator makes the repo runnable with zero setup and zero API cost:
it replays a fixed list of candidates, the first of which is deliberately wrong.
ClaudeGenerator is the real thing, used when ANTHROPIC_API_KEY is present.
"""
from __future__ import annotations

import os
from typing import Sequence

from .gate import Task

MODEL = os.environ.get("VERIFIER_GATE_MODEL", "claude-sonnet-5")


class ScriptedGenerator:
    """Replays canned candidates in order. Deterministic, offline, free.

    Point of the default demo: the first candidate looks completely reasonable
    and is wrong. A human reviewer skims it and ships it. The verifier does not.
    """

    def __init__(self, candidates: Sequence[str]) -> None:
        self._candidates = list(candidates)
        self._i = 0

    def __call__(self, task: Task, feedback: list[str]) -> str:
        if self._i >= len(self._candidates):
            return self._candidates[-1]
        source = self._candidates[self._i]
        self._i += 1
        return source


class ClaudeGenerator:
    """Real generation. Failures from the previous attempt go back in as context."""

    def __init__(self, model: str = MODEL, max_tokens: int = 2000) -> None:
        try:
            from anthropic import Anthropic  # noqa: PLC0415
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("pip install anthropic  # needed for ClaudeGenerator") from exc
        self._client = Anthropic()
        self._model = model
        self._max_tokens = max_tokens

    def __call__(self, task: Task, feedback: list[str]) -> str:
        prompt = [
            task.brief,
            "",
            f"Define a function named `{task.symbol}`.",
            "Reply with Python source only — no prose, no markdown fences.",
        ]
        if feedback:
            prompt += [
                "",
                "Your previous attempt failed these checks. Fix all of them:",
                *(f"- {f}" for f in feedback),
            ]

        message = self._client.messages.create(
            model=self._model,
            max_tokens=self._max_tokens,
            messages=[{"role": "user", "content": "\n".join(prompt)}],
        )
        text = "".join(block.text for block in message.content if block.type == "text")
        return _strip_fences(text)


def _strip_fences(text: str) -> str:
    text = text.strip()
    if not text.startswith("```"):
        return text
    lines = text.splitlines()
    lines = lines[1:]
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines)
