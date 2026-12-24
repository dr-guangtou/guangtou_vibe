#!/usr/bin/env python3
"""Print local paths by default. Use --ensure for one-time setup after inspection."""

import os
import sys

here = os.path.dirname(os.path.realpath(__file__))
if here in sys.path:
    sys.path.remove(here)
sys.path.append(here)
import argparse
import json
import subprocess
from pathlib import Path

from handoff import ALF, HOME, PROFILES, SGA, Project, cli, digest, require, uv_path
from verify import verify


def ensure(p, offline):
    require(
        p.key in PROFILES, "No validated install profile. Review the project manually"
    )
    p.locked()
    if p.venv.exists():
        print("Existing path. Verify only. Preserve on any failure.", flush=True)
        verify(p, strict=True)
        return
    if p.key == ALF:
        require(
            not os.path.lexists(HOME / "data/manga_legacy/venvs/alfpy_env"),
            "An existing standalone ALF interpreter needs review. Use verify.py with --existing-alf",
        )
    if p.key != SGA and p.build.exists():
        require(
            not any(p.build.iterdir()),
            "Build path is occupied without a matching interpreter. Inspect it first",
        )
    _, _, version, flags = PROFILES[p.key]
    uv = uv_path()
    env = p.environment()
    env["UV_LINK_MODE"] = "copy"
    inputs = [p.runroot / x for x in ("pyproject.toml", "uv.lock")]
    baseline = list(map(digest, inputs))
    p.venv.parent.mkdir(parents=True, exist_ok=True)
    require(not os.path.lexists(p.venv), "Environment appeared during setup")
    cmd = [uv, "sync", "--locked", "--python", version, *flags]
    if offline:
        cmd.append("--offline")
    subprocess.run(cmd, cwd=p.runroot, env=env, check=True)
    require(baseline == list(map(digest, inputs)), "Manifest changed during setup")
    verify(p, strict=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("key")
    ap.add_argument(
        "--offline", action="store_true", help="For first installation with --ensure"
    )
    actions = ap.add_mutually_exclusive_group()
    actions.add_argument(
        "--ensure", action="store_true", help="Install if absent, verify if present"
    )
    actions.add_argument(
        "--run",
        nargs=argparse.REMAINDER,
        help="Trusted command in a verified environment",
    )
    a = ap.parse_args()
    p = Project(a.key)
    print(json.dumps(p.summary(), indent=2), flush=True)
    require(not a.offline or a.ensure, "--offline belongs with --ensure")
    if a.ensure:
        ensure(p, a.offline)
    elif a.run is not None:
        args = a.run
        require(args, "Supply a command")
        uv = Path(args[0]).name == "uv"
        if uv and args[1:2] == ["sync"]:
            require(a.key in PROFILES, "No reviewed profile")
            _, _, version, flags = PROFILES[a.key]
            expected = ["--locked", *flags, "--python", version]
            require(
                [s for s in args[2:] if s != "--offline"] == expected,
                "Use --ensure for the reviewed profile. Custom installs require separate review",
            )
            ensure(p, "--offline" in args)
            return
        require(
            not any(
                q.split("=")[0]
                in (
                    "--active",
                    "--project",
                    "--directory",
                    "--env-file",
                    "--with",
                    "--with-editable",
                    "--python",
                )
                for q in args
            ),
            "Remove project, environment and interpreter overrides",
        )
        if uv:
            require(
                args[1:2] == ["run"] and "--locked" in args and "--no-sync" in args,
                "Use uv run --locked --no-sync after verification",
            )
        require(
            p.key != SGA or not uv,
            "Use direct external Python for SGA. Never invoke uv in the shared SGA tree",
        )
        verify(p, strict=True)
        env = p.environment()
        env["PATH"] = str(p.venv / "bin") + os.pathsep + env.get("PATH", "")
        env["VIRTUAL_ENV"] = str(p.venv)
        if uv:
            args[0] = uv_path()
        sys.exit(subprocess.run(args, env=env, cwd=p.repo).returncode)
    else:
        print("Local paths only. Use inspect.py before verification or setup.")


if __name__ == "__main__":
    cli(main)
