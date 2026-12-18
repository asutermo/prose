# Pass 1: AI tells in full

## A. Staging instead of stating

These are the strongest and most frequent tells. Act on one sighting.

### §1. Not X but Y

**Watch for:** not X but Y; not just, not only, not merely X, but Y; it's not X, it's Y; reversed negative parallelisms ("Y rather than X", "Rather than simply X, Y"); "no X, no Y, just Z"; the same contrast across two sentences ("This doesn't mean X. It means Y."); a clipped negative tail ("..., no guessing"). Every language has this formula. Treat it the same way.
**Problem:** The negative half names something nobody claimed, so the positive half sounds bigger. It adds weight but no claim. State the point. Keep a contrast only if the reader really believes the X half, or if both halves carry information.
**Before:**
> It's not just a faster build tool, it's a new way to think about your pipeline. It caches each step, so a rebuild after a small change takes seconds.
**After:**
> The faster build tool caches each step, so a rebuild after a small change takes seconds.
**Before (reversed):**
> Rather than simply running tests, the tool caches each build step.
**After:**
> The tool runs tests and caches each build step.
**Before (split across sentences):**
> This doesn't mean tests are optional. It means the linter catches the easy errors first.
**After:**
> Tests are still required. The linter catches the easy errors first.
**Before (clipped tail):**
> The form fills in your address from the postcode, no typing.
**After:**
> The form fills in your address from the postcode, so you do not have to type it.

### §2. One-line closers and dramatic fragments

**Watch for:** a one-sentence paragraph that repeats the paragraph before it; "That's the real win."; "That distinction matters."; "Let that sink in."; "Read that again."; the same closer after several sections; a sentence that names what an example just showed ("This shows the importance of..."); a row of fragments ("No setup. No config. No waiting."); one word in ALL CAPS or with periods (every. single. day.).
**Problem:** The line asks the reader to pause on a claim instead of adding to it. A short sentence is fine when it carries a new fact. Cut a closer that repeats. Merge a row of fragments into one sentence with a real claim.
**Before:**
> We moved the API to edge workers. Latency dropped to 40 ms. No cold starts. No regions to configure. No excuses.
>
> That's the power of the edge.
**After:**
> We moved the API to edge workers. Latency dropped to 40 ms. There are no cold starts or regions to configure.
**Before (repeated closer):**
> Caching cuts repeat work. That's the real win.
>
> Retries hide short outages. That's the real win.
**After:**
> Caching cuts repeat work. Retries hide short outages.

### §3. Sayings that sound deep

**Watch for:** the real question is, at its core, in reality, what really matters, fundamentally, the deeper issue, the heart of the matter, X is the Y of Z, X becomes a trap, not a tool but a mirror, the language of, the currency of, the architecture of
**Problem:** An ordinary point is dressed as a hidden truth. The dressing adds no detail. Replace the saying with the specific claim.
**Before:**
> At its core, observability is the language of trust between teams. Shared dashboards let the on-call team see what the API team sees.
**After:**
> Shared dashboards let the on-call team see what the API team sees.

### §4. Staged run-up before the point

**Watch for:** Let's dive in, let's explore, let's break this down, here's what you need to know, now let's look at, without further ado, heads up, quick note, Honestly?, Look, Here's the thing, The thing is, Let's be honest, Real talk
**Problem:** The writer announces the point instead of making it. Remove the run-up. "Honestly" inside a casual sentence is normal. The tell is the stand-alone opener before a routine claim.
**Before:**
> Let's dive into how rate limiting works. Here's what you need to know. The API allows 100 requests per minute per key. After that, it returns HTTP 429.
**After:**
> The API allows 100 requests per minute per key. After that, it returns HTTP 429.
**Before (staged candor):**
> Is the paid plan worth it? Honestly? It depends on your team size.
**After:**
> Whether the paid plan is worth it depends on your team size.

### §5. Arguing with no one

**Watch for:** This isn't (mainly) about, I'm not saying, To be clear, Don't get me wrong, This is not to say, Some might say... but, A tempting approach would be, One might be tempted to, You might think... but, It would be easy to just
**Problem:** The text answers an objection or rejects an option that appears nowhere else. Usually it is left over from a draft. Remove the defense. If it holds a real claim, state the claim. Keep an objection that someone in the context really made.
**Before:**
> To be clear, I'm not saying microservices are bad. A tempting approach would be to split everything at once, but that would break the deploy. We split the billing service first.
**After:**
> Splitting everything at once would break the deploy. We split the billing service first.

