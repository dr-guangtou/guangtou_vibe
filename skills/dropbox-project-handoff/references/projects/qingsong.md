# Qingsong · must/qingsong

Use only `~/Dropbox/work/project/must/qingsong`. Leave `vibe/qingsong` excluded. Respect the public project boundary. Use fictional DEMO fixtures only. Never load real vaults, requirements or secrets. Read the current AGENTS.md, CLAUDE.md, docs/SPEC.md, docs/lessons.md and docs/TODO.md. Protect generated documentation required by project tests.

## Receiving Mac checklist

1. Confirm the active Dropbox root, baseline rules, writer and source availability. Compare HEAD, staged and untracked edits, refs and ignored products to the sending Mac. Check for existing checkout environments before installing anything.
2. Use Python 3.13 and the locked dev group. Keep the environment under `~/Development/venvs/must/qingsong`. Verify the editable package comes from `src/qingsong/__init__.py` under the active checkout.
3. With setup authorization and after the read-only review, use the following commands. Drop `--offline` for a new Mac only if downloads are approved. An existing stale interpreter requires review.
4. Run the isolated test only on a trusted, clean checkout with the expected source layout. It copies tracked files to a private temporary folder, sets a temporary HOME, disables third-party pytest plugin discovery and checks source state before and after.

```sh
KIT="$HOME/Downloads/dropbox-project-handoff"
KEY=must/qingsong
python3 -IB "$KIT/scripts/project.py" "$KEY" --ensure --offline
python3 -IB "$KIT/scripts/verify.py" "$KEY" --strict
python3 -IB "$KIT/scripts/project.py" "$KEY" --run python3 -IB "$KIT/scripts/qingsong_test.py"
```

For a CLI check use `python3 -IB "$KIT/scripts/project.py" "$KEY" --run uv run --locked --no-sync qingsong --help`. Select the external interpreter for IDEs and notebooks. Leave the shared settings unchanged.

## Yuzhe recovery record

The pilot at `c16f605d2a` had 134 tracked files, Python 3.13.18, 37 installed packages and 199 passing isolated tests. The pilot cloud cleanup is complete. Do not repeat it based on the older pending-cleanup note. The receiving Mac must establish its own results.

The recovery ZIP, inventory and eight-directory plan are under `~/Research/recovery/Yuzhe-recovery-20261222/must-qingsong` on Yuzhe. Check them using `python3 -IB "$KIT/scripts/recovery.py" check-qingsong "$HOME/Research/recovery/Yuzhe-recovery-20261222/must-qingsong"`. The inventory covers 3,154 files. Dropbox represented interpreter links as empty entries. Never run the archived environment or restore it into the checkout.
