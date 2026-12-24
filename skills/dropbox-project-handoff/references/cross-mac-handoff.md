# Switch Macs safely

Treat each synced checkout as one working tree, including its branch and index. Use one writer at a time. If two Macs must work concurrently on separate branches, use independent clones outside the shared path with separately approved Git transfer. Never switch the branch of one synced checkout underneath the other Mac.

## Sending Mac

Stop editors, notebooks, build jobs, detached runners and background writers. Record the full path, branch, HEAD, upstream, staged paths, untracked drafts, ignored research products, stashes, worktrees and dependency changes. Keep evidence private. Preserve a recovery snapshot first for high-risk transfers. Wait for Dropbox to settle without errors. Transfer commits through an approved Git remote or verified bundle. An incremental bundle needs the prerequisite objects.

## Receiving Mac

1. Confirm the writer stopped and check this Mac's local Dropbox root and ignore rules. Confirm the exact selected folder. Never create a missing checkout by hand.
2. Wait for content and Git objects to finish arriving. Compare the inventory, refs, HEAD, staged state and actual contents including untracked edits with the sender. Check Git integrity. Timestamps and raw index checksums can differ across Macs. Compare staged blob IDs, executable bits and file contents.
3. When the same base and unfinished changes match, continue without making a work-in-progress commit. Verify the local environment, imports, hooks, launchers and required volumes before work. Never transfer a virtual environment.
4. On disagreement, stop both writers and preserve each checkout independently, including link targets and external Git directories. Compare in private recovery copies. Check whether an apparently unique change already exists in another commit. Keep unpushed commits and staging intact. Never overlay one tree on another.
5. Report peer verification as pending until observed on that Mac. Test a new handoff with an approved harmless draft. Local verification on one machine cannot establish the other machine's state.
