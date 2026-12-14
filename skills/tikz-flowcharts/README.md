# tikz-flowcharts Skill

This self-contained skill draws method figures for papers and technical documentation in TikZ:
pipeline flowcharts, step-by-step algorithm diagrams, graphical models in plate notation and
before/after concept panels. One shared style gives every figure the same roles, colours and
typography; a build script turns the sources into vector PDF and PNG.

## Included files

- [SKILL.md](SKILL.md) provides the agent workflow and the skill trigger.
- [Rule book](references/design_rules.md) defines purpose, roles and colours, text, layout,
  build, the checks before hand-over, and pitfalls met in practice.
- [Style](assets/flowchart_style.tex) is the shared TikZ style (Latin Modern, Okabe–Ito roles,
  no hyphenation, node and arrow styles, graphical-model nodes, legend swatches).
- [Templates](assets/templates/): `pipeline.tex`, `algorithm.tex` and `graphical_model.tex`,
  with rendered previews in [assets/previews/](assets/previews/).
- [Build script](scripts/build_flowcharts.py) compiles each source with pdflatex and renders it
  with pdftoppm (Python standard library only).

## Installation

Copy this entire folder to `.agents/skills/tikz-flowcharts/` within another repository for
project-scoped discovery, or to `~/.agents/skills/tikz-flowcharts/` (Codex) or
`~/.claude/skills/tikz-flowcharts/` (Claude Code) for personal discovery. A symlink to the
complete folder also works for a local installation.

The build needs a TeX distribution with `pdflatex` and the TikZ, `lmodern` and `amsmath`
packages, and `pdftoppm` from poppler.

## Example requests

```text
Use $tikz-flowcharts to draw the analysis pipeline of this repository, from the raw
data to the final catalog, for the methods section.
```

```text
Draw the fitting algorithm in scripts/fit.py as a numbered step diagram with the equations
of each step, in the tikz-flowcharts style.
```

```text
Make a plate diagram of the hierarchical model in model.py, with the priors and the
likelihood that is evaluated, and check it at full size.
```

## Origin

The style and rules come from the method flowcharts of the MaNGA + Legacy Paper II
documentation (2026-11), including the owner's rule that every text element is written as a
sentence with a capital first letter.
