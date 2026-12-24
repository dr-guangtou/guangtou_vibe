"""Shared path and subprocess guards. Standard library only, Python 3.11+."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit("Use a local Python 3.11 or newer for the helpers.")
import tomllib

KIT = Path(__file__).resolve().parents[1]
HOME = Path.home().resolve()
SGA = "otters/sga_isoster"
ALF = "otters/manga_legacy/alf_cluster"
# Import contract, relative path under work/project, interpreter and uv group flags.
PROFILES = {
    "must/qingsong": (
        "qingsong",
        "must/qingsong/src/qingsong/__init__.py",
        "3.13",
        ["--group", "dev"],
    ),
    "otters/isoster": (
        "isoster",
        "otters/isoster/isoster/__init__.py",
        "3.12",
        ["--extra", "dev", "--extra", "docs"],
    ),
    SGA: ("isoster", "otters/isoster/isoster/__init__.py", "3.12", []),
    "otters/manga_legacy": (
        "manga_legacy",
        "otters/manga_legacy/src/manga_legacy/__init__.py",
        "3.12",
        [],
    ),
    ALF: (None, None, "3.12", []),
}


def require(ok, why):
    if not ok:
        raise ValueError(str(why))


def cli(main):
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as e:
        sys.exit("STOP: " + str(e))


def direct(p):
    require(
        p.is_absolute() and p.resolve() == p and not p.is_symlink(),
        f"Redirected path: {p}",
    )
    return p


def online(p):
    return bool(getattr(p.lstat(), "st_flags", 0) & 0x40000000)


def regular(p):
    require(direct(p).is_file() and not online(p), f"Missing or online-only file: {p}")
    return p


def digest(p):
    with regular(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(path):
    return tomllib.loads(regular(path).read_text(encoding="utf-8"))


def clean_env():
    return {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("UV_", "GIT_", "PYTHON", "PYTEST_"))
        and k
        not in (
            "VIRTUAL_ENV",
            "CONDA_PREFIX",
            "CONDA_DEFAULT_ENV",
            "VIRTUAL_ENV_PROMPT",
            "MANGA_LEGACY_DATA",
            "MANGA_LEGACY_BACKUP",
            "SGA_ISOSTER_ROOT",
        )
    }


def git(p, *args):
    env = dict(
        clean_env(),
        GIT_OPTIONAL_LOCKS="0",
        GIT_NO_LAZY_FETCH="1",
        GIT_TERMINAL_PROMPT="0",
    )
    return subprocess.check_output(
        [
            "git",
            "--no-optional-locks",
            "-c",
            "core.fsmonitor=false",
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "core.untrackedCache=false",
            "-C",
            str(p),
            *args,
        ],
        env=env,
        timeout=180,
    ).decode(errors="surrogateescape")


def local_sources(p):
    sources = (
        manifest(p / "pyproject.toml").get("tool", {}).get("uv", {}).get("sources", {})
    )
    for name, val in sources.items():
        for item in val if isinstance(val, list) else [val]:
            if isinstance(item, dict) and "path" in item:
                yield name, (p / item["path"]).resolve()


class Project:
    def __init__(self, key):
        require(
            all(
                x and x not in (".", "..") and not x.startswith("-")
                for x in key.split("/")
            )
            and not any(ord(c) < 32 or c == "\\" for c in key),
            "Provide the exact group/project key",
        )
        require(
            not (key.casefold() + "/").startswith("vibe/qingsong/"), "Retired project"
        )
        require(
            not any(
                os.getenv(k) for k in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")
            ),
            "Unset Git overrides",
        )
        raw = json.loads(regular(HOME / ".dropbox/info.json").read_text())["personal"][
            "path"
        ]
        require(Path(raw).is_absolute(), "Missing active Dropbox account")
        self.root = Path(raw).resolve(strict=True)
        require(
            self.root == (HOME / "Dropbox").resolve(strict=True) and self.root != HOME,
            "Dropbox root mismatch",
        )
        self.key = key
        require("/" in key, "Choose a project under a group. Do not scan a group root")
        self.base = self.root / "work/project"
        self.repo = direct(self.base / key)
        require(
            self.repo.is_dir() and not online(self.repo),
            "Select this project and confirm availability first",
        )
        # Reject case-only aliases on case-insensitive volumes.
        cur = self.base
        for part in key.split("/"):
            require(part in os.listdir(cur), "Use the exact folder spelling: " + part)
            cur = cur / part
        self.build = HOME / "Development/build" / key
        self.venv = HOME / "Development/venvs" / key
        if key == ALF:
            # Independent project. Never nest its venv in the main interpreter directory.
            self.venv = HOME / "Development/venvs/otters/manga_legacy-alf_cluster"
            self.build = HOME / "Development/build/otters/manga_legacy-alf_cluster"
        self.runroot = self.build / "sga_isoster" if key == SGA else self.repo
        for parent in self.venv.parents:
            if parent == HOME:
                break
            require(
                not os.path.lexists(parent / "pyvenv.cfg"),
                "Refuse a nested environment",
            )
        self.cache = HOME / ".cache/uv"
        for d in (self.build, self.venv, self.cache):
            self.outside(d)
        self.rules = self.root / "rules.dropboxignore"
        direct(self.rules)
        current = (
            regular(self.rules).read_text().splitlines() if self.rules.exists() else []
        )
        expected = (KIT / "references/rules.dropboxignore.txt").read_text().splitlines()
        self.missing = [x for x in expected if x.startswith("/") and x not in current]
        self.extra = [
            x
            for x in current
            if x.strip() and not x.startswith("#") and x not in expected
        ]

    def outside(self, p):
        direct(p)
        require(
            self.root != p
            and self.root not in p.parents
            and p not in self.root.parents
            and (not os.path.lexists(p) or p.is_dir()),
            f"Unsafe external directory: {p}",
        )

    def summary(self):
        return dict(
            key=self.key,
            source=str(self.repo),
            manifest_root=str(self.runroot),
            environment=str(self.venv),
            build=str(self.build),
            missing_rules=self.missing,
            additional_rule_count=len(self.extra),
            checkout_environment=os.path.lexists(self.repo / ".venv"),
        )

    def locked(self):
        require(not self.missing, "Missing baseline rules. Review them locally")
        require(
            not any(s.lstrip().startswith("!") for s in self.extra),
            "Review negated rules before running",
        )
        require(
            not os.path.lexists(self.repo / ".venv"),
            "Inspect the existing checkout .venv first",
        )
        for d in {self.repo, self.runroot}:
            direct(d)
            regular(d / "pyproject.toml")
            regular(d / "uv.lock")
        if self.key in PROFILES:
            parent = self.repo.parent if self.key == ALF else self.repo
            require(
                (parent / ".git").is_dir() and not (parent / ".git").is_symlink(),
                "Review linked or missing Git root",
            )
            require(
                not os.path.lexists(parent / ".git/index.lock"),
                "Git index lock present",
            )
            require(
                not (parent / ".git/commondir").exists(), "Review linked Git metadata"
            )
        expected = {
            "must/qingsong": "qingsong",
            "otters/isoster": "isoster",
            SGA: "sga-isoster",
            "otters/manga_legacy": "manga-legacy",
            ALF: "manga_legacy_alfpy",
        }.get(self.key)
        for d in {self.repo, self.runroot}:
            doc = manifest(d / "pyproject.toml")
            require(
                not expected or doc["project"]["name"] == expected,
                "Project identity mismatch",
            )
            require(
                "workspace" not in doc.get("tool", {}).get("uv", {}),
                "Review workspace membership manually",
            )
        if self.key == "must/qingsong":
            require((self.repo / "tests").is_dir(), "Missing qingsong tests")
        if self.key in PROFILES and PROFILES[self.key][1]:
            regular(self.base / PROFILES[self.key][1])
        if self.key == SGA:
            stub = direct(self.build / "isoster")
            require(
                list(local_sources(self.runroot)) == [("isoster", stub)],
                "Check SGA local manifest paths",
            )
            require(
                (stub / "isoster").resolve(strict=True)
                == self.base / "otters/isoster/isoster",
                "Wrong SGA source link",
            )
            live = self.base / "otters/isoster"
            require(
                digest(stub / "pyproject.toml") == digest(live / "pyproject.toml"),
                "Stale sibling metadata",
            )
            a = manifest(self.repo / "pyproject.toml")
            a["tool"]["uv"]["sources"]["isoster"]["path"] = "../isoster"
            require(
                a == manifest(self.runroot / "pyproject.toml"),
                "Shared and local SGA metadata diverged",
            )
            lock = manifest(self.repo / "uv.lock")
            old = manifest(self.repo / "pyproject.toml")["tool"]["uv"]["sources"][
                "isoster"
            ]["path"]
            for item in lock["package"]:
                if item["name"] == "isoster":
                    item["version"] = manifest(live / "pyproject.toml")["project"][
                        "version"
                    ]

            def adjust(x):
                if isinstance(x, list):
                    return [adjust(v) for v in x]
                if isinstance(x, dict):
                    return {k: adjust(v) for k, v in x.items()}
                return "../isoster" if x == old else x

            require(
                adjust(lock) == manifest(self.runroot / "uv.lock"),
                "Review the SGA lock delta",
            )
        else:
            require(
                not list(local_sources(self.repo)),
                "Unreviewed local dependency. Prepare a project-specific plan",
            )

    def environment(self, scratch=None):
        out = self.build if scratch is None else scratch
        env = clean_env()
        paths = dict(
            UV_PROJECT_ENVIRONMENT=self.venv,
            UV_CACHE_DIR=self.cache if scratch is None else out / "uv",
            PYTHONPYCACHEPREFIX=out / "pycache",
            NUMBA_CACHE_DIR=out / "numba",
            RUFF_CACHE_DIR=out / "ruff",
            MPLCONFIGDIR=out / "mpl",
            CARGO_TARGET_DIR=out / "cargo",
            XDG_CACHE_HOME=out / "cache",
        )
        for d in paths.values():
            self.outside(d)
        env.update({k: str(v) for k, v in paths.items()})
        env.update(PYTHONDONTWRITEBYTECODE="1", UV_PYTHON_DOWNLOADS="never")
        if scratch is not None:
            env.update(
                HOME=str(scratch),
                TMPDIR=str(scratch),
                UV_OFFLINE="1",
                MANGA_LEGACY_DATA=str(out / "no-data"),
                MANGA_LEGACY_BACKUP=str(out / "no-backup"),
                SGA_ISOSTER_ROOT=str(out / "no-sga"),
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                MKL_NUM_THREADS="1",
                VECLIB_MAXIMUM_THREADS="1",
            )
        else:
            for k in ("MANGA_LEGACY_DATA", "MANGA_LEGACY_BACKUP", "SGA_ISOSTER_ROOT"):
                if k in os.environ:
                    env[k] = os.environ[k]
        return env


def uv_path():
    command = shutil.which("uv")
    require(command and Path(command).is_absolute(), "Install or locate uv first")
    return command
