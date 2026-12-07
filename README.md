<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img alt="chudarin-design-skills: design skills for AI agents (Figma, prototypes and code)" src="assets/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#claude-code"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude_Code-plugin-D97757"></a>
  <a href="#codex"><img alt="Codex skills" src="https://img.shields.io/badge/Codex-skills-111111"></a>
  <a href="#antigravity-and-other-agents"><img alt="Antigravity skills" src="https://img.shields.io/badge/Antigravity-skills-3B82F6"></a>
  <a href="#figma-setup-optional"><img alt="Figma MCP optional" src="https://img.shields.io/badge/Figma_MCP-optional-F24E1E?logo=figma&logoColor=white"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2EA44F"></a>
</p>

**Design skills for AI agents. Figma, prototypes and code.** Seven skills for screens, user flows,
design systems, presentations and text inside your design system. Works in Claude Code, Codex,
Antigravity and other agents.

Left to themselves, agents build generic screens and break things quietly. In Figma, a
`cornerRadius` binding leaves the key you checked empty, a missing sandbox font fails text writes,
or an instance's `children` hides invisible layers. In HTML prototypes and product code, the builder
glances at its own screenshot and ships missing states, hardcoded values or "cleanups" that erase
your product's signature details. These skills fix those failure modes with a structured workflow, a
separate read-only critic and recorded Plugin API workarounds from real product work.

