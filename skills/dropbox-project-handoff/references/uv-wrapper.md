# The uv wrapper

[`scripts/uv_wrapper.zsh`](../scripts/uv_wrapper.zsh) is installed as `~/.local/shims/uv`, ahead of the real uv on PATH. It chooses where the environment and tool caches live, then starts the real uv with unchanged arguments. It is local to each Mac.

## What it does

| Situation | Result |
|---|---|
| `UV_PROJECT_ENVIRONMENT` already set | Left as it is, and no cache folders are set |
| Project outside `~/Dropbox` | Ordinary uv behavior |
| `.uv-venv` file in the project | The environment path on its first line that is not a comment |
| Project that still has `.venv` | Left as it is, until its owner asks for a migration |
| Any other project in `~/Dropbox/work/project/<key>` | `~/Development/venvs/<key>` |
| Project inside another project | A sibling, `<outer key>-<inner path with dashes>`, never inside the outer environment |
| Member of a uv workspace | The environment of the workspace root |
| Project elsewhere in Dropbox | `~/Development/venvs/dropbox/<path>` |

In the last four cases it also sends Ruff, pytest, Python bytecode and Cargo output to `~/Development/build/<key>`, unless the caller has set those variables. It does not redirect Sphinx, CMake or other tools; give them an output path.

## Install

First run `command -v uv`. If `~/.local/shims/uv` exists, compare it with the copy here and keep a backup before replacing it. The wrapper expects the real uv at `~/.local/bin/uv`; if uv is elsewhere, change the `real_uv` line in the installed copy.

```sh
mkdir -p "$HOME/.local/shims"
command cp "$KIT/scripts/uv_wrapper.zsh" "$HOME/.local/shims/uv"
chmod 755 "$HOME/.local/shims/uv"
```

Add this line near the end of both `~/.zprofile` and `~/.zshrc`, after anything else that changes PATH:

```sh
export PATH="$HOME/.local/shims:$PATH"
```

## Check

In a new terminal, `command -v uv` prints `~/.local/shims/uv` in full. Then, in a project that is already set up, `uv run --locked --no-sync python -c "import sys; print(sys.prefix)"` prints its folder under `~/Development/venvs`. Without `--no-sync` the command may install packages.

## Undo

Remove the two PATH lines and the file `~/.local/shims/uv`. Environments and projects are not affected. A later plain `uv sync` in a Dropbox project would then create `.venv` there again.
