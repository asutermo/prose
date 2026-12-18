---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Rewrite this draft README using the prose skill (Part 4 user-facing docs) and save it to README.md. Assume the reader wants to use the CLI tool, not audit internals. Keep all real commands and link internal details to `docs/development.md`.

Draft:

# logtrim

## CI and Contributor Architecture
Our CI pipeline runs 412 unit tests across Python 3.9, 3.10, 3.11, and 3.12 with a p95 benchmark of 14.2 ms on 10 MB fixtures. The internal ring buffer lives at offset 0x40 in `src/ring.py` and the module inventory includes `cli.py`, `ring.py`, `parser.py`, `filters.py`, and `metrics.py`. To build from source on air-gapped Alpine Linux 3.14, compile libzstd statically first.

## What it does
`logtrim` is a CLI tool that strips debug lines and collapses duplicate stack traces from JSON log files so you can read production errors faster.
Install it with `pip install logtrim`.
Common usage: `logtrim app.log --level error > errors.log`.
It uses American colour-free plain output by default.
