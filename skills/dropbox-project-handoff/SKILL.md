---
name: dropbox-project-handoff
description: Inspect and migrate Dropbox development projects across Macs. Use for setting up a new Mac, a new checkout, switching computers, missing Python environments, stale editable imports, nested uv projects, Dropbox ignore rules, cloud cleanup or recovery of local work.
---

# Dropbox project handoff · Version 2.1

Use this folder directly in Codex, Claude Code, Gemini CLI or any agent that can read Markdown. Resolve companions relative to this file. For a manual start, give the agent the path to this file, the full project key and the scope. For example, “Read ~/Downloads/dropbox-project-handoff/SKILL.md. Inspect otters/isoster on this Mac in read-only mode. Report before changing anything.”

## Start here

1. Confirm the requested action, device, account, active Dropbox path and current writer. Use one writer per synced checkout. Read local project instructions. Keep all other projects out of scope.
2. Read [storage policy](references/storage-policy.md) and the applicable profile. Use [Qingsong](references/projects/qingsong.md), [isoster family including MockGal](references/projects/isoster-family.md) or [MaNGA and ALF](references/projects/manga-legacy.md). Also look in `references/projects` for a private profile that is not in Git; never commit or publish one. For another project use the [profile template](templates/project-profile.md). Treat recorded states as historical evidence. Recheck the machine.
3. Do a read-only inventory **before any migration**. First confirm local availability in Finder. Avoid recursive scans of a cloud-only parent. For helpers use Python 3.11 or newer with `-IB`, a trusted Git and a local uv supporting `sync --check`. A Mac's system Python may be older. If prerequisites are absent, inspect manually. Never auto-install tools.
4. Choose the current scope below. Stop after inspection when asked for a plan. Before consequential changes, report what is at risk and obtain authorization for any uncovered effects. Carry forward existing approvals within scope.

```sh
KIT="$HOME/Downloads/dropbox-project-handoff"
KEY=must/qingsong    # Replace with the agreed exact key under work/project
python3 -IB "$KIT/scripts/project.py" "$KEY"
python3 -IB "$KIT/scripts/inspect.py" "$KEY"
```

The first command prints paths and local rule status. The second lists dependencies, signals and blind spots without running Git or project code. For an already available, trusted repository, run `python3 -IB "$KIT/scripts/inspect.py" "$KEY" --fsck`. Review the JSON even on exit 0. A successful scan means the inspection ran. It does not authorize writes or establish cloud or peer state.

| Task | Procedure |
|---|---|
| Set up a Mac for the first time | [New Mac checklist](references/new-mac-checklist.md) |
| Install or understand the uv wrapper | [The uv wrapper](references/uv-wrapper.md) |
| Migrate, install or verify | [Migration and verification](references/migration-procedure.md) |
| Switch computers or branches | [Cross-Mac handoff](references/cross-mac-handoff.md) |
| Review or retire cloud files | [Cloud cleanup and rollback](references/cloud-cleanup.md) |
| Check local Dropbox rules | [Baseline template](references/rules.dropboxignore.txt) |
| Record results and limitations | [Migration report](templates/migration-report.md) |
| Upgrade from Version 1 | [Compatibility changes](CHANGELOG.md) |

## Non-negotiable safeguards

- Keep the historical source path. A missing checkout `.venv` is intentional. Never recreate, copy or symlink it into Dropbox. Build on each Mac independently. Never run unscoped `uv sync` or `uv run` in a shared checkout. The [uv wrapper](references/uv-wrapper.md) scopes both; confirm with `command -v uv` that it is the one in use.
- Protect all unfinished work, including ignored files, drafts, research products and hidden metadata. No automatic checkout, pull, stash, reset, clean, merge, rebase, push, prune, commit, worktree repair or modification of shared lockfiles.
- Preserve separate trees on divergence. An archive must cover the actual proposed removal. Never infer a cloud backup from Git or a local absence. Keep secrets and recovery archives private outside Dropbox.
- Never change selection, rules, shared settings, launchers or cloud content without authorization for that effect. Never automatically delete a file, empty Trash or purge recovery history. Never use an excluded path for a test.
- Use no data downloads, real-data jobs, publications, timing campaigns or automatic cache maintenance as part of a software check. Record software, data, hardware and second-Mac readiness separately. Stop on unresolved mismatches.
- Keep machine details and audit outputs local. Use the [report](templates/migration-report.md) to distinguish verified observations, exceptions and next steps. Leave the checkout unchanged during inspection and comparison.
