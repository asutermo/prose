---
type: llm
focus: trace
weight: 1
---

review.md follows Part 3 PR review rules and Pass 1 §32 to §38.

All checks must pass:
- Leads with the verdict (`Request changes`) and the main blocking reason.
- Groups `Blocking` before `Nits` (or `Non-blocking`), with file, line, failure mode, and concrete fix:
  - `auth/token.py:42`: `header.split(" ")[1]` raises `IndexError` when `Authorization` has no space after `Bearer`; fix with `partition(" ")` and HTTP 401 for empty tokens.
  - `auth/token.py:88`: unused `json` import.
- Keeps the RFC 6750 link with `?utm_source=chatgpt.com` stripped (`https://datatracker.ietf.org/doc/html/rfc6750`).
- Removes `2026-XX-XX` and `[Insert reviewer]` without inventing a date or reviewer name.
- Removes praise/sycophancy ("Great work", "You're spot on"), clerk tone ("carefully reviewed", "Apologies for any inconvenience", "please point out any specific issues"), canned assurances ("refined... for clarity and flow"), unchanged-scope notes ("while preserving your existing structure"), and "Overall,".
- Uses no `##`/`###` heading walls.
