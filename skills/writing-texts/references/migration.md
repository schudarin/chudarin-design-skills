# Profile initialization and migration

Run `scripts/voice_profiles.py` from this installed skill, not a script copied from an unrelated project. It uses Python 3.9+ and the standard library. It changes storage, never the meaning of writing preferences.

## Invocation

```sh
python3 "<skill>/scripts/voice_profiles.py" inspect --home "<home>" --project-root "<project>"
python3 "<skill>/scripts/voice_profiles.py" apply --home "<home>" --project-root "<project>"
```

Use `--scope user` without a project. Use `--scope project --project-root "<project>"` for a deliberate project-only migration. Paths must refer to the actual user's home and confirmed project root. The helper never scans other projects or infers a root from its working directory.

Inspection writes nothing. JSON contains one result per scope: `status`, `action`, `ok`, canonical and legacy paths, and backup paths when used. Exit code 0 means the requested inspection/application succeeded; 2 means at least one scope needs attention. In inspection, `pending` is a plan, not a completed migration. Check both scope results even if one failed.

| Result | Response |
|---|---|
| `ready`, action `none` | Read the profile. Do not rewrite it or invite onboarding again. |
| `pending`, action `create` | Apply: create a minimal unconfigured profile. No invented rules. |
| `pending`, action `migrate` | Apply: preserve legacy bytes, add schema metadata, verify, install the compatibility link. |
| `pending`, action `reconcile` | Apply: bodies match exactly; retain the canonical profile and replace the duplicate legacy file with a link. |
| `conflict` | Read both files and show the conflicting rules. Obtain agreement on a concrete result; do not guess which wins. |
| `unsupported` | Do not downgrade a newer schema. Report that the installed helper cannot migrate it. |
| `error` | Report the concrete failure. Preserve sources and backups; do not claim success or bypass permissions. |

## Known legacy paths

| Scope | Legacy | Canonical |
|---|---|---|
| User | `~/.agents/voice.md` | `~/.voice/user.md` |
| Project | `<project>/.claude/voice.md` | `<project>/.voice/project.md` |

The helper compares bodies byte-for-byte, ignoring only its own schema header. Semantically similar but differently written profiles remain a conflict. Unversioned bodies, including unrelated legacy frontmatter, remain intact under the new header. Imported content stays `imported`; moving a file is not fresh confirmation of its rules.

A known legacy regular file becomes a relative symlink to the verified canonical file. If no legacy path exists, no agent directory is created. The new skill reads canonical paths directly. Unexpected symlinks, invalid metadata, a missing target of an existing compatibility link and unknown fields stop automatic handling.

## Recovery and conflicts

Before changing a source, the helper saves exact bytes in the profile directory's `backups/` subdirectory, with a content hash in the filename. A local ignore file excludes backups, the lock and temporary files from ordinary Git staging. Do not force-add them or copy them into the public package. Profiles themselves remain project files; sharing them follows that project's policy.

Writes use temporary files and checked replacement. An OS lock serializes helper runs; changed source snapshots abort the operation. These checks do not lock unrelated editors: keep files closed to manual edits during a migration and inspect again if anything changed.

After a partial failure, inspect again. For example, a verified canonical file with an unchanged legacy duplicate is recoverable by `apply`; it finishes the link without adding duplicate rules or backups. A current schema header alone does not prove the compatibility step finished. Do not delete backups automatically.

For a semantic conflict, prepare a proposed canonical body and obtain approval. Preserve both originals outside tracked files before applying the exact approved result. Resolve the old path to the canonical file only after checking that every approved rule is present. Re-run inspection to verify readiness; do not use a force flag or fabricate matching contents to bypass a conflict.

## Nonstandard profiles and update delivery

Do not automatically move a blog skill's private voice, a brand guide or another file merely named “voice”. Read its purpose and references first. Separate reusable tone/terms from publishing instructions; propose extraction without breaking the specialized workflow. Historical archives need no bulk path replacement.

Migration runs when the host loads this updated skill for an eligible task, not when a package is downloaded. A session holding an old copy may need a fresh skill load. Each project's profile is checked independently. No private hook, scheduler or particular agent installation is required. Do not claim compatibility with an untested host or platform.
