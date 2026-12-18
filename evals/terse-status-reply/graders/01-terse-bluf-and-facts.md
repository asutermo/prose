---
type: llm
focus: trace
weight: 1
---

reply.md is a terse Slack status update.

All checks must pass:
- Leads with the blocker or ask in the first sentence: @sec-oncall approval on PR #412 (IAM policy change) by Wednesday 5 PM PT for Thursday's staging cutover.
- Preserves that migration scripts ran in staging and that rollback under load is not yet tested.
- Removes chatbot greeting/closer ("Hi team...", "Let me know..."), clichés ("circle back"), empty wrappers ("in terms of", "is able to", "the fact that"), section wrap-up ("Overall,"), and weak intensifiers ("very", "really").
- Uses no Markdown heading walls (`##` / `###`) and keeps every sentence at or under 18 words (crisp bullet fragments are allowed).
- Does not invent owners, test counts, or approval states.