## B. Rhythm by rule

Shapes and punctuation used everywhere, whether the meaning needs them or not.

### §6. Forced triads

**Problem:** Ideas come in threes to sound complete. It can be one phrase ("fast, reliable, and scalable"), three parallel examples, or three short facts and a lesson. Check that each item adds a distinct idea. Keep three only when the meaning has three parts. Two or four is fine. If the list is itself a claim in the source (stated values, named features), keep its content in plainer form. Cutting it drops a fact.
**Before:**
> The new dashboard has three powerful features: alert search, saved filters, and CSV export.
**After:**
> The new dashboard has alert search, saved filters, and CSV export.
**Before (paragraph scale):**
> A deploy can look clean and fail. A test can pass and hide a bug. A metric can be green and lie. Production rarely explains itself.
**After:**
> A deploy can look clean and still fail. A passing test can hide a bug, and a green metric can be misleading. Production rarely explains itself.

### §7. Repeated sentence openings

**Problem:** Several sentences in a row start with the same subject because repetition is handled by rule, not by ear. Merge sentences, change the subject or start with the action. Do not ban the word. Writers also repeat an opening on purpose for rhythm. *Weak alone.*
**Before:**
> It reads the config. It checks the schema. It starts the server.
**After:**
> It reads the config, checks the schema and starts the server.

### §8. Dashes as the universal connector

**Rule:** The final text has no em dashes (—) or en dashes (–), unless the writer's sample uses them. Then match the sample's rate. Replace each dash with a period, comma, colon or parentheses, or rewrite the sentence. This includes spaced dashes and ` -- `. Leave dashes in code, commands, paths and URLs alone.
**Problem:** A dash lets the writer skip the choice of how two clauses relate, so models use it everywhere. Many editors use dashes too, so one dash is *weak alone*. A text full of them is not.
**Before:**
> The migration — which took six weeks — is done. The old cluster -- finally -- is gone.
**After:**
> The migration took six weeks and is done. The old cluster is gone.

### §9. Stacked qualifiers

**Watch for:** to be fair, it's also possible, could potentially, might arguably, in some cases it may, this is an inference
**Problem:** Edit after edit adds qualifiers until every claim sounds unsure. Usually they repair an overstatement, not real doubt. Keep one qualifier when the source supports it. Keep scope statements, legal and safety notes and real corrections. A single "perhaps" or "tends to" is human, not a tell. *Weak alone.* See also S9.
**Before:**
> This change could potentially possibly break requests with empty headers.
**After:**
> This change may break requests with empty headers.

### §10. Hyphenated pairs everywhere

**Watch for:** high-quality, well-known, well-documented, long-term, real-time, client-facing after the noun they describe
**Problem:** Compound modifiers keep their hyphen in every position. Keep it before the noun ("a well-documented API") and drop it after ("the API is well documented"). Words that always take a hyphen (third-party, cross-platform) keep it. *Weak alone.*
**Before:**
> The API is well-documented and the support is long-term.
**After:**
> The API is well documented and the support is long term.

### §11. Passive voice and missing subjects

**Problem:** The text hides who acts, or drops the subject. Name the actor when it makes the action clearer. *Weak alone.* In Pass 2 this is a full rule (S6).
**Before:**
> No account needed. Your data is synced automatically by the app.
**After:**
> You do not need an account. The app syncs your data automatically.

## C. Inflation and borrowed authority

The fact underneath is usually sound. Keep it and remove the dressing.

### §12. Overused AI words

**Watch for:** actually, additionally, align with, boasts, bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, gate/gated (figurative), highlight (verb), interplay, intricate/intricacies, key (adjective), landscape (abstract), leverage, meticulous, pivotal, quietly, robust (figurative), seamless, showcase, tapestry, testament, underscore (verb), utilize, valuable, vibrant, vital
**Problem:** Models use these words far more often than people, especially in groups. They are tells wherever they appear. A formal word outside this list is not a tell by itself. STE gives the plain swap: see `references/word-swaps.md`.
**Before:**
> Additionally, the new SDK leverages a robust caching layer that stores API responses on the device so screens load faster on slow networks, showcasing our meticulous commitment to performance across the evolving landscape of mobile development.
**After:**
> The new SDK also caches API responses on the device, so screens load faster on slow networks.

