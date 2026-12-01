---
name: writing-texts
description: Use when drafting, rewriting or reviewing human-facing prose in any language, including UI copy, product docs, authored messages and slides, or when saving an explicit writing preference. Exclude routine assistant replies, agent instructions, machine prompts, code and configuration; in mixed files, use only for the requested prose.
---

# Writing texts

Preserve meaning and use the speaker's voice. Clear prose need not be shorter.

## Workflow

1. **Check scope first.** Exit for agent instructions, machine prompts, code, configuration or ordinary assistant replies, even when an external hook loads this skill. A Markdown filename alone is not a trigger. In mixed files, target only the requested human-facing prose.
2. **Set up profiles.** Before the first eligible text or explicit preference request, read [references/voice.md](references/voice.md) and perform its required inspection and safe initialization/migration. Do this inside other skills too. Use `~/.voice/user.md` and `<project>/.voice/project.md`; outside a project use only the user profile. Never invent preferences or bypass an explicit read-only request.
3. **Choose voice and mode** below. Read the applicable references. Current requirements override stored preferences without changing them.
4. **Return the requested result.** Change the target text file only when asked; otherwise reply with the text. Keep internal checks out of the deliverable. Report an unresolved profile conflict or setup failure without claiming success.

## Quick reference

| Text | Voice |
|---|---|
| On the user's behalf | User voice; relevant project names and terms only. |
| Interface or product documentation | Project voice, then general rules; no personal-tone fallback. |
| Specs, tickets and reports for people | Neutral project language unless explicitly authored. |

Follow an explicit `mode:author`, `mode:edit` or `mode:detect`; otherwise infer from the request. Draft from supplied material; edit the latest version within scope; review with exact problems and proposed fixes instead of silently rewriting.

## Core rules

Preserve facts, numbers, names, sources, caveats, causal links, certainty and literal technical values. Do not invent specifics or change code, quotes, frontmatter or link targets without permission. Keep manual edits; never restore rejected wording.

Use plain words, concrete actors and connected sentences. Remove empty formulas, not meaningful explanation. Preserve personal experience and deliberate irony. Avoid invented jokes, emoji and decorative formatting unless requested. Match punctuation and terminology to the actual language; examples are not language restrictions.

## Read as needed

| Material | When |
|---|---|
| [references/migration.md](references/migration.md) | Pending migration, conflict or setup error. |
| [references/authored-text.md](references/authored-text.md) | Writing on the user's behalf. |
| [references/editing.md](references/editing.md) | Drafting paragraphs, rewriting prose or reviewing language. |
| [references/articles.md](references/articles.md) | Articles, guides, titles, summaries or translations. |
| [references/editing-patterns.md](references/editing-patterns.md) | Detailed review of formulaic phrasing. |

## Common mistakes

- Skipping profile setup for a small nested task: setup still applies.
- Treating migration as permission to rewrite preferences: preserve them; resolve conflicts with the user.
- Saving a one-off correction or silence as consent: follow the recording rules in the voice reference.
- Expanding a targeted edit into a rewrite: preserve the agreed scope and meaning.
