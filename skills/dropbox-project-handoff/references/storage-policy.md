# Storage and local rules

Treat the entire path relative to `~/Dropbox/work/project` as the key. Verify Dropbox Preferences → Sync and the actual physical root from `~/.dropbox/info.json`. The helper targets a personal account. Review team accounts, alternate roots and linked paths manually. Never use a retired CloudStorage copy as a new live tree.

| Content | Default home |
|---|---|
| Shared code, manifests, lockfiles, fixtures, papers, notebooks and chosen outputs | `~/Dropbox/work/project/<key>` |
| Independent interpreter | `~/Development/venvs/<key>` |
| Local build and tool output | `~/Development/build/<key>` |
| Shared package cache on this Mac | `~/.cache/uv` |
| Disposable calculations | `~/Research/scratch/<key>/<run>` |
| Private independent recovery material | `~/Research/recovery/<key>/<date-or-run>` |

Preserve `~/code`. Keep large research data at its approved volume paths. Check mount identity, expected folder and capacity before any authorized data operation. Do not create substitute mount directories. A backup volume may hold sole copies. Keep intentional synced results even when generated.

Use the root key for a uv workspace. For an independent nested project choose a distinct sibling environment and build path outside the parent environment. Never create a virtual environment under another one. See the ALF example. Keep any local manifest copies and editable source links required for the environment.

## The uv wrapper

On a Mac with the [uv wrapper](uv-wrapper.md), ordinary `uv` commands follow this table without further settings. A project that still has its own `.venv` or a `.uv-venv` file is left as it is.

## Dropbox rules

Review the single active personal `~/Dropbox/rules.dropboxignore` on every Mac against [the baseline](rules.dropboxignore.txt). The template is inert. Do not create per-project ignore files. Preserve order, comments, unrelated customizations and negations. The helper checks literal presence only. Review effective precedence, case collisions and vendor fixtures. If authorized, back up the original, then merge only necessary entries through Dropbox's ignore-rules workflow. A narrow project-specific line belongs in that same file. Use one when a tool must write a machine-specific file inside the checkout, such as a compiled library loaded from beside its source.

Treat new paths, existing synced folders and selective sync separately. Existing items may still be online. Check the website before claiming deletion. To test a rule with authorization, use a fresh harmless child inside a selected parent, a harmless control beside it and no pre-existing path. Confirm the control reaches the web and peer while the marker stays local. Remove only your markers. Never change unrelated picker selections.

Set pytest's cache outside the project or pass `-p no:cacheprovider`. Specify external output for Sphinx, wheels, Rust, figures and timing scratch when appropriate. Keep publication outputs and project-required deliverables where approved. Do not globally exclude `build`, `output`, `data`, `.git` or worktrees.

For maintenance reviews, check the actual uv cache path and size. Report unexpected growth. Pruning and scheduling are separate tasks. Never treat every folder under `~/.cache` as disposable.
