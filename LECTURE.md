# The lecture this repo implements

**Andrej Karpathy — "From Vibe Coding to Agentic Engineering"**
https://www.youtube.com/watch?v=96jN2OCOfLs · 29:42

Every quote below is verbatim from the video's transcript, lightly cleaned of
auto-caption stutters only (`training uh training` → `training`). Timestamps
point at where the line is spoken. Nothing here is paraphrased.

---

## The claim the repo is built on

> **10:09** — "traditional computers can easily automate what you can **specify**
> in code. And this latest round of LLMs can easily automate what you can
> **verify** in a certain sense."

That is the whole thesis. If verification is what sets the ceiling on what a model
can automate, then the verifier is not test infrastructure you add at the end —
it is the thing that decides what the loop is even allowed to do.

So in this repo you write the verifier first, and the loop cannot advance past it.

> **10:35** — "they end up basically progressing and creating these like jagged
> entities that really peak in capability in kind of like verifiable domains like
> math and code and adjacent. And kind of like stagnate and are a little bit
> rougher on the edges when things are not in that space."

Jaggedness is why a passing eyeball is worthless: the same model that nails the
happy path is "rougher on the edges" one input over. `examples/duration.py` is
built to show exactly that — attempt 1 is right on everything a human would try.

---

## Map: lecture → file

| MM:SS | what he says | where it lives here |
|---|---|---|
| 10:09 | automate what you can **verify** | `src/verifiers.py` — verifier is the first-class object, written before generation |
| 10:35 | models are **jagged**, peak in verifiable domains | `examples/duration.py` — the edge case (`"0s"`) that a review misses |
| 12:06 | "you need to actually be **in the loop** a little bit and you need to treat them as tools and you do have to kind of stay in touch with what they're doing" | `src/gate.py::run_gate(on_event=...)` — every attempt and every failure is printed, not swallowed |
| 15:57 | "vibe coding is about **raising the floor** for everyone in terms of what they can do in software" | the `ScriptedGenerator` path: it runs for anyone, no key, no install |
| 16:06 | "agentic engineering is about **preserving the quality bar** of what existed before in professional software" | `max_attempts` + `GateResult.accepted` — the loop fails closed and ships nothing rather than lowering the bar |
| 18:37 | "most people are still not refactored their hiring process for agentic engineer capability" | `tests/test_gate.py` — the tests cover the *gate*, not the generated code |

---

## What the repo deliberately does not do

He is careful about jaggedness in non-verifiable domains, and so is this:

> **15:17** — "everything can be made verifiable to..."

Not everything can. This harness only helps where you can write a real check.
If your task is "write a good landing page", there is no verifier here to save
you, and a gate that pretends otherwise would be worse than none.
