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
  <a href="#-figma-setup-optional"><img alt="Figma MCP optional" src="https://img.shields.io/badge/Figma_MCP-optional-F24E1E?logo=figma&logoColor=white"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2EA44F"></a>
</p>

**Design skills for AI agents. Figma, prototypes and code.** Seven skills for screens, user flows,
design systems, presentations and text inside your design system. Works in Claude Code, Codex,
Antigravity and other agents.

Left to themselves, agents build generic screens and break things quietly. In Figma, a variable
never binds, a component set deletes itself when its last variant moves out, or a screen sits on
hardcoded values until someone switches the theme. In HTML prototypes and product code, the agent
skips states, works around your components and tokens, and hands over a first pass nobody checked.

These skills grew out of real design work with AI agents across Figma, prototypes and product code.
One skill for each stage of work, plus a pack of recorded Figma Plugin API failures with the way
around each one. Every rule here comes from a real breakage, not a reading of the docs.

Overview and install on one page: [skills.chudarin.com](https://skills.chudarin.com) · [Article: Agent, open Figma](https://chudarin.com/posts/figma-agent-skills) · [Русская версия](README.ru.md)

## 👋 Who it's for

Product designers, design leads and builders working with AI agents. You install the skills once
and work in chat: describe a screen, open your product repository, or paste a Figma link.

What that looks like in practice: you start in your product folder and ask for a screen, a flow, an
audit or a prototype. In a project it hasn't seen yet, the agent looks for what already exists: a
design-system doc, existing screens, variables in Figma, or tokens and components in code. What it
didn't find, it asks in at most two questions, then writes the answers into `.design/design.md` so
it doesn't ask again. When you ask to change one element on an approved screen, it changes that
element, leaves the rest of the screen alone, and does not overwrite your hand edits.

## 🛠️ Three media, two modes, and a critic

`design-screens` works in whichever medium fits the task. You pick the medium and the mode at the
start, and the agent saves the choice in `.design/design.md`.

### Where it builds

- **Figma.** Works from your existing components and variables through Figma MCP and the Plugin API,
  reads back every binding it writes instead of assuming it applied, and avoids documented Plugin
  API traps.
- **Interactive HTML prototypes.** Standalone pages served on `localhost` outside the product (never
  `file://`), one folder per round (`<name>-v2`, `<name>-v3`) so earlier takes stay live to compare.
  Ships with a shared, zero-dependency review panel (`skills/design-screens/assets/panel/` plus a
  no-cache local server `serve.py`) for switching versions, device widths (phone, tablet, desktop,
  whole window), themes, and stepping through or playing named user scenarios. Once you approve a
  prototype, shared changes land in the design system first, and the screen is ported into product
  code step for step, checked with side-by-side screenshots and computed styles.
- **Product code.** Builds straight inside your codebase using existing components and tokens, then
  checks the running page against the DOM, computed styles and screenshots across widths and themes.

### Draft vs Design mode, and the read-only critic

- **Draft** is for fast rough takes to pick a direction. It skips the critic, and every showing starts
  with `draft, not checked`. Once you pick a direction, the task switches to Design and the critic
  runs before any polish.
- **Design** runs the full process. Before the agent shows you a screen, an **independent read-only
  critic** (a separate pass that did not build the screen and cannot edit files or Figma) runs four
  checks in fixed order:
  1. **Completeness:** every element and state from the brief is present, including error, empty and
     loading states this feature adds.
  2. **Accuracy:** checked directly against Figma node properties or the live DOM and computed styles
     (tap targets, token and variable bindings, spacing, overflow, clipped shadows).
  3. **Product style:** checked against your recorded signature traits, saved approved screenshots
     and design-system vocabulary, plus a checklist of generic AI defaults (all-caps kickers,
     frosted-glass bars, nested cards, unrequested mono type) unless your product uses them.
  4. **Composition:** full-scale screenshots checked for dead zones, misaligned edges, consistency
     across sibling screens in the flow, and controls that look like what they do.

The screen goes to you only after a `SHOW` verdict. Any `FIX-FIRST` finding gets fixed and
re-checked first.

## 🧩 The skills

```mermaid
flowchart LR
  plan["🗺️ Plan<br/>plan-user-flows"] --> design["🎨 Design<br/>design-screens"]
  audit["🔍 Audit<br/>audit-design-system"] --> design
  design --> fix["🔗 Repair<br/>figma-fix-variable-bindings"]
  rules["🧰 figma-plugin-api-rules"] -. before Figma writes .-> design
  rules -.-> fix
  text["✍️ writing-texts"] -. copy and docs .-> design
  text -.-> slides["🖼️ Slides<br/>design-slides"]
```

| Skill | Where | You type something like | What happens |
|---|---|---|---|
| `plan-user-flows` | Figma, prototype, code | "What screens do we need for checkout?" | Maps every screen and state, entry and exit points, and where they will live (Figma pages or prototype panel paths) before anything is built |
| `audit-design-system` | Figma, code | "Audit this file (or component folder) and list the debt" | Reads your Figma file or codebase (tokens, components, HTML prototypes) and reports components, tokens, patterns and debt. Stays read-only unless you ask to create Figma documentation pages or a code review catalogue |
| `design-screens` | Figma, prototype, code | "Build an HTML prototype of notification settings" · "Change the header on this frame" | Runs the design process across Figma, HTML prototypes and product code: style source, brief per screen, Draft or Design mode, read-only critic, and one-element edits on approved work |
| `design-slides` | Figma, pptx, HTML | "Make a pitch deck from this doc" · "Fix this presentation, it looks generated" | Story first, one claim per slide, style from your template or brand, every number checked against sources, export checked before you get it |
| `figma-plugin-api-rules` | Figma | nothing, it loads on its own | Field-tested Figma Plugin API failures and the way around each one. Loads before the agent writes to Figma and checks results back |
| `figma-fix-variable-bindings` | Figma | "Variables on this page are detached, fix them" | Scans typography, spacing, corner radii and solid fills/strokes for detached, orphaned and hardcoded values, shows a report, and rebinds only after you approve |
| `writing-texts` | Any text | "Rewrite this so it sounds like a person" · "Check the button labels" | Clear prose in any language: UI copy, docs, articles, slides. Separate user and project voices in `~/.voice/user.md` and `<project>/.voice/project.md`; saves preferences only with consent |

Every skill has a `SKILL.md` and focused reference files: Plugin API pitfalls by area (components
and variants, instances, layout and geometry, text and fonts, variables and modes, connectors,
annotations, publishing hygiene, FigJam, prototype links, the tool layer, building a screen from
code), audit checklists, per-screen briefs, UX rules routed by screen content, and critic checks.
Mostly plain Markdown, plus a few small local helpers (the HTML prototype review panel and no-cache
server, the Claude Code session digest script, and the Python voice-profile helper). No build step,
no background services, nothing phones home.

## 💡 Why it's not just prompting

In Figma, most failures between an agent and a file are silent. The call returns success, the frame
looks plausible, and the binding never applied. `setBoundVariable('cornerRadius', v)` binds four
per-corner fields while the aggregate key you checked stays empty. A licensed font missing from the
sandbox makes text writes fail in ways that read as your mistake. An instance's `children` omits
hidden descendants, so any inventory built from it is wrong.

In HTML prototypes and product code, the failure mode is different but just as quiet: the agent
glances at its own screenshot and misses clipped shadows, missing states, hardcoded hex values, or a
batch of "cleanups" that quietly erased a deliberate signature trait of your product.

Asking nicely fixes none of that. What works is knowing where the tools fail, separating the builder
from a read-only critic, and keeping project rules and approved screenshots in `.design/design.md`.

## 📦 Install

Pick your agent below, install the skills once, and restart the agent so they load. If you work in
HTML prototypes, product code, slides or text, you can start right away. For Figma, also follow
[Figma setup (optional)](#-figma-setup-optional).

### Claude Code

If you don't have Claude Code yet, open Terminal (⌘ + Space, type `Terminal`, Enter) and install it:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Start it with `claude`, exit with `/exit`. Full setup guide:
[docs.claude.com/en/docs/claude-code/setup](https://docs.claude.com/en/docs/claude-code/setup).

Install these skills as a plugin:

```bash
claude plugin marketplace add schudarin/chudarin-design-skills
claude plugin install chudarin@chudarin
```

Both commands also work inside the chat as `/plugin marketplace add …` and `/plugin install …`.

Recommended companion: `superpowers`. These skills decide *how* to design once the task is clear;
`superpowers` clarifies *what* the task is first (for example, asking which project, medium or file
before starting):

```bash
claude plugin install superpowers@claude-plugins-official
```

Quit Claude Code and start it again so the plugins load, then verify:

```bash
claude plugin details chudarin@chudarin
```

Inside a chat, the skills appear as `chudarin:design-screens`, `chudarin:plan-user-flows`,
`chudarin:writing-texts`, and so on. The agent picks them up automatically when the task matches,
and you can name one directly.

**Or hand it to the agent.** If Claude Code is already installed, paste this into the chat:

```
Install https://github.com/schudarin/chudarin-design-skills: run the Claude Code install commands from its README (and the Figma plugin command if I'll work in Figma)
```

Prefer Claude Code without the plugin system? Install through Skills CLI instead (`npx skills add schudarin/chudarin-design-skills -a claude-code -g -y`) or symlink `skills/*` into `~/.claude/skills/`.

### Codex

Every skill ships with `agents/openai.yaml` for Codex. Explicit invocation uses `$skill-name`, and
implicit invocation is enabled on all seven skills.

Install with the Skills CLI from [skills.sh](https://skills.sh) (requires Node.js):

```bash
npx skills add schudarin/chudarin-design-skills -a codex -g -y
```

`-a codex` picks Codex, `-g` installs for every project (drop `-g` to install into one project
only), and `-y` skips the confirmation prompt. Restart Codex after installing.

Without Node.js, clone the repo and symlink into `~/.agents/skills/` using the three commands in the
next section.

### Antigravity and other agents

Clone the repository and link every skill folder into `~/.agents/skills/`:

```bash
git clone https://github.com/schudarin/chudarin-design-skills ~/chudarin-design-skills
mkdir -p ~/.agents/skills
for s in ~/chudarin-design-skills/skills/*; do ln -sfn "$s" ~/.agents/skills/; done
```

Restart the agent so it picks up the skills.

If your agent looks for skills in another directory (for example `~/.claude/skills/`), link there
instead. On an agent without a skills loader, pass the relevant `SKILL.md` as a context file before
the task.

## 🎨 Figma setup (optional)

**Skip this section if you don't work in Figma.** HTML prototypes, product code, pptx or HTML
presentations, and `writing-texts` need no Figma connection or seat.

### 1. Connect Figma MCP

- **Claude Code:** install Figma's official plugin, which provides both the MCP server and Figma's
  own `figma-use` instructions that these skills build on:

  ```bash
  claude plugin install figma@claude-plugins-official
  ```

  Restart Claude Code, type `/mcp` in the chat, pick `figma`, and authorize the connection in your
  browser.
- **Codex, Antigravity and other agents:** connect the official
  [Figma MCP server](https://developers.figma.com/docs/figma-mcp-server/) in your agent's MCP
  settings and sign in to Figma. Make sure Figma's `figma-use` instructions load before the first
  `use_figma` call (from the official Figma plugin if your host has one, or via the MCP resource
  `skill://figma/figma-use/SKILL.md`).

### 2. Check your Figma seat limits

Figma limits an agent by seat, not by skill:

| Seat | Starter | Professional | Organization | Enterprise |
|---|---|---|---|---|
| View, Collab | 20 reads a month | 6 reads a month | 6 reads a month | 6 reads a month |
| Dev, Full | 20 reads a month | 200 a day, 10 a minute | 200 a day, 15 a minute | 600 a day, 20 a minute |

A View or Collab seat is enough to look at a file once, not to work. You need Dev or Full on a paid
plan.

The limits count reads. Writing into a file is exempt and free while Figma's beta lasts. Source and
current numbers: [Rate limits & access](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/)
in Figma's developer docs, as of September 2026.

## 📁 Where to run it

Always start your agent from the product's folder: either its repository, or a dedicated folder when
you work only in Figma:

```bash
mkdir -p ~/Design/my-product
cd ~/Design/my-product
```

Then launch Claude Code (`claude`), Codex (`codex`), or open that folder in Antigravity.

The folder matters. `design-screens` writes what it learned about your project (medium, design
system pointer, Figma file, signature traits, approved and rejected decisions) into
`<project>/.design/design.md` and saves screenshots of approved screens into
`<project>/.design/shots/`. If a repository holds several products, `.design/design.md` acts as an
index with one file per product. `design-slides` stores presentation state in
`<project>/.design/slides/<deck>.md`. Every later session reads those files instead of asking again.
Start from another folder and you start from zero.

Legacy compatibility: if an older project still has `<project>/.claude/design.md` (with
`.claude/design-shots/` or `.claude/slides/`), the skills still read it as a fallback. New projects
create `.design/`.

## 🚀 First tasks

Start with a read-only audit or a prototype task: nothing changes in your product until you approve.

**HTML prototype (`design-screens`):**

```
Build an interactive HTML prototype of notification settings with the review panel and scenario steps. Run the critic checks before showing me.
```

**Product code (`design-screens`):**

```
Design a profile settings screen in product code using our existing components and tokens. Ask first if any state or component is missing.
```

**User flows (`plan-user-flows`):**

```
Plan a password reset flow for a web app starting from login. Map every screen, error and loading state as prototype panel paths before building.
```

**Design system audit in code or Figma (`audit-design-system`):**

```
Audit the design system in this component folder (or at https://figma.com/design/…). List tokens, components, duplicates and debt. Keep it read-only for now.
```

**Variable bindings in Figma (`figma-fix-variable-bindings`):**

```
https://figma.com/design/… Scan typography, spacing, corner radius and colour bindings on this page. Report what is detached or hardcoded before rebinding anything.
```

**Presentations (`design-slides`):**

```
Build a pitch deck in pptx or Figma from this doc: show the slide plan and data questions first, verify every number against the source, and check the final export.
```

**UI copy and text (`writing-texts`):**

```
Rewrite the empty-state copy on this screen in plain words, respecting our project voice. If I tweak a phrase, ask before saving it.
```

Working in Figma? Right-click the frame or page → **Copy link to selection** and paste the link into
your prompt every time. Without a link, the agent guesses which file and page you mean, and it
guesses wrong.

## 🧭 Which skill when

- "What screens do we need for this feature?" → `plan-user-flows`
- "What's in this design system, where is the debt, document it" → `audit-design-system`
- "Design / prototype / change / port this screen" → `design-screens` (pulls in
  `figma-plugin-api-rules` automatically when working in Figma)
- Anything that writes to Figma → `figma-plugin-api-rules`
- "Variables are detached / hardcoded / Figma says «Variable was deleted»" → `figma-fix-variable-bindings`
- "Make / restyle / fix a presentation" → `design-slides`
- "Rewrite this so it doesn't read as generated" → `writing-texts`

## 🔄 Update and remove

**Claude Code:**

```bash
claude plugin update chudarin@chudarin      # newest version, restart to apply
claude plugin uninstall chudarin@chudarin   # remove
claude plugin list                          # what is installed right now
```

**Codex (Skills CLI):**

```bash
npx skills check
npx skills update
```

**Antigravity and symlink install:**

```bash
cd ~/chudarin-design-skills && git pull
for s in ~/chudarin-design-skills/skills/*; do ln -sfn "$s" ~/.agents/skills/; done
```

Restart your agent after updating. To remove a symlink install, delete the symlinks from
`~/.agents/skills/` and remove `~/chudarin-design-skills`.

## 🩺 When it doesn't work

| What you see | What it means | What to do |
|---|---|---|
| The skills don't show up | They are installed, but the session is an old one | Restart your agent so it reloads skills and plugins |
| The agent asks about your medium or design system again | You started from a folder without `.design/design.md` | Start the agent from the same product folder every time |
| Figma: the agent says it can't reach Figma | Figma MCP isn't authorized | In Claude Code type `/mcp`, pick `figma`, and log in; in other agents reconnect Figma MCP |
| Figma: it stops after a handful of reads | Seat limit: 6 reads a month on View or Collab, 20 on Starter | Ask for a Dev or Full seat on a paid plan |
| Figma: reads start failing later in the day | Daily read limit: 200 on Professional and Organization, 600 on Enterprise, across all tools | Continue tomorrow, or split the work across days |
| Figma: it works in the wrong file or page | It had no link and guessed | Paste a Figma link every time (and install `superpowers` in Claude Code) |
| Figma: it changed something you didn't want | Figma keeps the file's history | **File → Show version history**, restore the earlier version |

## ➕ Recommended alongside

**Nothing in this section is required.** The skills in this repo work on their own. Everything below
is someone else's skills, not mine.

`design-screens` also uses one visual skill per task: a mobile-UI, web, motion or charts skill,
whichever matches the screen. It requires none of them. It reads the list of skills your session
actually has, loads the one matching the task type, and if none is installed, says so and works from
your design system, your existing screens and its own rules for text and controls instead. The names
it looks for: `mobile-app-ui-design`, `frontend-design`, `impeccable`, `design-motion-principles`,
`emil-design-eng`, `dataviz`, and `design-critique` for the review pass.

### Installing them

`frontend-design` is Anthropic's own and comes as a Claude Code plugin:

```bash
claude plugin install frontend-design@claude-plugins-official
```

`dataviz` ships inside Claude Code. Nothing to install.

The other five live on GitHub and install with the Skills CLI from [skills.sh](https://skills.sh).
It needs Node.js: type `node -v` in Terminal, and if it says `command not found`, install the LTS
build from [nodejs.org](https://nodejs.org) first. Then run one command per skill in Terminal, not
in the chat:

```bash
npx skills add pbakaus/impeccable@impeccable -a claude-code -g -y
npx skills add kylezantos/design-motion-principles@design-motion-principles -a claude-code -g -y
npx skills add emilkowalski/skills@emil-design-eng -a claude-code -g -y
npx skills add ceorkm/mobile-app-ui-design@mobile-app-ui-design -a claude-code -g -y
npx skills add anthropics/knowledge-work-plugins@design-critique -a claude-code -g -y
```

The flags: `-a claude-code` picks the agent, `-g` installs for every project rather than the current
folder, `-y` skips the confirmation. Drop `-g` to install into one project only. For Codex, replace
`-a claude-code` with `-a codex`.

Restart your agent, then check what landed:

```bash
npx skills list
```

Later, `npx skills check` shows which of them have a newer version and `npx skills update` pulls
them all.

Any other skill on skills.sh installs the same way, `npx skills add owner/repo@skill-name`, and
`npx skills find <word>` searches the catalogue from Terminal. Read the licence before installing
someone else's work. If a name above has since moved or gone, nothing breaks: `design-screens`
checks which skills you have installed on every run rather than trusting this list, so an outdated
name gets in the way of nothing.

Button labels and interface text go through `writing-texts`. If you already have a writing skill of
your own, keep using it instead.

## ✍️ Writing voices and upgrades

`writing-texts` keeps personal writing preferences in `~/.voice/user.md` and the product's voice in
`<project>/.voice/project.md`, independently of the agent. Personal messages use the user voice; UI
and product documentation use the project voice without borrowing personal tone. Agent instructions,
machine prompts, code and ordinary assistant replies do not trigger voice setup.

On the first eligible task, including copy written inside design work, the skill creates both
profiles if needed. A profile with no confirmed preferences explicitly stays unconfigured. New
preferences are saved with consent; creating a file does not invent a writing style. Outside a
project, only the user profile is needed. The helper requires Python 3.9 or later.

After updating the skill, its next eligible invocation checks each profile's schema. It preserves
existing `~/.agents/voice.md` and `<project>/.claude/voice.md` contents in the new locations, keeps
local backups, and replaces existing old paths with compatibility symlinks. Conflicting files are
shown for review instead of silently merged. Package download alone does not run a migration, and
each project is checked separately. A fresh skill load may be needed in an already running session.
No private hook or second agent installation is required.

## 🤝 Contributing

Each skill documents how to extend it; for `figma-plugin-api-rules` the protocol is at the end of
its [`SKILL.md`](skills/figma-plugin-api-rules/SKILL.md). Facts about one specific project or Figma
file (node IDs, local conventions) don't belong here. Keep those in `<project>/.design/design.md` or
your own notes.

Feedback is welcome: tell me what worked, where you had to step in, and what diverged from your
expectations. Open an [issue](https://github.com/schudarin/chudarin-design-skills/issues) or send a
note on [Telegram](https://t.me/chudarin).

## 🎛️ Also by me

[chudarin-context-mod](https://github.com/schudarin/chudarin-context-mod): a side panel for Claude
Code that shows what fills your context and what each action costs. A separate plugin in the same
`chudarin` catalog.

## 📄 License

MIT, see [`LICENSE`](LICENSE).
