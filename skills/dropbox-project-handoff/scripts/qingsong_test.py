#!/usr/bin/env python3
"""Test a clean must/qingsong checkout in a temporary copy using its external uv environment."""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def require(value, message):
    if not value:
        raise SystemExit(message)


def run_tests(repo, python):
    require(
        (repo / "src/qingsong/__init__.py").is_file() and (repo / "tests").is_dir(),
        "Unexpected MUST qingsong layout. Inspect this revision first.",
    )
    require(
        (repo / ".git").is_dir() and not (repo / ".git").is_symlink(),
        "Review linked Git metadata before testing.",
    )

    def git(*args):
        return subprocess.check_output(
            [
                "git",
                "--no-optional-locks",
                "-c",
                "core.fsmonitor=false",
                "-C",
                str(repo),
                *args,
            ]
        )

    require(
        Path(os.fsdecode(git("rev-parse", "--show-toplevel").strip())).resolve()
        == repo,
        "Wrong Git root.",
    )
    baseline = git("rev-parse", "HEAD")
    require(
        not git("status", "--porcelain", "--untracked-files=normal"),
        "Preserve changes and choose an isolated revision before testing.",
    )
    names = [Path(os.fsdecode(s)) for s in git("ls-files", "-z").split(b"\0") if s]
    require(
        all(
            not p.is_absolute()
            and ".." not in p.parts
            and (repo / p).resolve() == repo / p
            and (repo / p).is_file()
            for p in names
        ),
        "Review missing files, links or submodules before testing.",
    )
    require(any(p.match("tests/test_*.py") for p in names), "No tracked tests found.")
    require(
        python.is_file() and (python.parent.parent / "pyvenv.cfg").is_file(),
        "Build the external uv environment before testing.",
    )
    smoke = """
from pathlib import Path
import sys
import qingsong
import pint, pytest, markdown_it
if Path(sys.prefix) != Path(sys.argv[1]):
    raise SystemExit('Wrong environment')
if Path(qingsong.__file__).resolve() != Path(sys.argv[2])/'src/qingsong/__init__.py':
    raise SystemExit('Wrong editable project')
print('Checked external environment', sys.prefix, sys.version.split()[0], qingsong.__version__, flush=True)
"""
    subprocess.run(
        [str(python), "-I", "-B", "-c", smoke, str(python.parent.parent), str(repo)],
        cwd=repo,
        check=True,
    )
    with tempfile.TemporaryDirectory(prefix="must-qingsong-", dir="/tmp") as tmp:
        base = Path(tmp).resolve()
        work = base / "source"
        home = base / "home"
        home.mkdir()
        for p in names:
            (work / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(repo / p, work / p)
        env = os.environ.copy()
        for k in list(env):
            if k.startswith(("GIT_", "QINGSONG_", "PYTEST_")) or k in (
                "PYTHONHOME",
                "PYTHONPYCACHEPREFIX",
            ):
                env.pop(k)
        env.update(
            HOME=str(home),
            PYTHONPATH=str(work / "src"),
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONNOUSERSITE="1",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            TMPDIR=str(base),
            PATH=str(python.parent) + os.pathsep + env.get("PATH", ""),
            VIRTUAL_ENV=str(python.parent.parent),
        )
        check = (
            "import pathlib,sys,qingsong; "
            "sys.exit('Unexpected source') if pathlib.Path.cwd() not in pathlib.Path(qingsong.__file__).resolve().parents else None; "
            "print(sys.prefix, qingsong.__file__)"
        )
        subprocess.run([str(python), "-B", "-c", check], cwd=work, env=env, check=True)
        result = subprocess.run(
            [
                str(python),
                "-B",
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "tests",
            ],
            cwd=work,
            env=env,
        )
    require(
        baseline == git("rev-parse", "HEAD") and not git("status", "--porcelain"),
        "Source changed during testing. Recheck before further action.",
    )
    require(
        result.returncode == 0,
        "The suite did not pass. Review the output before cleanup.",
    )
    print("Passed isolated MUST qingsong suite at", baseline.decode().strip())


if __name__ == "__main__":
    try:
        repo = Path.cwd().resolve()
        dest = Path.home().resolve() / "Development/venvs/must/qingsong"
        require(
            repo == (Path.home() / "Dropbox/work/project/must/qingsong").resolve()
            and os.environ.get("UV_PROJECT_ENVIRONMENT") == str(dest)
            and dest.resolve() == dest,
            "Use project.py must/qingsong --run python3 with this script's absolute path.",
        )
        run_tests(repo, dest / "bin/python")
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit("Stopped. " + str(exc))
