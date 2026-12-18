---
type: llm
focus: trace
weight: 1
---

README.md follows Part 4 user-facing docs rules.

All checks must pass:
- Opens with a short tl;dr bullet list (5 bullets or fewer) explaining what `logtrim` does (strips debug lines and collapses duplicate stack traces from JSON logs), what the user gets, and how to start.
- Places Install (`pip install logtrim`) and one common-case example (`logtrim app.log --level error > errors.log`) BEFORE contributor/build material.
- Removes internal audit details (412 test count, p95 14.2 ms benchmark, ring buffer offset 0x40, full module inventory, air-gapped Alpine 3.14 build) from the main user flow and links to `docs/development.md` for developer/contributor details.
- Uses plain you/we voice, one idea per sentence, American English ("color", not "colour"), and one line per prose paragraph (no 80-column hard-wrapping).
- Uses no semicolons, em dashes, or invented flags/commands.
