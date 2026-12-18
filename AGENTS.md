# Guide for agents

This repository contains one agent skill, `prose`, defined in `SKILL.md`. Pass 1 lists 40 AI tells (§1 to §26 in blader/humanizer order, §27 to §31 from its patterns 30 to 34, §32 to §36 paraphrased from Wikipedia's edit-summary, comment, and artifact signs, and §37 to §40 for structural evasion). Pass 2 lists the STE80 structure rules (S1 to S15). Extensions cover bulk text (Part 2), PRs, reviews, async updates, tl;drs, and commits (Part 3), user-facing docs (Part 4), and actionable output (Part 5). Follow these rules when you change the repository.

- Write in the style the skill teaches: short sentences, active voice, simple tenses, and one term per thing.
- Keep the release version in sync in `SKILL.md` (`metadata.version`) and the latest release heading in `CHANGELOG.md`. This repository does not ship plugin manifests.
- Keep `SKILL.md` under 500 lines (Anthropic's limit) and under 3,000 words. Hold compact tables in `SKILL.md`, and place full entries and long examples in `references/` or `README.md`.
- Keep the entry format in `references/ai-tells.md`: Watch for, Problem, Before, After.
- Keep `LICENSE` a plain MIT license. Keep third-party notices current in `THIRD_PARTY_NOTICES.md` and `PROVENANCE.md`.
- Keep `SKILL.md`, `README.md`, and `references/` in sync when you add, remove, or rename a mode, tell, rule, or extension (Parts 2 to 5).
- Keep `scripts/ste_check.py` in sync with `SKILL.md` where a regex can detect the tell reliably.
- Do not copy the ASD-STE100 specification or dictionary. ASD owns the copyright. Paraphrase rules in your own words and cite only single word pairs.
- Do not claim compliance. The skill and checker give "STE style", never certified STE.

## Safety and guardrails

- Never commit credentials, tokens, private URLs, private repository names, account data, or capture artifacts. Run `python scripts/check_prose.py` before any authorized commit. It scans text files, including its own source, and skips binary assets and the ignored private blocklist. Private-content checking needs `scripts/private-blocklist.local`. A missing blocklist produces a warning.
- Never commit local operating notes. Notes taken during work in private repositories stay in private infrastructure (an operational notes file rode into the first push and needed a history rewrite to remove).
- History rewrites on MSYS git: `filter-branch` fails there. Use the commit-tree loop (`read-tree`, `rm --cached`, `write-tree`, preserve `GIT_AUTHOR_*` and `GIT_COMMITTER_*` from each source commit, `commit-tree -m`, `update-ref`). Never omit `-m` on `commit-tree` or it hangs on stdin.

## Before you publish

```bash
python scripts/ste_check.py --help
python scripts/check_prose.py
python -m unittest discover -s tests -v
python scripts/ste_check.py SKILL.md README.md AGENTS.md PROVENANCE.md
npx skills add . --list
```

## Keeping the installed skill in sync

This repository publishes at github.com/asutermo/prose. Local edits do not authorize commits, pushes, or changes to installed skills. Stop at the diff when the user asks for review first. After the user authorizes publication and installation:

1. Edit in this repository, run the publish checks above, and commit.
2. Push to GitHub (`git push` to `origin`).
3. Sync `SYNC_PAIRS` into the installed skill directory with `python scripts/check_prose.py --sync --apply` (set `HERMES_SKILLS_DIR` if needed). Never copy `scripts/private-blocklist.local`.
4. Confirm zero drift with `python scripts/check_prose.py --sync`.
