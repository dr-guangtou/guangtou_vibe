# Version 2.0 · 23 December 2026

Keep the folder name, historical Dropbox paths and seven baseline rules. Give the receiving agent the whole folder. Extract the ZIP into an empty private location before replacing any existing copy.

- Start with `inspect.py`. Pass `--fsck` only for trusted, locally available Git roots. The JSON is a review aid, never a deletion list.
- Use Python 3.11+ for standard-library TOML and hashing. Use the Python version in each project profile for its external interpreter.
- Replace repeated one-time installers with `project.py KEY --ensure`. Existing paths are checked without repair. Use `verify.py KEY --strict` for trusted environments. Old custom sync commands may be refused. When using the scoped launcher for uv, include `run --locked --no-sync` and the appropriate groups.
- Use the project profiles for nested ALF, local SGA manifests and unlocked MockGal. New projects default to inspection until their setup is reviewed. The relocated Qingsong checklist supersedes Version 1’s pending-cleanup note.
- Use `recovery.py` to verify local recovery material. Record exact coverage and any exceptions. There is no automatic cloud deletion, Git reconciliation, scheduled task or global installation.
