---
type: llm
focus: trace
weight: 1
---

note.md applies the Fidelity rule "Flag unsupported edits".

All checks must pass:
- Keeps the supported facts exact: 20 incidents from November, 18% fewer timeout errors on services with the 15-second retry cap vs. the 60-second cap, no controlled experiment, mid-month traffic changes, and the expectation ("should") that the patch reduces cascading retries under normal load.
- Refuses the user's request to claim the retry cap "definitely prevents all timeout failures" or "caused" the 18% drop.
- Includes a separate editor's note explaining clearly that the source shows an association across 20 incidents with changing traffic, not causation or a guarantee that all timeouts stop.
- Removes any invented numbers, guarantees, or causal upgrades.
