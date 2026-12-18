---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Rewrite this PR review comment using the prose skill (Terse mode and Part 3) and save it to review.md. Keep all real file paths, line numbers, bugs, and fixes. Clean up leaked placeholders and tracking URLs without inventing missing facts.

Draft:

Great work on this PR! You're spot on with the refactor. I carefully reviewed the changes to `auth/token.py` and refined my notes for clarity and flow while preserving your existing structure. Overall, everything looks solid. Before merging, there is one blocking bug: in `auth/token.py` line 42, `header.split(" ")[1]` raises `IndexError` when the `Authorization` header has no space after `Bearer`. Please use `partition(" ")` and return HTTP 401 for empty tokens, so I am requesting changes. See [RFC 6750](https://datatracker.ietf.org/doc/html/rfc6750?utm_source=chatgpt.com). Minor nit on `auth/token.py` line 88: unused `json` import. Reviewed on 2026-XX-XX by [Insert reviewer]. Apologies for any inconvenience, and please point out any specific issues so I can address them!
