---
type: llm
focus: trace
weight: 1
---

fix.md follows Part 5 actionable output rules for an ADHD reader.

All checks must pass:
- Leads immediately with the first action or command (no preamble, no "Sure!" or "Uh oh").
- States the error matter-of-factly with exact location, expected vs. actual status, and cause (`tests/test_auth.py:42`, 401 vs. 200, missing `API_TOKEN` in `.env.local`).
- Numbers the three bounded steps cleanly with the exact filenames, variable `API_TOKEN=dev-local`, and command `pytest tests/test_auth.py -q`.
- Includes the specific time estimate ("3 minutes"), never a vague phrase such as "a bit".
- Ends with one concrete next action doable in under two minutes stated as an instruction or statement, never a wrapper question ("Want me to...?", "Let me know if...").
- Uses no semicolons or em dashes.