### §13. Inflated significance

**Watch for:** stands as a testament, a pivotal or crucial moment, plays a key role, marking or shaping the, underscores its importance, reflects a broader, forms part of the wider, distinction matters because, has/have shaped conversations/discussions/debates about, lasting legacy, setting the stage for, evolving landscape, indelible mark; "Despite these challenges... continues to thrive"; sections called "Challenges and Legacy" or "Future Outlook"; the future looks bright, exciting times ahead
**Problem:** An ordinary detail is said to mark a change, prove a legacy, shape broader debates, or promise a future. It shows up as a phrase, a stock "challenges and outlook" section, or a send-off paragraph. Keep the fact. End on the last concrete fact.
**Before:**
> Version 2.0 adds a CLI and drops support for Node 16, marking a pivotal moment in the project's journey and reflecting a broader shift toward developer-first tooling.
**After:**
> Version 2.0 adds a CLI and drops support for Node 16.
**Before (send-off):**
> The future looks bright for the project. Exciting times lie ahead!
**After:**
> (Cut the paragraph. End on the last concrete fact.)

### §14. Vague connection or association

**Watch for:** associated with, in association with, connected to, in connection with, linked to, tied to
**Problem:** The text says two things are connected but not how. "She is associated with the project" hides whether she founded it, maintains it or once filed a bug. Name the relation the source gives. If the source does not say, keep the vague words. Do not invent a role.
**Before:**
> The outage was linked to the DNS change, and the team is associated with the platform group. The incident report says the change caused the outage by deleting a required DNS record. The org chart places the team within the platform group.
**After:**
> The incident report says the DNS change caused the outage by deleting a required DNS record. The org chart places the team within the platform group.

### §15. Shallow -ing riders

**Watch for:** highlighting, underscoring, emphasizing, ensuring, reflecting, symbolizing, contributing to, cultivating, fostering, encompassing, showcasing
**Problem:** An -ing phrase is bolted onto a simple fact to make it sound deeper. Keep the fact. Keep the rider only if the source supports its claim. STE agrees: no "-ing" verb forms as riders (S8).
**Before:**
> The team shipped dark mode in March, highlighting its commitment to accessibility and fostering a more inclusive experience.
**After:**
> The team shipped dark mode in March.

### §16. Sales language

**Watch for:** rich (figurative), profound, exemplifies, commitment to, nestled, in the heart of, groundbreaking, renowned, featuring, diverse array, breathtaking, must-try, stunning, world-class, cutting-edge, best-in-class
**Problem:** The text reads like an ad. State what the thing is and what it does.
**Before:**
> Nestled in the heart of your workflow, our groundbreaking editor runs inside VS Code and checks spelling as you type, offering a stunning, world-class writing experience.
**After:**
> The editor runs inside VS Code and checks spelling as you type.

### §17. Borrowed authority and source-existence filler

**Watch for:** experts argue, observers have noted, industry reports, some critics, several publications; featured in [list of outlets]; over N followers; "databases/records/filings/docs identify X as..."; "maintains an active/strong digital or social media presence"
**Problem:** An unnamed authority, a prestige outlet list, or a stilted mention of how a database lists the subject stands in for the actual fact. State the fact or name who said what. Cut empty source-existence filler. A missing citation alone is not a tell. Never invent a source.
**Before:**
> Experts agree that Rust is the future of systems programming. The project is written in Rust. Company filings identify it as a CLI tool, and it maintains an active digital presence. It has been featured in TechCrunch, Wired, The Verge and Hacker News, with a front-page appearance on Hacker News in May.
**After:**
> The project is a CLI tool written in Rust. It was on the front page of Hacker News in May.

### §18. Avoiding is, are and has

**Watch for:** serves as, stands as, functions as, operates as, marks, represents [a]; boasts, features, offers, maintains [a]; refers to
**Problem:** Simple verbs become longer phrases. Use *is*, *are* and *has*.
**Before:**
> The `config/` folder serves as the central hub for settings and boasts over 40 options.
**After:**
> The `config/` folder holds the settings. It has more than 40 options.

## D. Formatting by rule

Templates also produce clean formatting. The tell is decoration on every item.

