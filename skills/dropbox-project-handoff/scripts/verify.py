#!/usr/bin/env python3
"""Probe a trusted external environment without syncing or launching a workflow."""

import os
import sys

here = os.path.dirname(os.path.realpath(__file__))
if here in sys.path:
    sys.path.remove(here)
sys.path.append(here)
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from handoff import (
    ALF,
    HOME,
    PROFILES,
    Project,
    cli,
    direct,
    manifest,
    regular,
    require,
    uv_path,
)

PROBE = """
import sys, json, importlib, importlib.metadata as md, pathlib
prefix,version,module,location=sys.argv[1:]
if pathlib.Path(sys.prefix)!=pathlib.Path(prefix) or f"{sys.version_info.major}.{sys.version_info.minor}"!=version:
    sys.exit("Wrong interpreter prefix or Python version")
source=None
if module:
    package=importlib.import_module(module)
    source=str(pathlib.Path(package.__file__).resolve(strict=True))
    if source!=location:
        sys.exit("Unexpected import: "+source+" expected "+location)
else:
    for name in ("numpy","scipy","numba","astropy","h5py","dynesty"):
        importlib.import_module(name)
print(json.dumps({"prefix":prefix,"python":sys.version.split()[0],"source":source,
    "packages":[(d.metadata["Name"], d.version) for d in md.distributions()]}))
"""


def verify(p, legacy_alf=False, strict=False):
    require(
        p.key in PROFILES,
        "No automatic environment profile. Inspect and follow project instructions",
    )
    p.locked()
    module, source, version, flags = PROFILES[p.key]
    if legacy_alf:
        require(p.key == ALF, "This exception applies only to alf_cluster")
        p.venv = HOME / "data/manga_legacy/venvs/alfpy_env"
        p.outside(p.venv)
    expected = regular(p.base / source) if source else None
    cfg = regular(p.venv / "pyvenv.cfg")
    require(
        "include-system-site-packages = false" in cfg.read_text().lower(),
        "Review environment isolation",
    )
    py = p.venv / "bin/python"
    direct(py.parent)
    require(
        py.is_file() and os.access(py, os.X_OK) and p.root not in py.resolve().parents,
        "Missing or unsafe interpreter",
    )
    locks = manifest(p.runroot / "uv.lock")["package"]
    import re

    canon = lambda name: re.sub(r"[-_.]+", "-", name).lower()
    versions = {(canon(d["name"]), d.get("version")) for d in locks}
    uv = uv_path()
    with tempfile.TemporaryDirectory(prefix="handoff-check-") as folder:
        tmp = Path(folder).resolve()
        env = p.environment(tmp)
        cmd = [
            py,
            "-IB",
            "-c",
            PROBE,
            p.venv,
            version,
            module or "",
            str(expected or ""),
        ]
        data = json.loads(
            subprocess.check_output(cmd, cwd=tmp, env=env, text=True, timeout=150)
        )
        packages = data.pop("packages")
        mismatch = [(n, v) for n, v in packages if (canon(n), v) not in versions]
        require(
            not mismatch,
            f"Review installed versions outside the selected lock: {mismatch[:8]}",
        )
        subprocess.run(
            [uv, "pip", "check", "--offline", "--python", py],
            env=env,
            cwd=tmp,
            check=True,
            timeout=90,
        )
        if strict:
            check_run = subprocess.run(
                [uv, "sync", "--check", "--locked", "--offline", *flags],
                env=env,
                cwd=p.runroot,
                check=False,
                timeout=120,
                capture_output=True,
                text=True,
            )
            sys.stderr.write(check_run.stdout + check_run.stderr)
            data["environment_lock_warning"] = (
                "failed to acquire environment lock" in check_run.stderr.lower()
            )
            require(
                check_run.returncode == 0,
                "Lock or interpreter check failed. Preserve the existing environment. Review the mismatch or unavailable offline packages before any refresh.",
            )
        print(
            json.dumps(
                dict(
                    data,
                    packages_checked=len(packages),
                    key=p.key,
                    manifest_root=str(p.runroot),
                    sync_check=strict,
                ),
                indent=2,
            )
        )


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("key")
    arg.add_argument(
        "--existing-alf",
        action="store_true",
        help="Check Yuzhe's existing standalone ALF environment",
    )
    arg.add_argument(
        "--strict",
        action="store_true",
        help="Also run uv sync --check --locked offline",
    )
    a = arg.parse_args()
    verify(Project(a.key), a.existing_alf, a.strict)


if __name__ == "__main__":
    cli(main)
