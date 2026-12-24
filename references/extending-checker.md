# Extending the checker with an external phrase corpus

Procedure for importing tell/phrase material from an outside project (cliché lists, mined corpora, style guides) into `ste_check.py` and the references. Done this way once for Slop Sans; reuse for any future source.

## Steps

1. Fetch the raw source files (raw.githubusercontent URLs via curl) into a scratch dir. Never work from a rendered page — template syntax and file lists get mangled.
2. Curate before importing. Expand brace templates (`{delve|delving} into {the nuances|the intricacies}`) into concrete phrases; drop templates whose cartesian expansion exceeds a few hundred combos and keep them as skeletons.
3. Filter false-positive categories wholesale. External slop lists tolerate aggressive flagging because their domain is LinkedIn/marketing/essays; our surfaces (PRs, replies, runbooks, docs) treat these as normal human writing:
   - Email pleasantries: "thank you for your patience", "look forward to hearing from you", "please find attached", apologies, reach-outs, sign-offs.
   - Social-engagement bait: "comment below", "follow for more", "excited to announce", gratitude/humble posts.
   - Personal-story hooks: "I used to think", "everything changed when".
   Write the filter as reusable denylist regexes over the whole phrase, not one-off deletes — the same categories recur in every source.
4. Dedupe against what the checker already covers: grep `scripts/ste_check.py`'s word list and REGEX table for each candidate token before adding anything. Also collapse near-duplicate variants (group by 3-word prefix, keep one entry with variant tails) so the reference file stays browsable.
5. Distill, don't dump. The reference file (e.g. `references/slop-cues.md`) holds the full curated list grouped by § rule, marked weak-alone. Only the highest-value multi-word cues go into the checker's REGEX table as a named block (e.g. `SLOP_SANS`), with a source comment.
6. Credit the source: add it to SKILL.md frontmatter `sources` with the repo URL and what was taken, and add a one-line pointer in the Extensions list. Do this for any borrowed material.
7. Test before landing:
   - A slop-heavy sample must light up on the new rules.
   - Ordinary human text (forum reply, runbook, changelog) must gain NO new findings — the FP filter is judged by this, not by intent.
   - Run `--terse` and `--strict` on non-empty files; empty input files crash the checker's argument handling (pre-existing), so test with content.
8. If the new block overlaps an existing regex (e.g. "plays a pivotal role" was already flagged), trim the OLD rule's alternation rather than accepting double-flagging.

## Pitfalls

- Check a candidate token against the checker's existing word list BEFORE adding it to the regex table — a word in both the WORD dict and a REGEX pattern double-flags every sighting, and symmetric duplicates (paradigm shift in both, supercharge in both) slip in when adding both tables in one pass.
- Phrase lists mined from social/marketing corpora read normal business email as slop. Importing wholesale makes the checker nag on legitimate replies — filter by surface, and gate email-specific cues behind Part 3 if they must exist.
- Keep every import decision reversible: leave the denylist filter as code (a scratch curation script can live in the workspace), so a new source reruns the same pipeline instead of a fresh hand-pass.
