---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Be terse. Rewrite this Slack status update and save it to reply.md. Keep every concrete fact, owner, deadline, and unverified gap. Do not invent dates or test results.

Draft:

Hi team, hope everyone is having a great week! Just wanted to circle back in terms of the staging deploy. Overall, we have been carefully testing the migration scripts and everything is able to run very cleanly right now. The fact that we still need @sec-oncall to approve PR #412 for the IAM policy change by Wednesday 5 PM PT is really the main thing blocking Thursday's cutover. Also, we have not yet tested rollback under load. Let me know if you have any questions!
