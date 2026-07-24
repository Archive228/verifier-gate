# verifier-gate

![license MIT](https://img.shields.io/badge/license-MIT-green) ![python 3.9+](https://img.shields.io/badge/python-3.9+-blue) ![dependencies none](https://img.shields.io/badge/dependencies-none-brightgreen) ![tests 9 passing](https://img.shields.io/badge/tests-9%20passing-brightgreen) ![built from a lecture](https://img.shields.io/badge/built%20from-a%20lecture-8A2BE2)

**An agent loop that can only ship what a program approves.**

You write the check first. The generator runs against it. Nothing is accepted
because it looked right in a diff — it is accepted because a verifier said so,
or it is not accepted at all.

Built from one line in Karpathy's *From Vibe Coding to Agentic Engineering*:

> "traditional computers can easily automate what you can **specify** in code.
> And this latest round of LLMs can easily automate what you can **verify**."
> — [10:09](https://www.youtube.com/watch?v=96jN2OCOfLs&t=609s)

Full timestamped map of lecture → code: [LECTURE.md](LECTURE.md).

---

## Run it

No install. No API key. No network.

```bash
git clone https://github.com/Archive228/verifier-gate
cd verifier-gate
./run.sh
```

```
task     parse_duration
gate     composed verifier, written before generation
source   scripted (offline)
──────────────────────────────────────────────────────────────
attempt 1: FAIL (1)
    parse_duration('0s',) raised:
    ValueError: invalid literal for int() with base 10: '0s'
attempt 2: PASS
──────────────────────────────────────────────────────────────
ACCEPTED after 2 attempt(s)
```

Attempt 1 is the interesting one. It is a clean regex that is correct on every
input a person would think to try — `1h52m`, `30m`, `2h`, `45s`. It dies on
`"0s"`, because `if seconds:` is false for the string `"0"` and the `or int(text)`
fallback then runs on the whole input. Nobody catches that by reading it.
That is the jaggedness the lecture is about, and the reason the gate exists.

With a real model:

```bash
pip install anthropic
export ANTHROPIC_API_KEY=...
./run.sh --claude
```

Same loop. The verifier does not know or care which generator produced the code.

---

## The shape

```
Task ─── brief ──────────► Generator ──► candidate source
     └── verifier ◄───────────────────────────┘
                    pass → accept
                    fail → failures become the next attempt's context
                    budget exhausted → ship nothing
```

Three files, ~200 lines total:

| file | what it is |
|---|---|
| `src/verifiers.py` | `defines`, `passes_cases`, `all_of` — composable checks. Failures come back as text because that text *is* the feedback the next attempt gets. |
| `src/gate.py` | `run_gate()` — the loop, the attempt budget, the event stream. |
| `src/generators.py` | `ScriptedGenerator` (offline, deterministic) and `ClaudeGenerator` (real). Same signature. |

## Write your own task

```python
from src.gate import Task, run_gate
from src.verifiers import all_of, defines, passes_cases
from src.generators import ClaudeGenerator

TASK = Task(
    name="slugify",
    brief="Convert a title into a URL slug: lowercase, words joined by hyphens.",
    symbol="slugify",
    verifier=all_of(
        defines("slugify"),
        passes_cases("slugify", [
            ("Hello World", "hello-world"),
            ("  padded  ", "padded"),
            ("Don't Stop", "dont-stop"),
            ("", ""),
        ]),
    ),
)

result = run_gate(TASK, ClaudeGenerator(), max_attempts=5, on_event=print)
print(result.source if result.accepted else "rejected")
```

The cases you write are the specification. Write the ones you would be
embarrassed to get wrong, then the ones you would not have thought of.

## Tests

```bash
python3 -m unittest discover -s tests -v    # 9 tests
```

They test the gate, not the generated code — including that the shipped demo
genuinely fails on attempt 1 and genuinely passes on attempt 2.

---

## Honest limits

- **`exec()` runs the candidate in-process.** Fine when you wrote the task and the
  generator is scripted. Not fine for real model output on a machine you care
  about — put it in a container or a VM first.
- **Only works where a real check exists.** Code, parsing, data shapes, math.
  There is no verifier here for "is this copy any good", and a gate that pretended
  otherwise would be worse than no gate.
- **The budget is load-bearing.** A loop that cannot satisfy its own verifier will
  burn attempts forever; `max_attempts` makes it fail closed and ship nothing.

## License

MIT — see [LICENSE](LICENSE). All code here is original; nothing is vendored.

---

Built from a real lecture, quoted verbatim with timestamps in [LECTURE.md](LECTURE.md) — not a rehash of a rehash. If it made the idea click, ⭐ it.
