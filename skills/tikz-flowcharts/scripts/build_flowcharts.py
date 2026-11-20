"""Compile TikZ flowcharts to vector PDF and render them to PNG (tikz-flowcharts skill).

Every ``<name>.tex`` in the source folder (except ``flowchart_style.tex``) is compiled with
pdflatex in a temporary folder; ``\\input{flowchart_style}`` is found in the source folder or, if
it is not there, in this skill's ``assets/`` (through ``TEXINPUTS``). The PDF is copied to the
output folder (for a paper) and rendered with pdftoppm to ``<name>.png`` at ``--dpi`` (for
documentation). Standard library only; needs ``pdflatex`` and ``pdftoppm`` (poppler) on the path.

Usage: ``python build_flowcharts.py SOURCE_FOLDER OUTPUT_FOLDER [--dpi 300] [--names a b]``.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

STYLE_FOLDER = Path(__file__).resolve().parent.parent / "assets"


def build(source: Path, output_folder: Path, dpi: int) -> tuple[Path, Path]:
    with tempfile.TemporaryDirectory() as scratch:
        environment = os.environ | {
            "TEXINPUTS": f"{source.parent}{os.pathsep}{STYLE_FOLDER}{os.pathsep}"
        }
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={scratch}",
                str(source),
            ],
            cwd=source.parent,
            env=environment,
            capture_output=True,
            text=True,
        )
        compiled = Path(scratch) / f"{source.stem}.pdf"
        if result.returncode != 0 or not compiled.exists():
            errors = [
                line for line in result.stdout.splitlines() if line.startswith("!")
            ]
            raise RuntimeError(
                f"{source.name}: pdflatex failed: {' | '.join(errors[:3])}"
            )
        pdf = output_folder / f"{source.stem}.pdf"
        shutil.copyfile(compiled, pdf)
    png_stem = output_folder / source.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf), str(png_stem)],
        check=True,
    )
    return pdf, png_stem.with_suffix(".png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("source_folder", type=Path)
    parser.add_argument("output_folder", type=Path)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument(
        "--names", nargs="*", help="figure names (default: every .tex file)"
    )
    arguments = parser.parse_args()
    for tool in ("pdflatex", "pdftoppm"):
        if shutil.which(tool) is None:
            sys.exit(f"{tool} is not on the path")
    arguments.output_folder.mkdir(parents=True, exist_ok=True)
    sources = sorted(arguments.source_folder.glob("*.tex"))
    sources = [path for path in sources if path.stem != "flowchart_style"]
    if arguments.names:
        sources = [path for path in sources if path.stem in arguments.names]
    for source in sources:
        pdf, png = build(
            source.resolve(), arguments.output_folder.resolve(), arguments.dpi
        )
        print(f"{pdf}\n{png}")


if __name__ == "__main__":
    main()
