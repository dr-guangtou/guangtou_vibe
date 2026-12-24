# New Mac checklist

Do these once per Mac, before running or building anything in a synced project. Steps 2 to 4 change this Mac's settings, so obtain authorization first. Nothing here changes a project or Dropbox content.

1. **Dropbox.** Confirm the account, that the folder is `~/Dropbox`, that syncing has finished, and that the project is available offline. Stop work on the other Mac.
2. **Ignore rules.** `~/Dropbox/rules.dropboxignore` does not sync. If it is absent, create it from [the baseline](rules.dropboxignore.txt). If it exists, add only the missing lines. Add the project lines from each profile you will use. Rules act on new files only, so do this before the first build. Test with a harmless marker as in [storage policy](storage-policy.md).
3. **Tools.** Install uv, the Xcode command line tools (`xcode-select --install`) and the Python version of the profile (`uv python install 3.12`). Helpers need Python 3.11 or newer.
4. **uv wrapper.** Install and check it as in [the uv wrapper](uv-wrapper.md).
5. **Agent instructions.** `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` do not sync. Copy the section "Projects inside Dropbox" from the first Mac.
6. **Project.** Print the paths, inspect, then build the environment. `missing_rules` must be empty and `checkout_environment` must be false.

   ```sh
   python3 -IB "$KIT/scripts/project.py" "$KEY"
   python3 -IB "$KIT/scripts/inspect.py" "$KEY"
   python3 -IB "$KIT/scripts/project.py" "$KEY" --ensure
   ```

   `--ensure` works only for reviewed profiles and uses a Python that is already installed. For another project, review it first, then run `uv sync --locked` with the groups it needs.
7. **Git hooks.** `.git/hooks` is synced. A pre-commit hook names the full path of the environment on the Mac that installed it. With the same user name and layout that path is valid here as soon as step 6 is done. With another user name, do not reinstall the hook, because that would break it on the other Mac; put `pre-commit` on PATH, which the hook uses as a fallback.
8. **Verify.** Run the project's tests. Check on the Dropbox website that no environment or build folder has appeared. Record the result in a [report](../templates/migration-report.md).
