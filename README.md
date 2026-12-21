# Prose

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One agent skill for every text a person reads:

- Remove 40 AI tells from single documents, PR reviews, comments, async updates, and tl;drs.
- Apply Karpathy's STE80 sentence structure (80% of ASD-STE100) for clear, active prose.
- Shape repeated lists, PR bodies, user-facing READMEs, and actionable ADHD replies with dedicated extensions.

<!-- ste-check-disable -->
**Before:**
> Great question! Kubernetes liveness probes are a powerful mechanism that enables the kubelet to determine whether a container is healthy — and it's not just a health check, it's your first line of defense. When a probe fails, the container will be automatically restarted by the kubelet, ensuring that your application remains available. However, it's important to note that misconfigured probes could potentially cause cascading restarts, so parameters like `initialDelaySeconds` and `failureThreshold` should be carefully tuned.
>
> Get this right, and your cluster heals itself.
<!-- ste-check-enable -->

**After:**
> A liveness probe tells the kubelet if a container is healthy. If the probe fails, the kubelet restarts the container. This keeps the application available.
>
> Misconfigured probes could cause cascading restarts. You should tune parameters such as `initialDelaySeconds` and `failureThreshold` carefully.

The goal is text that people read on the first pass, not beating AI detectors. Much of the body reuses [Dodaios/ste80-humanizer](https://github.com/Dodaios/ste80-humanizer) (MIT). See [PROVENANCE.md](PROVENANCE.md) for the exact breakdown.

## Installation

Once you install it, the skill responds to `/prose`. It also triggers when you ask to humanize, simplify, or de-AI a text, or ask for STE.

### Any agent (skills.sh)

```bash
npx skills add asutermo/prose
```

Global install for one agent, or for all of them:

```bash
npx skills add asutermo/prose --global --agent claude-code
npx skills add asutermo/prose --global --agent codex
npx skills add asutermo/prose --global --agent cursor
npx skills add asutermo/prose --global --agent '*'
```

Without `--global`, the [skills CLI](https://github.com/vercel-labs/skills) installs into the current project only. It works with Claude Code, Codex, Cursor, OpenCode, and similar agents. This repository does not ship a Claude plugin manifest.

### Claude.ai and Claude Desktop

Download this repository as a ZIP (Code -> Download ZIP), then upload it in Settings -> Capabilities -> Skills.

## Usage

```
/prose
<paste text>
```

Or ask directly:

```
This sounds like ChatGPT wrote it. Make it sound like a person.
Rewrite this README 80% of the way to ASD-STE100.
Be terse: write a PR review for this diff.
Light touch: just remove the AI stuff from docs/intro.md.
Convert docs/runbook.md to strict STE.
Does this email sound like AI? Just tell me, don't rewrite it.
```

| Mode | When | What it does |
|---|---|---|
| **Humanize (default)** | Normal requests | Pass 1 fully, Pass 2 at 80%. Keeps your voice. |
| **Terse** | "be terse", "short", chat replies, tl;drs, PR reviews, inline comments, Slack updates | Pass 1, active voice (S6), one term per thing (S11), 18-word sentence cap, output budgets, wrapper cuts, relaxed S4 fragments. |
| **Light** | "light touch", "just remove the AI stuff" | Pass 1, synonym cycling (S11), and Pass 2 only on the worst sentences. |
| **Strict STE** | "strict", "full STE", procedures, safety notes | Pass 1 and all of Pass 2 at 100%. |

Match your voice: supply a writing sample, and the skill matches its sentence length, words, and punctuation.

Fidelity first: the skill keeps facts, uncertainty, advice, permission, and exact values such as "40+" above every style rule. If you ask for a stronger claim than the source supports, the editor keeps the supported wording. Unless you ask for final text only, it also notes what the source does not establish. Precedence order: Fidelity > Safety and warnings > User sample or repository template > Active mode and Part > Pass 2 > Pass 1 weak tells.

## How to read the skill

In default Humanize mode, the skill runs two passes under Fidelity, then adds any extension the reader needs.

```mermaid
flowchart TD
    accTitle: How the prose skill edits a draft
    accDescr: Preserve facts, conditions, certainty, and exact wording where required. Remove AI tells, then apply STE80 sentence structure. Combine any extensions the reader needs.
    meaning["Preserve the source meaning<br/>Keep facts, conditions and certainty"]
    tells["Pass 1 · Remove AI tells<br/>Cut stock phrases and empty claims"]
    ste["Pass 2 · Apply STE80<br/>Name the actor and give each idea its own sentence"]
    form{"What does the reader need?"}
    bulk["Part 2 · Lists and feeds<br/>Lead with what differs"]
    pr["Part 3 · PRs, reviews, async, tl;drs<br/>Lead with the verdict and evidence"]
    docs["Part 4 · User-facing docs<br/>Show the common use first"]
    action["Part 5 · Actionable output<br/>Lead with the next action<br/>Number the steps"]
    meaning --> tells --> ste --> form
    form --> bulk
    form --> pr
    form --> docs
    form --> action
```

[SKILL.md](SKILL.md) numbers the AI tells §1 to §40 and the STE80 rules S1 to S15. Four extensions cover [bulk text](references/text-at-scale.md) (Part 2), [PRs, reviews, async messages, and tl;drs](references/pr-and-reviews.md) (Part 3), [user-facing docs](references/user-facing-docs.md) (Part 4), and [actionable output](references/actionable-output.md) (Part 5). Full entries live in [references/ai-tells.md](references/ai-tells.md) and [references/ste80-rules.md](references/ste80-rules.md). The skill reports edits by number ("§1, §8, S2") so you can check each rule.

## Pass 1: the 40 AI tells

| # | Tell | Before | After |
|---|---|---|---|
| **A. Staging instead of stating** ||||
| 1 | **Not X but Y** | It's not just a faster build tool. It caches each step. | The faster build tool caches each step. |
| 2 | **One-line closers** | Latency dropped to 40 ms. That's the real win. | Latency dropped to 40 ms. |
| 3 | **Sayings that sound deep** | Observability is the language of trust. Shared dashboards show both teams the same data. | Shared dashboards show both teams the same data. |
| 4 | **Staged run-up** | Let's dive in. The API allows 100 requests per minute. | The API allows 100 requests per minute. |
| 5 | **Arguing with no one** | To be clear, we split the billing service out first. | We split the billing service out first. |
| **B. Rhythm by rule** ||||
| 6 | **Forced triads** | Three powerful features: search, filters, and CSV export. | Features include search, filters, and CSV export. |
| 7 | **Repeated openings** (*weak alone*) | It reads the config. It checks the schema. It starts the server. | It reads the config, checks the schema and starts the server. |
| 8 | **Dashes everywhere** | The migration — which took six weeks — is done. | The migration took six weeks and is done. |
| 9 | **Stacked qualifiers** (*weak alone*) | could potentially possibly cause failures | could cause failures |
| 10 | **Hyphenated pairs** (*weak alone*) | The API is well-documented. | The API is well documented. |
| 11 | **Passive, missing subjects** (*weak alone*) | No account needed. | You do not need an account. |
| **C. Inflation and borrowed authority** ||||
| 12 | **Overused AI words** | leverages a caching layer for API responses | caches API responses |
| 13 | **Inflated significance** | A pivotal moment: version 2.0 adds a CLI and drops Node 16. | Version 2.0 adds a CLI and drops Node 16. |
| 14 | **Vague association** | The outage was linked to the DNS change. | Keep this wording unless the source establishes the cause. |
| 15 | **Shallow -ing riders** | ..., highlighting its commitment to accessibility | (cut) |
| 16 | **Sales language** | Our groundbreaking editor runs inside VS Code. | The editor runs inside VS Code. |
| 17 | **Borrowed authority & source filler** | Experts agree it's the future. Filings identify it as a CLI tool. It was on the Hacker News front page in May. | It is a CLI tool. It was on the Hacker News front page in May. |
| 18 | **Avoiding is / has** | The folder serves as the settings hub and boasts 40 options. | The folder holds the settings. It has 40 options. |
| **D. Formatting by rule** ||||
| 19 | **Bold as decoration** | **Performance:** Performance improved with faster page loads. | Pages load faster. |
| 20 | **Decorative headings** | ## 🚀 Getting Started With The CLI → | ## Getting started with the CLI |
| 21 | **Curly quotes** (*weak alone*) | “true” | "true" |
| **E. Leftovers from the chat and the draft** ||||
| 22 | **Chatbot residue** | Great question! ... I hope this helps! | (cut the wrapper) |
| 23 | **Knowledge-limit & source hedges** | While details are limited and the sources omit a creation date, it was likely created around 2015. In the provided sources, it should be treated as illustrative rather than definitive. | The sources do not say when it was created. It is illustrative, not definitive. |
| 24 | **Heading repeated** | ## Security / Security is important. | (cut the line) |
| 25 | **Writing about the document** | This function was added to look up users in a hash map. | This function looks up users in a hash map. |
| **F. Writing for the wrong reader** ||||
| 26 | **Re-explaining what the reader knows** | As you said, the job uses local time. I recommend UTC. | I recommend UTC. |
| **G. Showmanship and false depth** ||||
| 27 | **Forced metaphors** | The codebase is a garden. Tend it by deleting unused code. | Delete unused code. |
| 28 | **Dramatic fragmentation** | The catalog. Priced by usage. Per call. | The catalog is priced by usage, per call. |
| 29 | **Rhetorical question, then answer** | What makes an API good? It comes down to predictability. | A good API is predictable. |
| 30 | **Sentence-opener tics** | So, the results were mixed. Interestingly, adoption went up. | The results were mixed. Adoption went up. |
| 31 | **Reassurance kickers** | You might not have tests yet. And that's okay. | You might not have tests yet. |
| **H. Edit summaries, comments, and leaked artifacts** ||||
| 32 | **Canned edit assurances** | Refined auth docs for clarity, flow, and compliance: renamed `parse_hdr` to `parse_header`. | Renamed `parse_hdr` to `parse_header` in the auth docs. |
| 33 | **Stating what was not changed** | Fixed CSV quoting while preserving existing flags and schema. | Fixed CSV quoting. |
| 34 | **Clerk / support comment tone** | I carefully reviewed your comment. Please point out specific issues. Updated line 42. | Updated line 42. |
| 35 | **Section wrap-up openers** | Overall, pooling cut p99 latency from 420 ms to 95 ms. | Pooling cut p99 latency from 420 ms to 95 ms. |
| 36 | **Leaked templates & tracking URLs** | Shipped 2026-XX-XX. See `https://example.com/?utm_source=chatgpt.com`. | See `https://example.com/`. (Add the real date if known.) |
| **I. Structural evasion and false balance** ||||
| 37 | **Both-sides non-conclusions** | On the one hand SQL is strict, on the other hand NoSQL is flexible. Ultimately, it depends on your needs. | Use SQLite for single-node local state. Use PostgreSQL for concurrent multi-worker writes. |
| 38 | **Sycophantic validation** | You're spot on! Sharp observation! Changed the cap to 15 seconds. | Changed the retry backoff cap to 15 seconds. |
| 39 | **Ungrounded quantification** | The new index dramatically reduces lookup time. | The new index reduces lookup time. (Add the measured delta if known.) |
| 40 | **Table-as-prose filler** | 4-column High/Medium/Low matrix for two facts | Cache v1 misses bulk invalidation. Cache v2 adds it and is production ready. |

## Pass 2: the 15 STE80 rules

| # | Rule | 80% vs Strict |
|---|---|---|
| S1 | One idea per sentence | 80% allows two linked facts with "and" or "because" |
| S2 | Short sentences: 20 words (instructions), 25 (descriptions) | 80% allows a small overrun |
| S3 | Condition first: "If X, do Y." | Same |
| S4 | Do not drop words ("the", "a", "that") | 80% allows fragments in tables, headings, labels, and Terse bullets |
| S5 | Lists for steps and complex content | Same |
| S6 | Active voice | Same |
| S7 | Simple tenses only | Same |
| S8 | Verbs, not nouns, no "-ing" chains | Strict: "check" and "test" are nouns |
| S9 | Honest modals: can, must, will | 80% keeps "may" and "should" for real doubt |
| S10 | Plain words, one meaning each, no phrasal verbs | 80% keeps natural words (including technical `verify`) |
| S11 | One term per thing | Same |
| S12 | No noun stacks over three words | Same |
| S13 | One topic per paragraph, six sentences at most | Same |
| S14 | Procedure apart from description, warnings first | Same |
| S15 | Simple punctuation, no semicolons | Strict: also no contractions |

More examples live in [references/ste80-rules.md](references/ste80-rules.md), strict rules in [references/strict-mode.md](references/strict-mode.md), and plain-word swaps in [references/word-swaps.md](references/word-swaps.md).

## Extensions

- Part 2 ([references/text-at-scale.md](references/text-at-scale.md)): five Full Stack Data Lab principles for repeated lists, tables, and feeds. Use NVN order and put discriminating words first. Keep one vocabulary, parallel structure, real work states, meaningful variation, and matching verb valence.
- Part 3 ([references/pr-and-reviews.md](references/pr-and-reviews.md)): PR bodies (repository template first, or `Summary`, `Evidence`, and `Merge Danger`), PR reviews, inline comments, short async messages, tl;drs, and commits. Reviews put verdict and `Blocking` before `Nits` and `Questions`, never restating the diff. Async updates use BLUF with ask, owner, and deadline. Commits list observed `Tested:` / `Not-tested:` lines where repo hooks permit.
- Part 4 ([references/user-facing-docs.md](references/user-facing-docs.md)): README and user-guide rules adapted from [landaire/config](https://github.com/landaire/config). Open with a short tl;dr, put usage before contributor sections, and show one common-case example. Move internals to a developer doc, write one line per paragraph, and use American English.
- Part 5 ([references/actionable-output.md](references/actionable-output.md)): ten rules for instructions, fixes, and plans for ADHD readers, adapted from [i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT). Lead with the next action, number bounded steps, and end with one concrete step under two minutes. Suppress tangents, restate state each turn, give specific time estimates in new text, show wins, state errors plainly, and cap lists to groups of five.

## Checker

`scripts/ste_check.py` is a dependency-free Python linter for Pass 1 tells, Pass 2 and Terse rules, and rewrite fidelity (`--compare`, ported from [Dodaios/ste80-humanizer](https://github.com/Dodaios/ste80-humanizer) v4.1.0 and v4.2.0). Every finding includes its `§` or `S` rule ID. Straight double quotes stay protected by default (`--check-quotes` opts in). Suppress rules inline with `<!-- ste-check-disable [rules] -->`, `<!-- ste-check-enable [rules] -->`, or `<!-- ste-check-disable-next-line [rules] -->`, and filter CLI output with `--select`, `--ignore`, `--list-rules`, and `--max-findings N`.

```bash
python scripts/ste_check.py README.md
python scripts/ste_check.py --terse comment.md
python scripts/ste_check.py --strict docs/runbook.md
python scripts/ste_check.py --compare draft.md rewrite.md --check-additions
python scripts/ste_check.py --ignore ing-form feed.md
cat draft.txt | python scripts/ste_check.py -
```

It is a heuristic, not an AI detector and not a compliance checker.

## The method: why two passes and STE80

Pass 1 strips chatbot phrases, but long sentences still hide actors and stack hedges. The [worked example](references/worked-example.md) shows both passes on one paragraph: Pass 1 removes the tells, and Pass 2 splits clauses and names the actor.

On 2 October 2026, [Andrej Karpathy posted](https://x.com/karpathy/status/2105819303471976479) a tip for reading LLM output faster: ask the model to write "80% of the way to ASD-STE100". **ASD-STE100** (Simplified Technical English) comes from 1980s aerospace manuals written for mechanics whose first language is not English. At 100%, strict vocabulary rules make normal prose stiff. At 80%, you keep the sentence structure while using plain common words.

[![Simplified Technical English overview showing sentence structure, verb forms, dictionary entries and writing limits.](assets/ste100-overview.png)](assets/ste100-overview.png)

*From [Karpathy's post](https://x.com/karpathy/status/2105819303471976479). Click the graphic to enlarge it.*

Panel D contains dictionary errors. In ASD-STE100 Issue 9, the dictionary approves "approximately", approves "TEST" only as a noun, and has no entry for "in order to".

## Limits

- STE fits clear explanatory text. For fiction, speeches, and brand copy, apply Pass 1 only.
- STE is an English standard. For other languages, apply the tells and structure rules with that language's plain words.
- "STE style" is not "STE compliant". Compliance requires the official dictionary, trained writers, and review.

## Tests and safety (contributors)

`evals/` holds 12 behavioral agent evaluation cases. They cover rewrites, explanations, strict procedures, mixed-state bulk items, PR templates, Terse updates, PR reviews, ADHD fixes, unsupported-claim refusal, and user-facing READMEs. An evaluation harness runs these definitions in an isolated workspace.

Run the local regression suite, secret scan, and style checks with:

```bash
python -m unittest discover -s tests -v
python scripts/check_prose.py
python scripts/ste_check.py SKILL.md README.md AGENTS.md PROVENANCE.md
```

`python scripts/check_prose.py` scans text files for supported secret patterns without printing matched values. Optional private-content substrings live in the ignored `scripts/private-blocklist.local`. Run `python scripts/check_prose.py --sync` to diff tracked files against an installed Hermes copy, or `--sync --apply` to copy `SYNC_PAIRS` after a clean scan. Set `HERMES_SKILLS_DIR` when needed. See [AGENTS.md](AGENTS.md).

## Sources and credits

- Andrej Karpathy on X, 2 October 2026: https://x.com/karpathy/status/2105819303471976479
- ASD-STE100 Issue 9 (2025): https://www.asd-ste100.org
- Wikipedia, [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup, paraphrased method reference, not copied text)
- [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen (MIT). Pass 1 follows its catalog (§1 to §31) with new examples. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Hacker News discussion of STE skills (July 2026): https://news.ycombinator.com/item?id=49114639
- Shreya Shankar, "Five Principles for Generating Readable AI Text in Bulk", Full Stack Data Lab, 29 October 2026: https://fsdatalab.github.io/blog/agent-text-at-scale/
- [humanlayer/skills](https://github.com/humanlayer/skills) show-me skill by Dex Horthy (MIT). Part 3 adapts its PR-body template. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- [landaire/config](https://github.com/landaire/config) CLAUDE.md. Part 4 adapts its user-facing docs rules.
- [i-have-adhd](https://github.com/ayghri/i-have-adhd) by Ayoub Ghriss (MIT). Part 5 adapts its actionable-output rules. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Prose is a standalone skill built on [Dodaios/ste80-humanizer](https://github.com/Dodaios/ste80-humanizer) (MIT, v4.0.0 base plus v4.1.0 and v4.2.0 checker upgrades including `--compare`, `--check-additions`, rule-scoped directives, and parsing fixes by @mvanhorn, @Rinn, and @rubenluetke). It adds Terse mode, bulk text, PR and review workflows, user-facing docs, and actionable output. The upstream repository remains the home of the STE-only variant.

## Disclaimer

This skill does not contain the ASD-STE100 specification or its dictionary. The rules here paraphrase and simplify the standard. ASD-STE100 and Simplified Technical English are trademarks of ASD (AeroSpace, Security and Defence Industries Association of Europe). This project has no affiliation with or endorsement from ASD.

## License

[MIT](LICENSE)
