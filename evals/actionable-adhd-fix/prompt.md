---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Write an actionable fix reply for a teammate with ADHD and save it to fix.md. Use only these facts:

- Failing test: `tests/test_auth.py:42` returns HTTP 401 instead of 200.
- Cause: `API_TOKEN` is missing from `.env.local`.
- Steps to fix:
  1. Copy `.env.example` to `.env.local`.
  2. Set `API_TOKEN=dev-local` in `.env.local`.
  3. Run `pytest tests/test_auth.py -q`.
- Total time needed: about 3 minutes.
- Next immediate check for the reader: open `.env.local` or run the copy command now.
