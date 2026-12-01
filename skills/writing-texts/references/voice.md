# User and project voices

Keep general writing rules in the skill and individual preferences outside it. Use the actual user's home for `~`, independently of which agent is installed.

## Profiles and routing

| Profile | File | Contents |
|---|---|---|
| User | `~/.voice/user.md` | Personal tone, vocabulary, rejected wording and writing samples across projects. |
| Project | `<project>/.voice/project.md` | Audience, forms of address, product terminology, interface and documentation rules shared by authors. |

Select by the text's speaker and purpose:

- **On the user's behalf:** use the user profile. Take only relevant project names and terms from the project profile.
- **From the product:** use the project profile, then general writing rules. Do not borrow personal tone, signatures, jokes or slang, even if the project profile is unconfigured.
- **Specs, tickets, reports for people:** use project terminology and a clear neutral register unless an authored format is requested.
- **Agent instructions, machine prompts, code, configuration, ordinary assistant replies:** exit the workflow before setup. In mixed files, apply it only to the requested prose.

The current task's explicit requirements take precedence. A temporary exception does not change a profile. Apply language-specific preferences only to the relevant language; never assume Russian and English are the only supported languages.

## Required setup

Before the first eligible text in a task, including nested design/development work:

1. Resolve the user's home and the current project root from the task/workspace context. Use the repository root for a normal repository; respect an explicitly identified independent project within a larger workspace. Do not use an arbitrary subdirectory, home directory or filesystem root as a project. Clarify ambiguity before writing a project profile.
2. Resolve this installed skill's absolute directory. Run the helper with quoted absolute paths, replacing the placeholders:

   ```sh
   python3 "<skill>/scripts/voice_profiles.py" inspect --home "<home>" --project-root "<project>"
   ```

   Without project context use `--scope user` instead of `--project-root`. For an isolated test, pass the test home explicitly; never change or read real profiles.
3. If inspection reports a safe pending action, run the same command with `apply` instead of `inspect`. Initialization and mechanical migration are expected setup, not preference learning. An explicit read-only request overrides setup writes: inspect only and report missing profiles. Read [migration.md](migration.md) for conflicts, failures and compatibility details. Do not bypass a filesystem denial or substitute an agent-specific location.
4. Read both profile files after setup. Apply only the layers selected above. Check independently when changing projects; one project's migration says nothing about another.

New profiles use [../assets/user.md](../assets/user.md) and [../assets/project.md](../assets/project.md). Both exist even when no preferences are known. Keep the explicit unconfigured note instead of inventing a voice. If setup cannot finish, disclose which layer is unavailable. An unambiguous existing legacy profile can be read without changing it while migration is blocked; do not choose silently between conflicting profiles or claim successful initialization.

When delegating an eligible text task, pass the resolved home, project root and applicable profile paths so the same startup check runs in that context.

## Metadata and contents

Keep this frontmatter at the start of each file; the helper validates these three fields:

```yaml
schema_version: 1
scope: user
state: unconfigured
```

Use `scope: project` in a project profile. Keep field names and values unchanged across languages; write the body and headings in the user's language. States are `unconfigured` (no confirmed rules), `imported` (legacy content preserved without inventing confirmation), and `configured` (confirmed preferences). Do not mark an entire imported profile confirmed merely because one new rule was approved. Schema version tracks structure, independently of the skill release.

Keep personal examples and project policy separate. Do not duplicate every general rule in each file. Preserve existing dates and examples; never invent their provenance. Update the unconfigured note and state when the first confirmed preference is added.

## Initial personalization

If setup just created an unconfigured user profile and writing itself is the task, optionally offer once: send 2–3 texts to propose personal writing rules. Do not repeat this on later calls merely because the profile is still unconfigured. No invitation is needed during nested design/development work. Explicit requests to learn a voice work in either context.

When samples arrive, show the proposed rules and their target profile before saving. Examples reveal possible preferences, not permission to persist them. Declining or ignoring the invitation does not block the text task.

## Record a lasting correction

Distinguish a reusable preference from a correction to this one text. A one-off fact, length limit or alternate phrase does not automatically become a rule.

Record lasting corrections only in the appropriate voice profile through the consent process below; do not substitute host memory or project notes.

For a reusable correction, propose only the useful records, normally one to three. Show each record's exact wording, target profile, section, date and a short source such as “confirmed wording preference”. Ask which records to save. Write only after agreement, including partial agreement; silence and an ordinary correction are not consent. An explicit “remember this rule” already authorizes the exact rule if its scope and wording are clear.

If a record contradicts an existing one, show the old and proposed wording and confirm the replacement before removing the old rule. Keep unrelated records. After consent, re-read the file to avoid overwriting concurrent edits, save precisely the agreed change, and verify it. A request to remember a preference is handled even inside another skill; do not turn a routine nested edit into an unsolicited interview.

Store short dated records rather than whole conversations. For example, an invented project preference: “Address customers formally in Russian. Confirmed by the user, 2026-01-12.” Do not put private samples in the public skill, tests or release notes.

## Consolidation

When a section grows beyond 15 records, propose merging redundant rules with one or two examples. Show before and after and save only the agreed consolidation. Mechanical schema migration is not permission to rewrite the rules.
