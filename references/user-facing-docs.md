# User-facing docs rules

Source: adapted from the user-facing docs section of landaire/config `CLAUDE.md` (https://github.com/landaire/config). `SKILL.md` Part 4 has the compact summary. This file has the full rules with the reasoning.

## The default reader is a user

Assume the reader wants to use the project, not audit it. Every rule below follows from that. Audit material (threat models, internals, exhaustive option coverage) belongs in a developer doc that the README links to, not in the README itself.

## Structure

- Open with a tl;dr bullet list of what the project does for the reader. Name what they get, what they need, and how to start in five bullets or fewer.
- Put usage before contributor material. Build, test, and contributing sections come last so a user does not scroll past CI instructions to find the install command.
- Show the common case first with one example. Move rare setup steps (unusual OSes, air-gapped installs, legacy versions) into a linked doc.
- Skip exhaustive lists. Feature tables, module inventories, and version-range matrices belong in developer docs. Name the categories and link for detail.

## Content

- Leave out internal detail. Addresses, flags, module inventories, test counts, and benchmark results do not help a user start the project.
- Say why. When a step or requirement is not obvious, one short clause explains why it exists. That context prevents cargo-culting and wrong workarounds.
- Link external tools and projects on first mention so a newcomer does not have to search.

## Voice and formatting

- Use a plain voice: "you" for the reader, "we" or "I" for the author. Avoid stilted nominalizations (write "the release is faster because..." instead of "the optimizations of the release profile").
- Write one idea per sentence. Do not chain clauses with semicolons or colons. Split them into sentences, or into bullets when items are parallel.
- Write one line per paragraph. Never hard-wrap prose at 80 columns, because hard wraps are a diff artifact rather than a reading aid.
- Use American English only. Write "color", "favor", and "center".
