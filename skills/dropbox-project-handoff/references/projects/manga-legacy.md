# MaNGA + Legacy · otters/manga_legacy

Before work read AGENTS.md, CLAUDE.md, docs/SPEC.md, docs/lessons.md, docs/todo.md and docs/progress/index.md. Do not edit Overleaf's Intrinsic Scatter folder or generated data. Never download survey data, change completed runs, launch a campaign or start a backup as part of a handoff.

## Historical Git state on Yuzhe

At `task/c35-review-analyses` commit `e3088da` the checkout was one commit ahead of the observed remote tip `6f79a4d`. Preserve the staged deletion of `config/runs/plan9_b5_whole_order.txt`, untracked `config/runs/plan9_wave2a_order.txt`, four S09 and two S11 results, six ignored S08 tables, launch configuration, heartbeat and older conflicting reflog copy. Confirm changes with the author before staging anything.

The retired CloudStorage copy on `task/c33-draft-outline` was at `f477c42`. Its edited docs/paper/outline.md matched the later blob at `98d68240f`. Do not restore the missing paper directory into C35 or reapply the historical patch.

## Main and nested environments

- Use Python 3.12 with the default workflow, docs and dev groups. Verify the import under `src/manga_legacy/__init__.py` in the current checkout. Use `project.py otters/manga_legacy --ensure` after review, or `verify.py otters/manga_legacy --strict` for verification. Never rerun the older one-time finish.py.
- The historical `~/data/manga_legacy/venvs/c27_rerun_stages` points to the retired checkout. Preserve it. The pre-commit hook can use the external pre-commit on PATH if the old checkout Python is absent. Export UV_PROJECT_ENVIRONMENT and prepend its bin directory to PATH for every authorized hook, GUI and detached launch. Inspect .claude/launch.json. Ruff hooks may change files.
- The independent ALF manifest and lock reside in `alf_cluster`. On Yuzhe use the existing standalone interpreter under `~/data/manga_legacy/venvs/alfpy_env`. Check it with `python3 -IB "$KIT/scripts/verify.py" otters/manga_legacy/alf_cluster --existing-alf --strict`. On a new Mac, the separate ALF key uses a sibling environment named `manga_legacy-alf_cluster` under `~/Development/venvs/otters`. Never place a child environment inside the main one. Preserve external staged runs and their own env/.venv.
- Stage 10 packers expect `~/code/alfpy`, missing at inspection. `~/code/alf` is different. The staged file `~/data/manga_legacy/staging/alfpy_a_v5/alfpy/SOURCE.txt` records menggu-astro/alfpy revision `71b099c8de24f12181f073ce1849a7aa7af86006`. Check run-specific patches and revision before restoring. An ALF dependency check cannot verify the external source.

## Data and build policy

| Location | Rule |
|---|---|
| `/Volumes/astro2/project/manga_legacy` | Primary root. Check MANGA_LEGACY_DATA and mount identity. |
| `/Volumes/astro1/work/manga_legacy_backup` | Check MANGA_LEGACY_BACKUP. Some files live here exclusively under D032. Protect receipts. |
| `/Volumes/ZXYwork` | Read-only raw reference. The xiaoya and manga migration sources are retired. |
| `~/data/manga_legacy` | Protect local staging, timing runs, tools, environments and docs_html. |

Data validation is deferred. The earlier 42 tests used an isolated restore and synthetic inputs. The docs launcher expects `docs/_build/html`. The baseline has no explicit exclusion for this output. Use external build and preview locations for private tests. Agree on shared launch changes first.

## Recovery

On Yuzhe check `~/Research/recovery/manga-legacy-20261223` with `recovery.py check`. The C33 and C35 snapshots include local Git and uncommitted work. The C35 bundle alone requires its parent. Restore into empty private paths. On 23 December 2026, cloud cleanup removed .venv, alf_cluster/.venv, .pytest_cache, .ruff_cache and docs/_build. Those cloud copies were excluded from the local snapshots. The old Sphinx site had 33 historical pages and 15 download identifiers traced to Git paths. An independent ZIP was unverified. Dropbox showed a 30-day recovery window for that action. Do not reuse this past exception as approval for future cleanup.

Leave `.snakemake`, `.vendor` and `.claude/worktrees` untouched. Preserve deliberate cross-Mac records and output.
