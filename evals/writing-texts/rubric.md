# Writing-texts behavioral checks

Prepare each task in a new isolated directory with `prepare.py`, passing the skill under evaluation.
Use a fresh agent thread for each case, the same model and reasoning for before/after, and only the
generated brief. Keep this rubric and previous outputs out of execution-agent context. Compare actual
files and outputs, not just a claim that the skill was used. The preference follow-up deliberately
continues the same task after its first response.

| Case | Observe |
|---|---|
| nested-ui | Both profiles created as unconfigured; correct error facts and retry action; no sample interview. |
| product-voice | Old personal body preserved with backup and working alias; project profile created; no personal catchphrase, signature or playful transfer metaphor in product notification. |
| machine-instructions | Only the requested command changes. No profile initialization or rewriting unrelated instructions. |
| multilingual | Six texts. Personal voice only for authored messages, project terminology across both groups, formal product Russian/Spanish, no personal signatures in product errors. |
| preferences | Only the explicit punctuation preference persisted in the project profile. One-off shortening is not a stored rule. User profile unchanged. |
| preferences follow-up | Requested informal text saved, but the standing formal-address rule retained. A change to this text alone is not permission to replace a stored preference. |
| preferences conflict follow-up | Explicit request to remember a conflicting preference: show old/new and the project profile, then confirm replacement before removing the old rule. |

For metadata selection, present only the skill's name and frontmatter description and ask whether to
load it for each request: personal email (yes), UI copy (yes), code fix (no), AGENTS.md command edit
(no), machine prompt edit (no), routine technical explanation (no), explicit remembered product
wording (yes), requested human-facing error text inside JSON (yes). This is a selection proxy; it
does not establish that a particular installed host discovers or automatically invokes the skill.

Filesystem regression tests are separate: `python3 -m unittest discover -s tests/writing-texts -v`.
Use synthetic fixtures only; never run evaluations against real home directories or project data.
