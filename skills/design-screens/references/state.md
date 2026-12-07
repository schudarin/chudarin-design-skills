# Project State: `<project>/.design/design.md`

One file per product. It is the only place product-specific style facts live — not a summary of them, the source. Screenshots of approved work live alongside it in `<project>/.design/shots/`. (Legacy projects without `.design/` may still keep `<project>/.claude/design.md` and `<project>/.claude/design-shots/`; read those as a fallback, and create new state under `.design/`.)

Both live in the project's own repository, not in this skill and not in agent memory. The reason is mechanical: a subagent doing design work can read a file in the repository it's already working in, but it cannot see the orchestrator's memory. Style that only exists in memory gets re-described from scratch inside every brief, and re-description drifts.

## Format — six sections, in this order

```markdown
# Design — <product>

## Settings
Design system: yes / no; where it's described
References: existing screens / external
Medium: Figma / HTML prototype / product code
Figma file: key, pages (when the medium is Figma)
Running page: serve command and port, screenshot recipe, the panel's path (when the medium is a prototype or product code)
Models: default from the skill; add a line only if this project needs something else

## Signature traits
What looks like an unfinished detail in this product but is actually the style, and the usage rules the person states while working: which variant goes where (e.g. "secondary buttons only in the footer"). A rule stated during the work goes here in the same turn, not only into a log line: the brief and the Product style check read this section.

## Approved
| Screen | Where (Figma frame, or prototype folder and URL) | Screenshot | Date |

## Rejected — do not suggest again
<what was tried> → "<user's own words>", <date>

## In progress
What's being worked on, what's next.

## Project pitfalls
Anything about this specific project's tools or setup that cost time once.
```

## Filled example — a personal-finance app, invented

```markdown
# Design — Ledger

## Settings
Design system: no
References: existing screens (Accounts, Transactions)
Medium: Figma
Figma file: key <file-key>, pages "Accounts", "Transactions", "Settings"
Models: default from the skill

## Signature traits
Radius 0 on fields and buttons — this is the style, not an unfinished corner.
Secondary actions appear as plain table rows, not outlined buttons — a recognized pattern, not a missing CTA.
Amber is used only on pending transactions, never on buttons.

## Approved
| Screen | Where | Screenshot | Date |
|---|---|---|---|
| Accounts — list | Accounts page, frame "Accounts/List" | design-shots/accounts-list-2026-01-14.png | 2026-01-14 |

## Rejected — do not suggest again
Pill-shaped controls on Accounts → "breaks the sharp visual system of the app", 2026-01-13
Illustrated mascot on empty state → "too playful for a finance app, keep empty states typographic", 2026-01-12

## In progress
Transaction filters sheet — date range done, category picker next.

## Project pitfalls
The Figma bridge hangs after long write sessions — work in small calls, not one long batch.
```

Rejected lines stay in whatever language the user spoke, untranslated — see the quoting rule below.

## Several products in one repository

A repository that serves more than one product — a company workspace, a designer's hub across an agency's
clients, separate platforms with separate design systems — cannot use one file: the Settings and
Signature traits of two products contradict each other, and a reader loading one product's slice gets
the other's by accident.

Switch to the layout below the moment a second product with its own Settings appears, not before. A
repository with one product keeps the single `design.md` and never sees this section.

```
<project>/.design/
  design.md          ← index only, no style facts
  <slug>.md          ← one file per product/task, the six-section format above
  shots/<slug>/      ← that product's screenshots
```

Index format:

```markdown
# Design — index

| Product | File | Figma file key | Task markers |
|---|---|---|---|
| Ledger — consumer app | `ledger.md` | `<file-key>` | ledger.app, LDG-*, "accounts", "transactions" |
| Ledger Admin — back office | `ledger-admin.md` | `<file-key>` | admin.ledger.app, LADM-* |

No row matches → ask which product in one line, create `<slug>.md` in `.design/` in the usual format, add a row.
```

Rules that follow from the layout:

- The first line `# Design — index` is what tells `SKILL.md` to resolve a product before reading style.
  Keep it exactly.
- The **Figma file key** column is the primary match: a link in the request settles it. **Task markers**
  are the fallback — domain, ticket prefix, folder names, product words — for requests without a link.
- The index holds routing only. A style fact written into the index is a second copy that drifts.
- Paths inside a product file are relative to `.design/`, so screenshots are `shots/<slug>/…`. (In legacy `.claude/` layouts, paths are relative to `.claude/`.)
- A new product goes through `references/setup.md` like a first run, then gets its row.

## Rules for keeping the file

- **Append decisions, not actions.** One line per thing that got accepted or rejected. A log of every action taken grows without bound and stops being readable; a log of decisions only grows when something was actually decided.
- **`Rejected` is a verbatim quote from the user, not a paraphrase.** The reason matters more than the fact of rejection: "this is from a different world" tells the next agent *why* the same idea can't be tried again with different wording; a paraphrase like "user didn't like it" throws that away.
- **Screenshots of approved work go in the project's repository (`<project>/.design/shots/`, or `<project>/.claude/design-shots/` on a legacy layout), never in a scratchpad.** A scratchpad lives for one session; the question "did this drift?" gets asked a month later, against a screenshot that has to still exist.
- **Project memory gets one line — a pointer to this file — nothing more.** If the file's content is also copied into memory, the two copies diverge the first time either one is edited alone. Memory exists so that after a context compaction the orchestrator knows where to look, not so the content has a second home.

## Who reads which section

| Reader | Sections used |
|---|---|
| Brief to the design agent (`references/briefs.md`) | Settings, Signature traits, Rejected |
| The Completeness check (`references/checks.md`) | the screen's task list, carried in the brief, not this file |
| The Accuracy check (`references/checks.md`) | Settings — design system, tokens |
| The Product style check (`references/checks.md`) | Signature traits + the screenshots under Approved |
| The orchestrator after a context loss | In progress, Project pitfalls |

This is why the six sections don't collapse into fewer: each reader needs a different slice, and a reader that only needs `Signature traits` shouldn't have to load `In progress` to get it.
