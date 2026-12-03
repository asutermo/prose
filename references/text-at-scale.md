# Text at scale (readable bulk items)

Adapted from "Five Principles for Generating Readable AI Text in Bulk" by Shreya Shankar, Full Stack Data Lab (October 29, 2026): https://fsdatalab.github.io/blog/agent-text-at-scale/.

Use these rules for any set of repeated text items that a person scans. Examples include session titles, table cells, issue summaries, email subjects, changelog entries, dashboard cards, report sections, status feeds, and multi-item tl;drs. One standalone paragraph uses Pass 1 and Pass 2. A repeated list, table, or feed adds these five principles.

## 1. Match how readers parse sentences (NVN)

Readers expect the first noun to be the subject, the next verb to be the action, and the next noun to be the object. Breaking that order forces readers to move their eyes back and re-parse (Frazier and Rayner 1982).

- Start each item with its subject or its verb. If every item shares the same subject, drop it and start with the verb.
- Put the first verb in the tense that matches reader expectation: past for completed work, continuous for active work, future for planned work. Example for an active session: "Measuring vLLM performance", not "vLLM performance".
- Never lead with the object. "Login bug fixed by the agent" forces readers to treat "bug" as the actor first.

## 2. Put the most important words first

Readers scan pages in an F shape (Nielsen 2006) and often read only the first two words of each item (Nielsen 2009).

- Find what separates each item from its neighbors and move those words to the front.
- Example: `Ordered: "Bounty Essentials..."`, not "Your order #1001 has shipped".

## 3. Same structure, same vocabulary

Parallel structure reads faster (Frazier et al. 1984 and Sturt, Keller, and Dubey 2010). Synonym drift makes readers wonder if two words name different things (Nielsen's fourth usability heuristic, and ASD-STE100 "one word, one meaning").

- Use the same opening pattern for comparable items while keeping each item's actual state and tense.
- Use one word per concept across all items. Never write "issue" in one row and "page" in another for the same thing.

## 4. Variation only where it means something

Mackinlay's expressiveness principle (1986) applies to text: if one item differs in length, structure, or wording, readers assume the difference encodes data.

- Use one template for all items. Put variable slots (subject, counts, examples) in the same position across items.
- Use consistent slots for details when available. Keep facts supplied for only one item. Do not invent missing examples or drop real version numbers just to make rows the same.
- Put per-item quantities (counts, review numbers) in a fixed slot or column instead of ad-hoc prose in only some items.

## 5. Align verb connotation with purpose

Verbs should make an artifact's purpose obvious at a glance. Readers skim with low attention and recognize emotional valence faster than neutral framing (Kousta, Vinson, and Vigliocco 2009).

- Complaints dashboard: "Users complain...". Praise dashboard: "Users love...".
- Never label a negative theme with a positive opener. "Chess is a popular new draw" on a card of complaints hides the signal.

## Seven-step procedure

1. Decide the shared subject. Drop it when constant and start items with the verb.
2. Match tense to each item's real work state. Do not turn planned or active work into completed work for symmetry.
3. Write one template with each item's discriminating words first.
4. Enforce one word per concept across all items.
5. Strip item-specific structural variation unless it carries real data.
6. Choose verbs whose connotation matches the artifact's purpose.
7. Read only the column of first two words. If you cannot tell items apart or feel the structure shifting, revise.
