# Cloud cleanup and recovery

## Classify before selecting

| Category | Examples | Required evidence |
|---|---|---|
| Disposable | pytest or Ruff cache | Confirm tool signatures, absence from the index and no handwritten or unique content |
| Rebuildable | virtual environments, Sphinx HTML | Prove the replacement works. Inspect unusual files, links, editable packages, historical pages and embedded downloads |
| Potentially valuable | .snakemake, .vendor, build outputs, old caches | Preserve. Investigate separately with the owner |
| Protected | Git metadata, worktrees, data, untracked edits, intentional outputs | Never automatically alter or remove |

A folder named `_build`, `build` or `cache` can hold drafts, notes or programs. List its contents, compare them with Git by content rather than by name, and search the code for the path. A script may need an ignored program at that exact place, or skip a step silently without it.

Treat Git ignore rules as hints. Verify exact paths and parents, including nested copies and contents on the web. Check each candidate with `git --no-optional-locks ls-files --stage -- "exact/path"`. Stop on tracked entries, unexpected content, unclear ownership or active jobs. Keep unrelated folders out of the selection.

## Preserve and test recovery

Stop writers. Record device, branch, HEAD, refs, worktrees, ongoing changes, data dependencies and each proposed deletion. Confirm sufficient free space and a private, unsynced volume. Check for mounts, special files and linked Git metadata. Do not take a recursive snapshot across mount points.

With approval, take a new local copy of a fully available standalone Git root. Use a fresh label once. The helper includes hidden and ignored files, copies links as links and compares source and destination file digests, modes and link targets. It refuses existing destinations. It does not copy external link targets, ACLs or Dropbox metadata. An interrupted copy is incomplete.

```sh
LABEL="$(date +%Y%m%d-%H%M%S)"
python3 -IB "$KIT/scripts/recovery.py" copy "$KEY" "$LABEL"
python3 -IB "$KIT/scripts/recovery.py" check-tree "$HOME/Research/recovery/$KEY/$LABEL"
```

For a historical folder with SHA256SUMS, run `python3 -IB "$KIT/scripts/recovery.py" check "$RECOVERY"`. This checks listed hashes only. Verify trusted manifest provenance, coverage and representative restores separately. A ZIP can lose interpreter links. A Git bundle omits working edits, untracked files and ignored data.

For excluded folders, get an independent copy from a device that has the bytes or an authenticated download outside Dropbox. Compare relative paths, sizes, SHA-256 values and link targets. Never run downloaded interpreters. Restore to an empty private location and verify sample files. Preserve linked worktrees independently. Never overlay the original.

**If coverage is incomplete**, stop before deletion. Report exactly what cannot be restored, the reconstruction evidence, observed Dropbox recovery options and remaining risk. Obtain explicit acceptance of that specific reduced guarantee. An earlier cleanup exception does not apply to a new project.

## Retire and verify

1. Distinguish a local selective-sync change from removal across devices. Confirm the owner authorized the exact effect and targets. Confirm replacement readiness or an agreed rebuild plan for each affected Mac.
2. Prefer ordinary recoverable Dropbox web deletion of inspected cloud copies. Verify the account, parent, exact rows, selection count and prompt. Never delete by wildcard, permanently delete, empty Trash or disable broad ignore rules. If a download or deletion stalls, check authoritative status before retrying.
3. Verify a fresh cloud listing and surviving neighbors, check local sync and Git, run the authorized checks again, then record peer status. Do not infer success from local absence. Removing an already synced file locally also removes it online, even under an ignore rule (observed on 24 December 2026 with Dropbox 284.3.5285). The local history in `~/.dropbox/instance1/sync_history.db` held only about 100 events, so a missing entry proves nothing. Use the website. Record the recovery window actually shown for this action.
4. On unexpected propagation, stop writers and pause sync, preserve both sides and compare privately. Investigate Dropbox restoration to the original path for collisions before using it. Retain independent recovery material until released by the owner.
