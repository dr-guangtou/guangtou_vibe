# Isoster, SGA and MockGal

Use the exact keys below. Inspect all three independently when an operation spans them. Read each AGENTS.md and CLAUDE.md. Confirm the active root and `/Volumes/galaxy` before data work. Keep intentional synced results, frozen code, campaign boundaries, history, stashes and worktree metadata. Make no automatic branch changes.

## otters/isoster

Use Python 3.12, extras dev and docs and the unmodified lock. Verify the live import under `isoster/__init__.py`. Use `project.py otters/isoster --ensure` only after review. Verify with `verify.py otters/isoster --strict`. Apply the `python3 -IB "$KIT/scripts/..."` convention from SKILL.md.

Yuzhe had `maintenance/stage4-external-python` at `6609131d9e` with two stashes. Preserve interrupted work in historical worktrees. The launcher `benchmarks/timing/launch_stage4_session_b.sh` on that branch uses external Python. Older versions expect checkout .venv. Do not recreate it. The frozen Stage 4 software check imported 1.7.0 and reproduced the plan. Timing was refused on Mac17,15 with 36 logical CPUs because the protocol requires Mac13,2 with 20. Read the hardware decision even on a zero exit. Do not launch a timing campaign or weaken the protocol.

Keep AutoProf isolated. General and Stage 4 interpreters use `~/.venvs/autoprof_venv` and `~/.venvs/isoster_autoprof_py310`, respectively. Do not substitute SGA dependencies. Preserve historical cache locations in old records. The earlier benchmark cleanup archived the Stage 2 material on galaxy at `/Volumes/galaxy/isophote/isoster/benchmarks/stage2_20260824-26`. Check its SHA256SUMS, README.txt and session_work_index.json before restoring. Preserve the frozen recovery summary for 9,900 profiles. Use fresh per-run scratch and durable approved locations for future results.

## otters/sga_isoster

At `9b4237c451` the shared uv.lock was modified, the scheduled tasks lock was untracked and `.worktrees/cross-tool-comparison` was linked. Preserve all three. The shared isoster path resolved to `/Dropbox/…` on Yuzhe and its lock referred to 1.6.0. Never repair the shared manifests without separate approval. Avoid bare uv in this checkout.

For a receiving Mac, inspect the manifests anew. Only for the same approved workaround, build this machine-local layout under `~/Development/build/otters/sga_isoster`.

1. Copy the SGA pyproject.toml and the actual working uv.lock, preserving edits, to its child `sga_isoster/`. Keep the originals intact.
2. Create a sibling `isoster/` with the live isoster manifest, README, LICENSE and required build metadata. Inside this sibling create a local directory link named `isoster` to this Mac’s live `~/Dropbox/work/project/otters/isoster/isoster`. Keep all local metadata while the environment is in use.
3. In the local SGA copies only, set the dependency path and both lock references to `../isoster` and the dependency version to the verified live version, historically 1.7.0. Verify all other values are unchanged. Stop on divergence.
4. With authorization, use `project.py otters/sga_isoster --ensure`. It targets the local manifests. Use `verify.py otters/sga_isoster --strict` for 3.12 and the live isoster import. For a trusted command use `project.py otters/sga_isoster --run python ...`. This preserves the shared project as the working directory. Do not invoke uv from a nested shell.

Check `SGA_ISOSTER_ROOT` and `/Volumes/galaxy/isophote/sga2020` before data work. Preserve data/demo, data/sga2020_short.fits, output/campaign and the selected Dropbox results.

## otters/isophote_test

Use this actual name for MockGal. At `cc606e2121` it had no root uv lock. Inspect only. Never manufacture a lock, run automatic setup, or assume a dedicated environment. Preserve .scratch, the zero-byte file 75, output, real_galaxy, nested libprofit and the detached worktree record pointing to an absent temporary folder. Earlier isolated tests used isoster development dependencies. GALFIT and libprofit remain independent checks. Use one worker and a new path for any separately authorized simulation.

## Recovery and scope

On Yuzhe check `~/Research/recovery/Yuzhe-recovery-20261222/isoster-family-20261222/SHA256SUMS` with `recovery.py check` on its containing folder. The live and retired isoster snapshots are independent. Restore only into empty private paths. On 23 December 2026, 44 active isoster environment/cache folders were removed from Dropbox. Preserve historical worktrees and their environments. SGA's top-level environment and pytest/Ruff caches, and MockGal's bytecode and pytest/Ruff caches were excluded locally. That does not establish their cloud deletion.
