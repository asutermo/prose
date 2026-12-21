# Changelog

## 5.7.0

- Ported checker upgrades from `Dodaios/ste80-humanizer` v4.1.0 and v4.2.0 (MIT, PRs #5, #6, #7, #11 by @mvanhorn, @Rinn, and @rubenluetke): `--compare ORIGINAL REWRITE` and `--check-additions` fidelity diffing, `--select`/`--ignore`/`--list-rules`/`--max-findings`, rule-scoped `<!-- ste-check-disable/enable/disable-next-line -->` directives with `directive` findings on unknown rules, nested code fences, Unicode word counting, curly-apostrophe normalization, en-dash numeric ranges, linear-time delimiter handling, and UTF-8 pipe support on Windows.
- Added full upstream MIT copyright notice and contributor citations in `THIRD_PARTY_NOTICES.md`, `PROVENANCE.md`, and `README.md`, and migrated inline suppression markers in `README.md` and `references/pr-and-reviews.md` to upstream syntax.

## 5.6.0

- Added explicit rule precedence (Fidelity > Safety and warnings > User sample or repository template > Active mode and Part > Pass 2 > Pass 1 weak tells) and resolved layer conflicts across Part 5 vs. Terse/Part 3, Part 2 continuous verbs vs. S7/S8, §19 decorative vs. key-value bold labels, and Part 3 commit trailers.
- Trimmed `SKILL.md` from 3,939 words to under 3,000 words for auto-load efficiency while keeping all rules, IDs, and reference pointers intact.
- Expanded Pass 1 from 36 to 40 tells with Group I (§37 non-committal both-sides closers, §38 sycophantic technical validation, §39 ungrounded quantification, §40 table-as-prose filler) in `SKILL.md`, `README.md`, and `references/ai-tells.md`.
- Added short async message guidance (Slack, email, status updates) to Part 3 and `references/pr-and-reviews.md`, synced `references/word-swaps.md` with v5.5.0/v5.6.0 swaps and wrappers, and upstreamed the Google Docs flattened-table note in `SKILL.md`.
- Upgraded `scripts/ste_check.py`: fixed 4-space list continuation skipping, blockquote list parsing, and short-label colon splitting; fixed false positives on `including`, `harness` (noun), `verify` (80% mode), mid-sentence `actually`, and headings; skipped straight double quotes by default (`--check-quotes` opts in); added `§`/`S` rule IDs, `<!-- ste-check: off/on/ignore-next-line -->` directives, en-dash and spaced-hyphen checks (§8), §19/§20/§29/§30/§36/§37/§38/§39 checks.
- Upgraded `scripts/check_prose.py`: added `github_pat_`, `glpat-`, `sk-ant-`, and `AIza` secret patterns, binary-safe sync including `assets/ste100-overview.png`, and explicit `--sync --apply` mode (blocked if secret scan fails).
- Added five behavioral evals under `evals/`: `terse-status-reply`, `pr-review-and-comment`, `actionable-adhd-fix`, `unsupported-claim-refusal`, and `readme-user-facing`.
- Dogfooded repository docs (`README.md` reordered for Part 4, fixed curly quotes, semicolons, long sentences, hard wraps, stale counts, and Wikipedia CC BY-SA vs. MIT paraphrase provenance) and enforced `ste_check.py` in CI without `|| true`.

## 5.5.0

- New **Terse** mode for chat replies, tl;drs, PR reviews, inline comments, and status updates: enforces Pass 1 tells, active voice (S6), one term per thing (S11), output budgets, wrapper cuts, and relaxed S4 fragments in bullets and comments. Light mode now also covers synonym cycling (S11).
- Expanded Part 3 into PR bodies, PR reviews, inline comments, issue replies, tl;drs, and commit messages, with full templates and examples in new `references/pr-and-reviews.md`.
- Expanded Pass 1 from 31 to 36 AI tells aligned with Wikipedia's Signs of AI writing through late 2026: reversed negative parallelisms (§1), updated AI vocabulary (§12), debate/significance inflation (§13), primary/tertiary source-existence filler (§17), 2026 source-usage disclaimers (§23), plus Group H (§32 canned edit-summary assurances, §33 stating what was not changed, §34 clerk/support comment tone, §35 section wrap-up openers, §36 leaked placeholders and LLM `utm_source` URLs).
- Filled out `references/ai-tells.md` with full Watch for / Problem / Before / After entries for §27 to §36 so every tell in `SKILL.md` has a complete reference entry.
- Moved Part 2's full rationale and research citations into `references/text-at-scale.md` and trimmed `SKILL.md` by ~800 words (292 lines) while adding new coverage.
- Added `--terse` mode, wordy wrapper swaps, and regex checks for the new tells and raw tracking URLs to `scripts/ste_check.py`, with regression tests in `tests/test_checks.py`.
- Added `references/actionable-output.md`, `references/text-at-scale.md`, and `references/pr-and-reviews.md` to `SYNC_PAIRS` in `scripts/check_prose.py` and added a test so future reference files cannot be omitted.

## 5.4.0

- New Part 5: actionable output for a reader with ADHD, adapted from the i-have-adhd skill by Ayoub Ghriss (MIT). Ten rules: lead with the next action, number multi-step work, end with one concrete next action, suppress tangents, restate state every turn, specific time estimates, visible wins, matter-of-fact errors, capped visible lists, no preamble or closers. Includes when to break the rules and a pre-send check.
- New `references/actionable-output.md` with the full rules, exceptions, and pre-send check.
- Attribution added to SKILL.md metadata, PROVENANCE.md, THIRD_PARTY_NOTICES.md and README.md.
- Part 5 reconciled with the rest of the skill: no wrapper-question endings (§22), no semicolons (S15), restate-state distinguished from recap, time estimates never added to rewrites, sample-voice and fidelity precedence stated, list caps keep every step.

## 5.3.0

- Fidelity rules now override every style rule and Strict mode. The skill keeps advice, permission, conditions and association as written.
- Strict mode in `scripts/ste_check.py` no longer suggests "should" to "must", "may" to "can" or "would" to "will". It flags each modal with advice on keeping its meaning.
- Part 2 keeps each item's completed, active or planned state and no longer fills a uniform template with invented details.
- Part 3 follows the user's requested format or the repository's PR template first.
- Corrected examples in `references/` and the README so that no "After" adds a fact the "Before" lacks.
- `scripts/check_prose.py` no longer prints matched secrets, blocklist entries or sync diffs. Unreadable files and a missing `--sync` target now fail. The scanner is now part of the sync set.
- Added checker regression tests in `tests/`, run in CI.
- Added evals for faithful rewrites, mixed-state status lists and repository PR templates.
- Removed the Claude plugin install instructions. This repo does not ship plugin manifests.

## 5.2.0

- Added scripts/check_prose.py: a secrets/PII and private-content scanner that must pass before any commit, plus a --sync mode that diffs the repo against the installed Hermes skill copy.
- Added .gitignore (Python artifacts, scratch, editor and OS files, local skill copies).
- AGENTS.md now documents the publish checks and the repo-to-GitHub-to-installed-skill sync workflow.
- Removed references/repo-pass-notes.md, private operational notes that rode into the initial push, and purged it from history with a commit-tree rewrite (filter-branch does not work on MSYS git). Metadata preserved.

## 5.1.1

- Added PROVENANCE.md: a file-by-file breakdown of what is verbatim Dodaios/ste80-humanizer content and what is new in this repo, linked from the top of the README.

## 5.1.0

- New Part 4: user-facing docs rules, adapted from landaire/config. The standing assumption is that a README's reader is a user, not an auditor: tl;dr first, usage before contributor material, common case plus one example, internal detail in a linked developer doc, plain you/we voice.
- The rules live in full in references/user-facing-docs.md, compact in SKILL.md.
- README now states that prose is a standalone skill that started from Dodaios/ste80-humanizer, not a fork.

## 5.0.0

- Renamed the skill to `prose`. It now covers three text surfaces, not one:
  - Pass 1 grew from 26 to 31 AI tells. The new §27 to §31 come from blader/humanizer patterns 30-34: forced metaphors, dramatic fragmentation, rhetorical questions answered immediately, sentence-opener tics, and reassurance kickers. The marketing and blog cliché list moved into SKILL.md.
  - New Part 2: the five readability principles for bulk text (lists, tables, feeds), from Full Stack Data Lab's October 2026 post.
  - New Part 3: the PR body template and commit message rules, adapted from Humanlayer's show-me skill.
- SKILL.md stays under 500 lines (322). The checker flags only protected literals in the new parts.


## 4.0.0

- SKILL.md is now 217 lines instead of 573, and about 2,650 words instead of 6,250. Pass 1 and Pass 2 are compact tables with one example per group.
- The full entries for the 26 AI tells moved to `references/ai-tells.md`. The worked example moved to `references/worked-example.md`.
- AGENTS.md now sets a limit of 500 lines for SKILL.md.

## 3.2.1

- LICENSE is now a plain MIT license. The blader/humanizer MIT notice moved to `THIRD_PARTY_NOTICES.md`.

## 3.2.0

- Cut SKILL.md down to what the model needs. The story of Karpathy's post, the note about the graphic and the sources moved out. They are in the README.
- Fixed a sentence in the README that had an AI tell.

## 3.1.0

- Renamed from `humanizer-ste80` to `ste80-humanizer` ("STE80 Humanizer"). Install with `npx skills add Dodaios/ste80-humanizer`. The slash command is now `/ste80-humanizer`.

## 3.0.0

- Rewrote SKILL.md from top to bottom for readability.
- New section "How to read this skill": two passes, §1 to §26 for AI tells, S1 to S15 for structure, the same fields in every entry.
- New section "The method": Karpathy's full tip, the ladder from writing to diagrams, HTML and video, why STE works on LLMs, a table of what 100% and 80% mean, and a note on errors in the graphic that came with his post.
- Pass 1 now covers all 26 patterns of blader/humanizer in the same order (adds hyphenated pairs, vague association, repeated heading, borrowed authority with prestige lists, and others), each with Watch for, Problem, and new Before/After examples. The MIT notice of blader/humanizer is in LICENSE.
- Pass 2 has 15 S-rules, each with 80% and Strict levels and examples.
- New worked example that shows the text after Pass 1 and after Pass 2.
- Return formats now include file mode, embedded mode and review mode.

## 2.0.0

- Renamed from `ste80` to `humanizer-ste80`. The skill is now a general humanizer that uses STE80 as its method.
- New Part 1: 23 AI tells in five groups (staging, rhythm, inflation, formatting, chat residue), inspired by Wikipedia's "Signs of AI writing" and blader/humanizer.
- Part 2: the 23 STE80 structure rules, now in compact form. The full rules with before and after examples moved to `references/ste80-rules.md`.
- New modes: Humanize (default), Light, Strict STE.
- New sections: Voice (match a writing sample), "Human quirks" to keep, contradiction flag in the fidelity rules.
- `ste_check.py` now also flags AI tells: not-X-but-Y, chatbot openers and closers, run-ups, fake depth, stacked hedges, vague authority, "-ing" riders, inflated significance and curly quotes.
- New eval case: `humanize-linkedin-post`.

## 1.0.0

- First release.
- 80% mode (default) and strict mode.
- 23 rules in six groups (sentences, verbs, words, structure, punctuation, what 80% relaxes), with before and after examples.
- Fidelity rules: keep every fact, keep uncertainty at its strength, add nothing.
- `references/word-swaps.md`: plain alternatives in ten groups, including typical LLM vocabulary.
- `references/strict-mode.md`: paraphrased ASD-STE100 Issue 9 rule sections and a final checklist.
- `scripts/ste_check.py`: dependency-free heuristic linter.