One-page overview: [skills.chudarin.com](https://skills.chudarin.com) · [Article: Agent, open Figma](https://chudarin.com/posts/figma-agent-skills) · [Русская версия](README.ru.md)

## How it works

You pick the medium and the mode at the start, and the agent saves project rules in
`<project>/.design/design.md` (asking at most two questions on the first run if it finds no existing
design system or screens).

| Medium | How it works |
|---|---|
| **Figma** | Builds from your components and variables via Figma MCP and Plugin API, reads back every binding it writes, and avoids documented silent API failures. |
| **HTML prototypes** | Served pages on `localhost` outside the product (one folder per round, `<name>-v2`, `<name>-v3`) with a shared zero-dependency review panel (`skills/design-screens/assets/panel/` + `serve.py`) for versions, device sizes, themes and playable user scenarios. Once approved, shared changes enter the design system and the screen ports into product code step for step, checked with side-by-side screenshots and computed styles. |
| **Product code** | Builds straight inside your codebase on existing components and tokens, then checks the running page against the DOM, computed styles and screenshots across widths and themes. |

**Draft vs Design mode.** `Draft` skips checks for fast rough takes (marked `draft, not checked`);
picking a draft switches the task to `Design`. In `Design`, an **independent read-only critic** that
did not build the screen runs four checks before you see anything: **Completeness** (brief and
states), **Accuracy** (Figma node properties or live DOM/computed styles, tap targets, bindings),
**Product style** (recorded signature traits, saved approved screenshots, design-system components
and generic AI defaults), and **Composition** (full-scale screenshots for alignment, dead zones and
flow consistency). Approved screens are edited one element at a time without overwriting your hand
edits.

## Skills

```mermaid
flowchart LR
  audit["audit-design-system"] --> build["design-screens<br/>Draft / Design + critic"]
  plan["plan-user-flows"] --> build
  text["writing-texts"] -.-> build
  text -.-> slides["design-slides"]
  build --> figma["Figma<br/>figma-plugin-api-rules<br/>figma-fix-variable-bindings"]
  build --> proto["HTML prototype<br/>review panel → port"]
  build --> code["Product code"]
```

| Skill | Where | What it does |
|---|---|---|
| `plan-user-flows` | Figma, prototype, code | Maps screens, states, entry/exit paths and where they live (Figma pages or prototype panel paths) before building. |
| `audit-design-system` | Figma, code | Inventories components, tokens, patterns and debt. Read-only unless you ask for Figma doc pages or a code review catalogue. |
| `design-screens` | Figma, prototype, code | Runs the screen design workflow: style discovery, briefs, Draft/Design modes, read-only critic and one-element edits. |
| `design-slides` | Figma, pptx, HTML | Story and slide plan first, style from your template, numbers verified against sources, final export checked. |
| `figma-plugin-api-rules` | Figma | Field-tested Plugin API pitfalls and workarounds; loads automatically before Figma writes. |
| `figma-fix-variable-bindings` | Figma | Scans typography, spacing, corner radii and solid fills/strokes for detached or hardcoded values; rebinds only after approval. |
| `writing-texts` | Any text | Clear UI copy, docs, articles and slides in any language, with separate user and project voices. |

Mostly plain Markdown (`SKILL.md` + topic references), plus small local helpers (prototype review
panel and `serve.py`, Claude Code session digest, Python voice-profile helper). No build step,
nothing phones home.

## Install

Pick your agent, install once, and restart it so the skills load.

### Claude Code

Install the plugin (requires [Claude Code](https://docs.claude.com/en/docs/claude-code/setup)):

```bash
claude plugin marketplace add schudarin/chudarin-design-skills
claude plugin install chudarin@chudarin
claude plugin install superpowers@claude-plugins-official   # recommended: clarifies scope before building
```

Both `marketplace add` and `install` also work inside chat as `/plugin …`. Restart Claude Code and
check with `claude plugin details chudarin@chudarin` (in chat they appear as
`chudarin:design-screens`, etc.). Update or remove later with `claude plugin update chudarin@chudarin`,
`claude plugin uninstall chudarin@chudarin`, and `claude plugin list`.

Without the plugin system, use `npx skills add schudarin/chudarin-design-skills -a claude-code -g -y`
or symlink `skills/*` into `~/.claude/skills/`.

### Codex

Every skill includes `agents/openai.yaml` (`$skill-name` explicit invocation; implicit invocation
enabled on all seven). Install via [skills.sh](https://skills.sh) (requires Node.js):

```bash
npx skills add schudarin/chudarin-design-skills -a codex -g -y
```

Drop `-g` to install into one project only. Update later with `npx skills check` and
`npx skills update`. Without Node.js, use the symlink commands below.

### Antigravity and other agents

```bash
git clone https://github.com/schudarin/chudarin-design-skills ~/chudarin-design-skills
mkdir -p ~/.agents/skills
for s in ~/chudarin-design-skills/skills/*; do ln -sfn "$s" ~/.agents/skills/; done
```

Restart your agent. Update later with `cd ~/chudarin-design-skills && git pull` and re-run the loop.
If your agent uses another skills folder, link there; without a skills loader, pass the relevant
`SKILL.md` as context.

## Figma setup (optional)

**Skip this section if you don't work in Figma.** HTML prototypes, product code, pptx/HTML slides
and `writing-texts` need no Figma connection or seat.

- **Claude Code:** install Figma's plugin (`claude plugin install figma@claude-plugins-official`),
  restart, run `/mcp`, pick `figma` and sign in.
- **Codex, Antigravity and other agents:** connect the official
  [Figma MCP server](https://developers.figma.com/docs/figma-mcp-server/) and ensure Figma's
  `figma-use` instructions load before the first `use_figma` call (from the Figma plugin or MCP
  resource `skill://figma/figma-use/SKILL.md`).

Figma limits agent reads by seat (writes are exempt while beta lasts; source:
[Figma MCP rate limits](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/),
September 2026):

| Seat | Starter | Professional | Organization | Enterprise |
|---|---|---|---|---|
| View, Collab | 20 reads/month | 6 reads/month | 6 reads/month | 6 reads/month |
| Dev, Full | 20 reads/month | 200/day, 10/min | 200/day, 15/min | 600/day, 20/min |

View and Collab are only enough for a quick look; real Figma work needs Dev or Full on a paid plan.

## Project folder and first tasks

Always start your agent from your product folder (your repo, or e.g. `~/Design/my-product`).
`design-screens` saves project rules into `<project>/.design/design.md` (with approved screenshots
in `.design/shots/` and multi-product index support), and `design-slides` stores presentation state
in `<project>/.design/slides/<deck>.md`. Legacy `<project>/.claude/design.md` (and
`.claude/design-shots/` or `.claude/slides/`) still works as a fallback.

Example first prompts:

- **HTML prototype:** "Build an interactive HTML prototype of notification settings with the review panel and scenario steps. Run the critic checks before showing me."
- **Product code:** "Design a profile settings screen in product code using our existing components and tokens. Ask first if any state or component is missing."
- **User flows:** "Plan a password reset flow starting from login. Map every screen, error and loading state as prototype panel paths before building."
- **Audit / bindings:** "Audit the design system in this component folder (or at `https://figma.com/design/…`). List tokens, components and debt. Keep it read-only." / "`https://figma.com/design/…` Scan typography, spacing, corner radii and colours; report detached values before rebinding."
- **Slides / copy:** "Build a pitch deck in pptx or Figma from this doc: show the slide plan and data questions first." / "Rewrite the empty-state copy on this screen in plain words in our project voice."

When working in Figma, always right-click the frame or page → **Copy link to selection** and paste
the link into your message so the agent does not guess the file.

## Writing voices

`writing-texts` keeps personal voice rules in `~/.voice/user.md` and product voice rules in
`<project>/.voice/project.md` (independent of the agent). Personal messages use the user voice; UI
copy and product docs use the project voice without borrowing personal tone. Agent instructions,
machine prompts, code and ordinary replies do not trigger voice setup. On the first eligible task,
the helper (Python 3.9+) creates missing profiles as unconfigured, saves new rules only with
consent, and migrates legacy `~/.agents/voice.md` and `<project>/.claude/voice.md` with local
backups, compatibility symlinks and conflict review (checked per project, no private hooks needed).

## Optional companions and troubleshooting

`design-screens` automatically uses one matching third-party visual or critique skill if your
session has it (`mobile-app-ui-design`, `frontend-design`, `impeccable`, `design-motion-principles`,
`emil-design-eng`, `dataviz`, `design-critique`), and works cleanly without them.

<details>
<summary>Install optional third-party visual skills</summary>

`dataviz` ships inside Claude Code. `frontend-design` installs as a Claude Code plugin:

```bash
claude plugin install frontend-design@claude-plugins-official
```

The other five install via [skills.sh](https://skills.sh) (requires Node.js; replace `-a claude-code`
with `-a codex` for Codex, drop `-g` for one project):

```bash
npx skills add pbakaus/impeccable@impeccable -a claude-code -g -y
npx skills add kylezantos/design-motion-principles@design-motion-principles -a claude-code -g -y
npx skills add emilkowalski/skills@emil-design-eng -a claude-code -g -y
npx skills add ceorkm/mobile-app-ui-design@mobile-app-ui-design -a claude-code -g -y
npx skills add anthropics/knowledge-work-plugins@design-critique -a claude-code -g -y
```

Restart your agent, then check or update with `npx skills list`, `npx skills check` and
`npx skills update`. Search more skills with `npx skills find <word>`.

</details>

<details>
<summary>Troubleshooting</summary>

| Symptom | Cause and fix |
|---|---|
| Skills don't show up | Session started before install. Restart your agent. |
| Agent asks about medium or design system again | Started outside the folder containing `.design/design.md`. Launch from the product folder. |
| Figma: can't reach Figma | MCP not authorized. Run `/mcp` → `figma` in Claude Code, or reconnect Figma MCP in your agent. |
| Figma: stops after a few reads | Seat limit (6/month on View/Collab, 20 on Starter). Upgrade to Dev or Full on a paid plan. |
| Figma: reads fail later in the day | Daily read cap (200 on Professional/Organization, 600 on Enterprise). Continue tomorrow. |
| Figma: edits wrong file or unwanted change | Always paste the frame link (and install `superpowers` in Claude Code). Restore via **File → Show version history**. |

</details>

## Feedback, extras and license

- **Extending and feedback:** see the protocol at the end of
  [`skills/figma-plugin-api-rules/SKILL.md`](skills/figma-plugin-api-rules/SKILL.md) (keep
  project-specific notes in `<project>/.design/design.md`). Report bugs or share what worked via
  [GitHub Issues](https://github.com/schudarin/chudarin-design-skills/issues) or
  [Telegram](https://t.me/chudarin).
- **Also by me:** [chudarin-context-mod](https://github.com/schudarin/chudarin-context-mod), a side
  panel for Claude Code showing what fills your context and what each action costs (separate plugin
  in the same `chudarin` catalog).
- **License:** MIT, see [`LICENSE`](LICENSE).
