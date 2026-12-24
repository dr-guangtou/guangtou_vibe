#!/usr/bin/env python3
"""Check private recovery archives or make a fresh, local, verified tree copy."""

import os
import sys

here = os.path.dirname(os.path.realpath(__file__))
if here in sys.path:
    sys.path.remove(here)
sys.path.append(here)
import argparse
import hashlib
import json
import re
import shutil
import stat
import zipfile
from pathlib import Path

from handoff import HOME, Project, cli, digest, direct, online, regular, require


def verify_list(folder):
    seen = set()
    for line in regular(folder / "SHA256SUMS").read_text().splitlines():
        m = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", line)
        require(m, "Invalid checksum line")
        expected, name = m.groups()
        path = folder / name
        require(
            not Path(name).is_absolute()
            and ".." not in Path(name).parts
            and path not in seen,
            name,
        )
        require(digest(path) == expected.lower(), "Checksum failure: " + name)
        seen.add(path)
    require(seen, "Empty checksum file")
    print(
        "Verified",
        len(seen),
        "listed checksums. Unlisted files are outside this check.",
    )


def check_zip(folder):
    expected = json.loads(regular(folder / "q-inventory.json").read_text())
    actual = {}
    with zipfile.ZipFile(regular(folder / "qingsong.zip")) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            name = item.filename.removeprefix("qingsong/")
            require(
                item.filename.startswith("qingsong/")
                and ".." not in Path(name).parts
                and not name.startswith("/")
                and name not in actual,
                "Unexpected ZIP member",
            )
            with archive.open(item) as f:
                actual[name] = [
                    item.file_size,
                    hashlib.file_digest(f, "sha256").hexdigest(),
                ]
    require(actual and actual == expected, "ZIP inventory mismatch")
    print(
        "Verified",
        len(actual),
        "qingsong ZIP entries. Interpreter links are not recoverable from this ZIP.",
    )


def inventory(root):
    result = {}

    def fail(e):
        raise e

    for folder, ds, fs in os.walk(root, followlinks=False, onerror=fail):
        for name in ds + fs:
            f = Path(folder) / name
            require(not online(f), "Online-only entry: " + str(f))
            mode = f.lstat().st_mode
            if stat.S_ISLNK(mode):
                value = ["link", os.readlink(f)]
            elif stat.S_ISDIR(mode):
                value = ["dir", stat.S_IMODE(mode)]
            elif stat.S_ISREG(mode):
                value = ["file", stat.S_IMODE(mode), f.stat().st_size, digest(f)]
            else:
                raise ValueError("Special entry: " + str(f))
            result[str(f.relative_to(root))] = value
    return result


def preserve(p, label):
    require(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", label),
        "Choose a simple fresh label",
    )
    require(
        (p.repo / ".git").is_dir() and not (p.repo / ".git").is_symlink(),
        "Linked Git metadata needs separate review",
    )
    dest = HOME / "Research/recovery" / p.key / label
    p.outside(dest)
    require(not os.path.lexists(dest), "Occupied recovery path")
    require(not (p.repo / ".git/index.lock").exists(), "Git operation in progress")
    initial = inventory(p.repo)
    require(
        not any(n.endswith(".lock") and n.startswith(".git/") for n in initial),
        "Inspect Git lock files",
    )
    dest.mkdir(parents=True, mode=0o700)
    print("Unverified until complete:", dest, flush=True)
    tree = dest / "tree"
    shutil.copytree(p.repo, tree, symlinks=True, copy_function=shutil.copy)
    require(
        initial == inventory(tree) == inventory(p.repo),
        "Source changed or copy incomplete. Preserve both",
    )
    with (dest / "inventory.json").open("x") as f:
        json.dump(initial, f, sort_keys=True)
    print("Verified local content and link targets:", len(initial), dest)
    print(
        "No guarantee for excluded cloud entries, external targets, metadata or linked worktrees."
    )


def main():
    os.umask(0o077)
    a = argparse.ArgumentParser(description=__doc__)
    sub = a.add_subparsers(dest="action", required=True)
    for action in ("check", "check-tree", "check-qingsong"):
        sub.add_parser(action).add_argument("folder", type=Path)
    make = sub.add_parser("copy")
    make.add_argument("key")
    make.add_argument("label")
    x = a.parse_args()
    if x.action == "copy":
        return preserve(Project(x.key), x.label)
    folder = direct(x.folder.expanduser().absolute())
    require(
        folder.is_dir() and not online(folder), "Select an available recovery folder"
    )
    if x.action == "check":
        return verify_list(folder)
    if x.action == "check-qingsong":
        return check_zip(folder)
    expected = json.loads(regular(folder / "inventory.json").read_text())
    tree = direct(folder / "tree")
    require(
        tree.is_dir() and not online(tree) and expected and inventory(tree) == expected,
        "Tree mismatch",
    )
    print("Verified", len(expected), "local entries against stored inventory.")


if __name__ == "__main__":
    cli(main)
