# PR bodies, reviews, comments, async messages, tl;drs, and commit messages

Part 3 of `SKILL.md` gives the compact rules. This file has the full templates and examples. Text drafts never authorize commits, pushes, reviews, or publication.

## PR bodies

Adapted from Humanlayer's `show-me` skill by Dex Horthy (MIT). Follow the user's requested format or the repository's PR template first. Use the fallback below only when neither supplies one.

```markdown
## Summary

<diagram, diff-sketch, or tree>

## Evidence

- **Before:** <screenshot/output/failing test run>
  **After:** <screenshot/output/passing test run>

## Merge Danger

**Door:** <one-way or two-way>

**Blast Radius:** <one-word description>
```

### Summary visual picker

Pick the smallest view that makes the change clear:

- Logic or algorithm: pseudocode.
- Runtime control flow: call tree.
- UI structure: component tree with only relevant state and module boundaries.
- File responsibility or broad refactor: shallow file tree.
- Component interaction, control flow, or data flow: Mermaid diagram.
- Local change inside an existing structure: `diff`.

Show a full block only when most of it is new, when omitted context would hide ownership or order, or when the reader needs a copyable target shape. Place each visual beside the short text it supports. Keep only the calls, files, props, states, and boundaries that answer the question.

### Evidence

Give concrete before-and-after proof. Screenshots are best for visual changes. Execution output is best for code changes: the exact failing test or error before, and the passing command output after. Never invent missing pre-fix runs or unobserved CI state.

### Merge danger

- **One-way door:** hard to roll back (destructive migrations, irreversible data writes, external API breaks).
- **Two-way door:** cheap to revert with low risk.
- **Blast radius:** one-word scope of impact (for example `auth`, `checkout`, `layout`, `CLI`).

## PR reviews

Lead with the verdict and what blocks merge. Reviewers waste time when an author must read six paragraphs to learn if a PR can land.

### Structure

1. Verdict first: `Approve`, `Request changes`, or `Comment`, followed by one sentence with the main reason if not approving.
2. Blockers before everything else: group findings as `Blocking`, `Non-blocking` (or `Nits`), and `Questions`. Omit empty groups.
3. One finding, four facts: file and line, what fails (or the risk), why it matters, and a concrete fix.
4. Never restate the diff: the author knows which files they edited. Comment only on defects, missing tests, hidden trade-offs, or unanswered questions.

<!-- ste-check-disable -->
**Before:**
> Great work on this PR! I carefully reviewed the changes to the token parser and really appreciate how clean the refactor is. Overall, the structure looks solid and preserves existing behavior well. Before we merge, there is one blocking issue to fix: in `auth/token.py` line 42, when the `Authorization` header has no space after `Bearer`, `header.split(" ")[1]` raises an `IndexError`. Please use `partition(" ")` and return HTTP 401 for empty tokens, so I am requesting changes until that is fixed. Also, minor nit: line 88 has an unused `json` import. Let me know if you have any questions!
<!-- ste-check-enable -->

**After:**
> Request changes: unhandled `IndexError` on malformed `Authorization` headers.
>
> Blocking:
> - `auth/token.py:42`: `header.split(" ")[1]` raises `IndexError` when the `Authorization` header has no space after `Bearer`. Use `partition(" ")` and return HTTP 401 for empty tokens.
>
> Nits:
> - `auth/token.py:88`: unused import `json`.

## Inline comments and issue replies

- One point per comment. Do not bundle an architectural question with three style nits in one thread.
- Put the ask or decision in the first sentence. Keep background to one sentence if needed at all.
- No heading walls. Never put `##` or `###` sections inside a short review comment or issue reply.
- Cut praise openers and clerk sign-offs. Drop "Great PR!", "Nice catch!", "I carefully reviewed...", and "Please point out any specific issues so I can address them" (§34, §38).
- Do not echo what the author wrote (§26). Reply with the delta: agree, disagree with reason, or propose the replacement line.

## Short async messages (Slack, email, status updates)

Use for team updates, escalations, approvals, and cross-team asks.

- Put the bottom line up front (BLUF): decision, status, or ask in the first sentence.
- Name the explicit ask, owner, and deadline when the reader must act.
- Skip `##` heading walls and sign-off filler. Use plain paragraphs or at most five bullets.
- State blockers and unverified gaps plainly in one line.

<!-- ste-check-disable -->
**Before:**
> Hi team, hope everyone is having a great week! Just wanted to circle back on the staging deploy. Overall, we have been carefully testing the migration scripts and everything is looking very promising. One small thing: we still need someone from Security to approve the IAM policy change before we can cut over on Thursday, and we haven't tested rollback under load yet. Let me know if you have any questions!
<!-- ste-check-enable -->

**After:**
> Staging deploy needs Security sign-off on the IAM policy PR by Wednesday 5 PM PT to hit Thursday's cutover.
> - Owner: @sec-oncall to review PR #412.
> - Unverified: rollback under load did not run yet.

## tl;drs and summaries

Use for thread catch-ups, RFC summaries, PR top-lines, and status updates.

- Verdict or outcome first: start with what happened, what changed, or what needs a decision.
- Strict budget: 1 to 3 sentences, or at most 5 bullets.
- Put discriminating words first (Part 2): start every bullet with what separates it from the others.
- No meta-lead: cut "Here is a quick summary of...", "TL;DR: In this document we...", or "Overall, ...".
- Preserve uncertainty and gaps: name open blockers or unverified items plainly in one line instead of smoothing them over.

<!-- ste-check-disable -->
**Before:**
> Here is a brief summary of the incident review. Overall, the team worked diligently to investigate the latency spike that occurred on Tuesday. At its core, the issue was caused by an exhausted DB connection pool on `api-prod` during peak traffic, highlighting the importance of capacity monitoring. As an immediate fix, we raised `max_connections` from 50 to 150. Moving forward, we plan to add an alert at 80% pool saturation. We have not yet verified whether read replicas hit the same cap during failover.
<!-- ste-check-enable -->

**After:**
> Tuesday's latency spike came from an exhausted DB connection pool on `api-prod` during peak traffic.
> - Immediate fix: raised `max_connections` from 50 to 150.
> - Planned: add an alert at 80% pool saturation.
> - Unverified: if read replicas hit the same cap during failover.

## Commit messages

- Match the repository's subject shape (read `git log -n 10 --oneline` first).
- Omit the body if the subject says everything needed. When you add a body, explain why the change exists, not a file-by-file diff recap.
- Where the repository allows custom trailers or plain body lines, list only observed commands under `Tested:` and skipped or unrun checks under `Not-tested:`. Omit custom trailers if strict Conventional Commits or trailer hooks reject them.
- Never claim test, CI, review, or merge state you did not see.
- Never put credentials, tokens, private URLs, or raw transcripts into commit text.
