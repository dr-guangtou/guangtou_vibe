# Migration and verification

## 1. Inventory without writing

Follow the entry checklist. Check Dropbox online and locally for selective exclusions, incomplete files and pending sync. Record the exact relative key, other writers and user-approved scope. Avoid hydrating placeholders during inspection. The inspector checks local file flags and never follows directory links. It cannot guarantee a File Provider will avoid network access. Skip the scan until selected content is available.

Inspect JSON for nested manifests, stale absolute paths, project-relative dependencies, volume names, old CloudStorage copies, launchers, pre-commit hooks, environment overrides and generated trees. The inspector samples line locations in selected config and script formats up to 512 KB, with four examples per signal. It skips marked trees, links, online-only entries and large configs. Inspect omissions, scheduling tools, notebooks, IDE interpreters, GUI launch settings and detached jobs separately. Never print credentials.

Use `--git` for status, local branch tracking, worktrees, stashes, ignored paths, submodules and the index. Add `--fsck` for object integrity. Remote refs are local observations and can be stale. Do not run Git in untrusted checkouts or while hidden Git objects are downloading. Inspect every linked Git directory separately.

Propose a plan with [the report](../templates/migration-report.md) including what will be preserved, installed, tested or deferred. Restore to fresh private paths if you find two copies. Complete [recovery checks](cloud-cleanup.md) before retiring anything.

## 2. Verify trusted environments

Review the project profile and package trust first. Python startup can run installed .pth code. Even `--check` can touch uv locks. Keep other writers idle. To check a known environment without installing packages, run the following with KIT and KEY set as in SKILL.md.

```sh
python3 -IB "$KIT/scripts/verify.py" "$KEY" --strict
```

The probe clears inherited Python and uv overrides, uses temporary home and cache paths, checks the interpreter prefix, minor version, intended editable source, installed versions and `uv pip check`. Strict mode adds offline `uv sync --check --locked` with reviewed groups. Treat missing local resolution data as inconclusive. On a lock warning, confirm no concurrent writers and compare the state afterward. No probe runs data analysis or checks cloud state.

## 3. Install only with authorization

For a reviewed profile with a missing external environment and already installed Python, run one command. Omit `--offline` only when package downloads are allowed. Use trusted build backends. For backends that write into the checkout, first rehearse in a recovery copy and design a local build layout.

```sh
python3 -IB "$KIT/scripts/project.py" "$KEY" --ensure --offline
```

| State | Response |
|---|---|
| Absent with clear destinations | Create once from the locked profile and verify |
| Existing and consistent | Recheck only, skip installation |
| Stale lock, dependency or interpreter | Preserve existing paths, report mismatch and plan a separate refresh |
| Partial, redirected or unexpected | Stop and inspect before reuse |

Never delete an occupied path in response to an error. Confirm the resolved paths, interpreter, editable source, manifests and pre-existing changes. For a refresh, preserve the old installation, test in a fresh external environment and agree on the final path. Environment scripts can embed absolute paths. Rebuild at the final path instead of renaming an interpreter tree.

## 4. Run and report

Use `project.py KEY --run COMMAND ...` only for a trusted, explicitly chosen command. This mode performs strict verification and sets the external interpreter on PATH, UV_PROJECT_ENVIRONMENT and external caches. It executes the supplied command with real user access. It is not a sandbox. Inspect wrappers and subprocesses for overrides and implicit output locations. For direct uv launches use `uv run --locked --no-sync`. SGA needs the special layout in its profile.

Check representative tests in a private copy. Compare HEAD, refs, staged entries, ignored and untracked products before and after. Report which execution context passed and any skipped data or timing checks. Leave new shared changes for explicit approval.

## Unprofiled work

Use inspection on any key. Automatic installation and execution are limited to reviewed profiles. For a new project, create a [profile](../templates/project-profile.md), inspect package identity, build behavior, manifests, workspace, import path and groups, then rehearse separately. For ordinary uv projects, scope UV_PROJECT_ENVIRONMENT and UV_CACHE_DIR to the reviewed external paths and set build/cache outputs as in [storage policy](storage-policy.md). Do not impose a Python layout on a document collection, registry or unlocked repository. Extend the reviewed helper mappings only after validating the new project.
