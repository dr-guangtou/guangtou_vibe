"""Read names, selected configuration and optional Git metadata. Never execute project code."""

import os
import sys

if __name__ == "__main__":
    here = os.path.dirname(os.path.realpath(__file__))
    if here in sys.path:
        sys.path.remove(here)
    sys.path.append(here)
import argparse
import json
import platform
import re
from pathlib import Path

from handoff import HOME, Project, cli, git, local_sources, online, require

OUTPUT = {
    ".venv",
    ".uv-cache",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "node_modules",
    ".snakemake",
    ".vendor",
    ".worktrees",
    "worktrees",
    "_build",
    "dist",
    "build",
    ".tox",
    ".nox",
}
CONFIG = {
    ".py",
    ".sh",
    ".zsh",
    ".toml",
    ".yaml",
    ".yml",
    ".json",
    ".ini",
    ".cfg",
    ".ipynb",
    ".code-workspace",
}
CHECK = re.compile(
    r"(/Volumes/[\w.-]+|/Users/[^/\s]+/(?:Dropbox|Library/CloudStorage|data|code|Development)|"
    r"\.venv\b|uv\s+(?:run|sync)\b|UV_PROJECT_ENVIRONMENT|docs/_build|\b[A-Z][A-Z0-9_]+_(?:ROOT|DATA|BACKUP|DIR)\b)"
)


def inventory(p):
    result = p.summary()
    result.update(
        host=platform.node(),
        machine=platform.machine(),
        system=platform.system(),
        legacy_copy=(
            HOME / "Library/CloudStorage/Dropbox/work/project" / p.key
        ).is_dir(),
    )
    root = p.repo
    groups = {
        k: []
        for k in (
            "manifests",
            "review_paths",
            "links",
            "offline",
            "git_roots",
            "local_sources",
            "omitted",
        )
    }
    hits = {}

    def fail(e):
        raise e

    for folder, ds, fs in os.walk(root, onerror=fail, followlinks=False):
        here = Path(folder)
        ds.sort()
        for name in sorted(ds + fs):
            f = here / name
            rel = str(f.relative_to(root))
            skip = True
            if f.is_symlink():
                groups["links"].append(rel)
            elif online(f):
                groups["offline"].append(rel)
            elif name == ".git":
                groups["git_roots"].append(rel)
            elif name in OUTPUT:
                groups["review_paths"].append(rel)
            elif name in ds:
                skip = False
            elif f.is_file():
                if name in (
                    "pyproject.toml",
                    "uv.lock",
                    "requirements.txt",
                    "environment.yml",
                    "package.json",
                    ".gitmodules",
                    "Cargo.toml",
                    "AGENTS.md",
                    "CLAUDE.md",
                    "pyvenv.cfg",
                ):
                    groups["manifests"].append(rel)
                if name == "pyproject.toml":
                    try:
                        for package, path in local_sources(here):
                            groups["local_sources"].append(
                                dict(
                                    file=rel,
                                    package=package,
                                    path=str(path),
                                    exists=path.exists(),
                                )
                            )
                    except ValueError:
                        groups["omitted"].append(rel)
                if f.suffix in CONFIG:
                    if f.stat().st_size > 512000:
                        groups["omitted"].append(rel)
                        continue
                    for no, line in enumerate(
                        f.read_text(errors="replace").splitlines(), 1
                    ):
                        for match in CHECK.finditer(line):
                            token = match.group()
                            found = hits.setdefault(token, dict(count=0, examples=[]))
                            found["count"] += 1
                            if len(found["examples"]) < 4:
                                found["examples"].append(f"{rel}#{no}")
            if skip and name in ds:
                ds.remove(name)
    result.update(groups, signals=hits)
    result["volumes"] = {
        key: os.path.ismount(key) for key in hits if key.startswith("/Volumes/")
    }
    result["hooks"] = []
    hooks = root / ".git/hooks"
    if (
        (root / ".git").is_dir()
        and not (root / ".git").is_symlink()
        and not online(root / ".git")
        and hooks.is_dir()
        and hooks.resolve() == hooks
        and not online(hooks)
    ):
        for hook in sorted(hooks.iterdir()):
            if (
                hook.name.endswith(".sample")
                or hook.is_symlink()
                or not hook.is_file()
                or online(hook)
            ):
                continue
            result["hooks"].append(
                dict(
                    name=hook.name, checkout_venv=b".venv/" in hook.read_bytes()[:65536]
                )
            )
    result["environment_state"] = "absent"
    if p.venv.exists():
        result["environment_state"] = (
            "unverified"
            if (p.venv / "pyvenv.cfg").is_file() and (p.venv / "bin/python").is_file()
            else "incomplete"
        )
    return result


def git_state(root, full=False):
    require(
        (root / ".git").is_dir() and not (root / ".git").is_symlink(),
        "Inspect linked or nested Git metadata separately",
    )
    require(
        Path(git(root, "rev-parse", "--show-toplevel").strip()).resolve() == root,
        "Different Git root",
    )
    files = git(root, "ls-files", "--stage", "-z").split("\0")[:-1]
    worktrees = git(root, "worktree", "list", "--porcelain")
    state = dict(
        head=git(root, "rev-parse", "HEAD").strip(),
        changes=git(root, "status", "--porcelain=v1", "--branch", "-uall").splitlines(),
        local_refs=git(
            root,
            "for-each-ref",
            "--format=%(refname:short) %(objectname:short) %(upstream:track)",
            "refs/heads",
        ).splitlines(),
        commits_without_remote_ref=git(
            root, "rev-list", "--count", "--branches", "--not", "--remotes"
        ).strip(),
        stashes=git(root, "stash", "list", "--format=%h").splitlines(),
        worktrees=worktrees.splitlines(),
        missing_worktrees=[
            l[9:]
            for l in worktrees.splitlines()
            if l.startswith("worktree ") and not Path(l[9:]).exists()
        ],
        submodules=[x.split("\t", 1)[1] for x in files if x.startswith("160000 ")],
        index_entries=len(files),
        tracked_in_review_paths=[
            x.split("\t", 1)[1]
            for x in files
            if set(Path(x.split("\t", 1)[1]).parts) & OUTPUT
        ],
        ignored=git(
            root,
            "ls-files",
            "--others",
            "--ignored",
            "--exclude-standard",
            "--directory",
            "-z",
        ).split("\0")[:-1],
    )
    if full:
        git(root, "fsck", "--full", "--no-dangling")
        state["fsck"] = "passed"
    return state


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("key")
    a.add_argument(
        "--git", action="store_true", help="Trusted and already available offline only"
    )
    a.add_argument(
        "--fsck", action="store_true", help="Also check local Git object integrity"
    )
    x = a.parse_args()
    p = Project(x.key)
    report = inventory(p)
    if x.git or x.fsck:
        if report["offline"]:
            print(json.dumps(report, indent=2))
            raise ValueError("Online-only items detected. Git checks skipped")
        report["git"] = git_state(p.repo, x.fsck)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    cli(main)