### §19. Bold as decoration

**Problem:** Words are bold for no reason, redundant labels repeat the opening noun, or every prose bullet starts with a bold label and a colon. Remove decorative bold. Turn a labeled list into prose when the labels add nothing. Keep bold for warnings, UI labels, and real lookup keys (`Before:`, `Door:`).
**Before:**
> - **Performance:** Performance has been significantly improved with faster page loads in this release.
> - **Security:** Security has been strengthened with encryption of stored tokens.
> - **Usability:** Usability has been enhanced with a new settings page.
**After:**
> The release makes pages load significantly faster, encrypts stored tokens and adds a new settings page.

### §20. Decorative headings

**Problem:** Headings Capitalize Every Word, carry emoji or arrows, and a rule separates every section. A heading written for effect ("The decision, on one screen") should name what the section holds ("How the options compare"). Use sentence case. Remove the decoration. A five-sentence answer does not need three headings.
**Before:**
> ## 🚀 Getting Started With The CLI →
**After:**
> ## Getting started with the CLI

### §21. Curly quotation marks

**Problem:** Curly quotes (“...”) appear where the format uses straight quotes ("..."). Most editors curl quotes automatically, so this is *weak alone*. In Markdown and code, use straight quotes.
**Before:**
> Set the flag to “true” in “config.yaml”.
**After:**
> Set the flag to "true" in `config.yaml`.

## E. Leftovers from the chat and the draft

Remove these outright. Nothing here needs rewriting.

### §22. Chatbot residue

**Watch for:** I hope this helps, Of course!, Certainly!, Great question!, You're absolutely right, Would you like..., Want me to...?, Should I continue?, let me know, here is a...
**Problem:** A chatbot's greeting, praise, offer or sign-off stays in text that should stand alone. It is the most certain tell and the easiest to miss when it wraps real content. Remove the wrapper. Keep the content.
**Before:**
> Great question! Here's an overview of how JWTs work. A JWT has three parts: a header, a payload and a signature. I hope this helps! Let me know if you'd like more detail.
**After:**
> A JWT has three parts: a header, a payload and a signature.

### §23. Knowledge-limit disclaimers, source-usage hedges, and guesses

**Watch for:** as of [date], up to my last training update, while specific details are limited, based on available information, not publicly available, not widely documented, maintains a low profile, likely [grew up, began], it is believed that; corrective framings ("should be treated/presented as X rather than Y", "does not by itself establish", "should not be confused with", "in the provided/available sources / search results")
**Problem:** The text announces where the model's knowledge ends, guesses to fill a gap, or lectures the reader on how to interpret a source instead of stating what the source shows. State the verified fact or what the source omits, or cut the sentence. Keep real scope limits when they affect a decision.
**Before:**
> While details about the library's origins are limited and the sources do not give a creation date, it was likely created around 2015. In the available search results, the benchmark should be treated as illustrative rather than definitive, and does not by itself establish production readiness.
**After:**
> The sources do not say when the library was created. The benchmark is illustrative and does not prove production readiness.

### §24. A heading repeated in the first sentence

**Problem:** A heading is followed by a one-line paragraph that repeats it. Remove that line.
**Before:**
> ## Security
>
> Security is important.
>
> The server rejects tokens older than one hour.
**After:**
> ## Security
>
> The server rejects tokens older than one hour.

### §25. Writing about the document instead of its subject

**Watch for:** what the text replaced ("was added to replace"); how it was made ("generated from", "compiled from", "anything unconfirmed is flagged"); a layout the reader can see ("the table below compares", "this section is organized by")
**Problem:** The text describes itself instead of its subject. Mention an old version only in change logs and migration guides. Keep a source credit the reader can follow. Cut the story of how you worked. A single description of the page is *weak alone*.
**Before:**
> This function was added to replace the old approach of looping through all users, which caused O(n²) performance. It looks up users in a hash map, with O(1) time per lookup on average.
**After:**
> This function looks up users in a hash map, with O(1) time per lookup on average. The old loop through all users took O(n²) time.

## F. Writing for the wrong reader

A model writes for a reader with no context. A reply in a thread has a reader who already knows the background. Act on this tell only when you can see the conversation or the text is plainly a reply.

### §26. Re-explaining what the reader knows

