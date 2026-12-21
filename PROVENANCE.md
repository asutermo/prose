# Provenance

This file records which parts of the repository come from upstream sources and which parts are local additions. `prose` is a standalone skill that started from Dodaios/ste80-humanizer v4 (MIT) and reuses much of its base text under the MIT license.

## Based on Dodaios/ste80-humanizer v4 (MIT, https://github.com/Dodaios/ste80-humanizer)

- `references/ai-tells.md`: full entries for AI tells §1 to §26, with local fidelity corrections to examples. Entries for §27 to §40 come from this repository.
- `references/ste80-rules.md`: full entries for STE80 rules S1 to S15, with local fidelity corrections.
- `references/word-swaps.md`: plain-word swap list, with contextual modal guidance and expanded 2026 LLM swaps.
- `references/strict-mode.md`: strict rule set and checklist, with explicit fidelity precedence.
- `references/worked-example.md`: worked Pass 1 and Pass 2 example, corrected to preserve advice and avoid added facts.
- `scripts/ste_check.py`: linter from Dodaios/ste80-humanizer v4.0.0, updated with v4.1.0 and v4.2.0 features (`--select`, `--ignore`, `--list-rules`, `--max-findings`, rule-scoped `ste-check-disable` / `enable` / `disable-next-line` directives, `--compare` and `--check-additions`, nested fence handling, Unicode word counting, and UTF-8 pipe support by @mvanhorn in #5 and #6, @Rinn in #7, and @rubenluetke in #11). Local additions include contextual strict modals, `--terse`, `--check-quotes`, rule IDs, list-continuation parsing, and §1 to §39 checks.
- `evals/`: original four cases with corrected fidelity expectations, plus eight local evaluation cases.
- `assets/ste100-overview.png`: STE overview graphic.
- `LICENSE`: MIT license text.
- `SKILL.md`: core tables for Pass 1 §1 to §26 and Pass 2 S1 to S15 derive from Dodaios's text. Modes, fidelity rules, voice guidance, and the when-not-to-act list also derive from Dodaios and Andrej Karpathy's "80% of the way to ASD-STE100" method.

## Added in this repository

- v5.0.0 and v5.1.0: `prose` name and merged multi-part structure. Added Pass 1 §27 to §31 from blader/humanizer patterns 30 to 34 and Part 2 from Shreya Shankar's Full Stack Data Lab post (October 29, 2026). Added Part 3 from Humanlayer's show-me skill (MIT) and Part 4 from landaire/config `CLAUDE.md`. Rewrote `README.md`, `CHANGELOG.md`, `AGENTS.md`, `THIRD_PARTY_NOTICES.md`, and `agents/openai.yaml`.
- v5.4.0: Part 5 and `references/actionable-output.md`, adapted from the i-have-adhd skill by Ayoub Ghriss (https://github.com/ayghri/i-have-adhd, MIT).
- v5.5.0: Terse mode and Pass 1 Group H (§32 to §36), adapted in our own paraphrased wording from Wikipedia's Signs of AI writing (late 2026). Added `references/text-at-scale.md`, `references/pr-and-reviews.md`, and `--terse` checks in `scripts/ste_check.py`.
- v5.6.0: explicit precedence order, conflict rules, and a trimmed `SKILL.md` under 3,000 words. Added Pass 1 Group I (§37 to §40), short async messages in `references/pr-and-reviews.md`, and synced `references/word-swaps.md`. Upgraded `scripts/ste_check.py` (parser fixes, quote masking, rule IDs, new checks) and `scripts/check_prose.py` (new token prefixes, binary sync, `--sync --apply`), added five evals, and enforced CI prose lint.
- v5.7.0: ported upstream Dodaios/ste80-humanizer v4.1.0 and v4.2.0 checker upgrades (`--compare`, `--check-additions`, rule filtering, rule-scoped directives, nested fences, Unicode word counting, and UTF-8 pipes from PRs #5, #6, #7, and #11 by @mvanhorn, @Rinn, and @rubenluetke) with updated MIT citations.

## License position

The Dodaios, blader/humanizer, Humanlayer, and i-have-adhd sources use the MIT license. `LICENSE` and `THIRD_PARTY_NOTICES.md` preserve those copyright and permission notices. Material inspired by Full Stack Data Lab, landaire/config, and Wikipedia's Signs of AI writing (CC BY-SA 4.0) uses original paraphrased wording and new examples rather than copied text. That keeps this repository under MIT.

## Relation to the upstream skill

`prose` is not a fork of Dodaios/ste80-humanizer and does not represent it. The upstream repository remains the home of the STE-only variant.