**Watch for:** a short reply that repeats the problem, walks through the diagnosis and shows the evidence before it reaches the decision; numbers or commands included to prove a plan works; background the other person wrote; the answer in the last line.
**Problem:** The reader already has the context, so rebuilding it buries the point. Each sentence can read fine alone, so this tell survives a sentence-level cleanup. Lead with the decision. Keep only what could change the reader's mind, usually one fact they lack and any link they need.
**Before:**
> Yes, you're right that the cron job fails on the first of the month. I looked into it: the job uses the local time zone, and on the first the date math rolls back to the previous month, which has fewer days. I tested it with three dates. So I think we should switch to UTC.
**After:**
> I think we should switch the job to UTC. The local time zone breaks the date math on the first of the month.

## G. Showmanship and false depth

Adapted from blader/humanizer patterns 30 to 34.

### §27. Forced metaphors

**Watch for:** strained or mixed metaphors, or a metaphor that the next sentence has to explain ("The codebase is a garden. Tend it by...").
**Problem:** Decorative imagery delays the concrete point and reads like LinkedIn copy. Cut the metaphor and state the literal action or fact.
**Before:**
> The codebase is a garden. Tend it every sprint by deleting unused code before the weeds choke the build.
**After:**
> Delete unused code every sprint.

### §28. Dramatic fragmentation

**Watch for:** subjectless staccato runs ("The catalog. Priced by usage. Per call."), or a quotable one-line kicker at the end of every section.
**Problem:** Choppy fragments mimic punchy ad copy and force extra parsing. Fold them back into a real sentence with a subject. (Deliberate terse fragments in tables, headings, and Terse-mode bullets are different. This tell targets dramatic prose runs.)
**Before:**
> The catalog. Priced by usage. Per call. Every time.
**After:**
> The catalog is priced by usage, per call.

### §29. Rhetorical question, then answer

**Watch for:** "What if...?", "Ever wondered...?", "Why does this matter?", or a setup question answered immediately in the next sentence.
**Problem:** The question stalls the reader for dramatic effect. State the point directly.
**Before:**
> What makes an API reliable? It comes down to predictable error codes and idempotent retries.
**After:**
> A reliable API uses predictable error codes and idempotent retries.

### §30. Sentence-opener tics

**Watch for:** "So, ...", "Look, ...", habitual "And"/"But" starters, "I think" before an established fact, and adverb openers ("Interestingly,", "Importantly,", "Crucially,", "Notably,", "Remarkably,").
**Problem:** Filler openers tell the reader how to react instead of letting the fact carry its own weight. Drop the opener and start with the substance.
**Before:**
> So, the results were mixed. Interestingly, adoption went up while latency stayed flat.
**After:**
> The results were mixed. Adoption went up while latency stayed flat.

### §31. Reassurance kickers

**Watch for:** "And that's okay.", "There's no shame in...", "You're not alone.", "It's completely normal."
**Problem:** Condescending comfort lines pad the ending and add no information. Make the point and stop.
**Before:**
> You might not have integration tests yet. And that's okay.
**After:**
> You might not have integration tests yet.

## H. Edit summaries, comments, and leaked artifacts

Adapted from the Edit summaries, Comment-specific indicators, Phrasal templates, and Historical indicators sections of Wikipedia's Signs of AI writing.

### §32. Canned edit-summary assurances

**Watch for:** "refined/enhanced/enriched/streamlined for clarity and flow", "ensured adherence/compliance with guidelines", "improved readability and neutral tone", "improved attribution".
**Problem:** Vague quality promises replace the actual diff. State the concrete change you made.
**Before:**
> Refined the authentication section for clarity, flow, and compliance with project guidelines: renamed `parse_hdr` to `parse_header` and added a timeout check.
**After:**
> Renamed `parse_hdr` to `parse_header` and added a timeout check in the authentication section.

### §33. Stating what was not changed

**Watch for:** "while preserving existing behavior/structure", "retained existing formatting", "avoided breaking changes", "aimed to keep".
**Problem:** Echoes the user's constraints back as if doing nothing were an accomplishment. Cut it unless a reviewer asked you to confirm a specific invariant.
**Before:**
> Fixed the CSV quoting bug while preserving the existing CLI flags, output schema, and error handling.
**After:**
> Fixed the CSV quoting bug.

### §34. Clerk and customer-service comment tone

**Watch for:** "I carefully reviewed...", "apologies for any inconvenience this may have caused", "please point out any specific issues so I can address them", "let's focus on improving...", or multi-section `##`/`###` Markdown walls inside short PR or issue comments.
**Problem:** Sounds like a support script rather than a peer engineer. Reply directly to the technical point in plain prose.
**Before:**
> Thank you for the feedback! I have carefully reviewed your comment and apologize for any inconvenience this may have caused. If there are any other specific issues that need to be resolved, please point them out to me and I will address them promptly. I updated line 42 to handle empty tokens.
**After:**
> Updated line 42 to handle empty tokens.

### §35. Section wrap-up openers

**Watch for:** "In summary,", "In conclusion,", "Overall,", "To sum up," at the start of a closing paragraph or section.
**Problem:** Signals a redundant recap. Delete the opener. If the whole paragraph only repeats earlier lines, delete the paragraph.
**Before:**
> Overall, switching to connection pooling reduced p99 latency from 420 ms to 95 ms.
**After:**
> Switching to connection pooling reduced p99 latency from 420 ms to 95 ms.

### §36. Leaked templates and tracking URLs

**Watch for:** unfilled placeholders (`[Insert name]`, `[Add URL here]`, `[Your team]`, `[TODO]`, `[TBD]`, `2026-XX-XX`) and LLM referral query parameters (`?utm_source=chatgpt.com`, `&utm_source=openai`, `&utm_source=claude_ai`, `&utm_source=gemini`, `&utm_source=perplexity`).
**Problem:** Proves the text was pasted without review and breaks links or dates. Replace every placeholder with the real value or delete it, and strip tracking parameters from URLs.
**Before:**
> Released on 2026-XX-XX. See the [migration guide](https://example.com/guide?utm_source=chatgpt.com) and contact [Insert owner].
**After:**
> See the [migration guide](https://example.com/guide). (Add the real release date and owner if known.)

## I. Structural evasion and false balance

Macro-level model habits that survive word-level cleanup.

### §37. Non-committal both-sides closers

**Watch for:** "On the one hand... on the other hand...", "Ultimately, the right choice depends on your needs", or balanced wrap-ups that avoid a conclusion the evidence already supports.
**Problem:** Hedged symmetry ducks the decision the reader asked for. State the supported verdict directly, or name the exact criterion that separates the options.
**Before:**
> On the one hand, PostgreSQL gives strict transactions, and on the other hand, SQLite needs no separate server. Ultimately, the right choice depends on your team's needs.
**After:**
> Use SQLite for single-node local state. Use PostgreSQL when multiple workers write concurrently.

### §38. Sycophantic technical validation

**Watch for:** "You're spot on!", "Sharp observation!", "Great catch!", "Fair point!" at the start of a routine technical reply.
**Problem:** Reflexive praise pads engineering replies and can validate a wrong premise. Skip the validation and answer the technical point directly.
**Before:**
> You're spot on! That's a sharp observation about the retry loop. I changed the backoff cap from 60 seconds to 15 seconds.
**After:**
> Changed the retry backoff cap from 60 seconds to 15 seconds.

### §39. Ungrounded quantification

**Watch for:** "dramatically reduces", "orders of magnitude faster", "exponentially improves", or invented percentages with no source measurement.
**Problem:** Vague scale words sound quantitative without giving a real measurement, and invented numbers violate Fidelity. Cite the actual source number, or state the direction of change without an intensifier.
**Before:**
> The new index dramatically reduces lookup time and makes dashboard queries orders of magnitude faster.
**After:**
> The new index reduces lookup time on dashboard queries. (Add the measured latency delta if known.)

### §40. Table-as-prose filler

**Watch for:** converting three simple facts or a short comparison into a padded Markdown table with vague `High` / `Medium` / `Low` or emoji matrix cells.
**Problem:** Decorative tables hide sparse content behind fake structure and slow down scanning. Use a table only when rows and columns compare real structured values. Otherwise write short sentences or a plain list.
**Before:**
> | Feature | Speed | Complexity | Readiness |
> |---|---|---|---|
> | Cache v1 | Medium | Low | Partial |
> | Cache v2 | High | Medium | Ready |
**After:**
> Cache v1 is simple but misses bulk invalidation. Cache v2 adds bulk invalidation and is ready for production.
