---
name: tikz-flowcharts
description: Draw publication-grade method figures in TikZ (pipeline flowcharts, step-by-step algorithm diagrams, graphical models in plate notation, before/after concept panels) with the owner's shared style, build them to vector PDF and 300 dpi PNG, and check them at full size. Use when the user asks for a flowchart, pipeline or workflow diagram, algorithm figure, graphical model or plate diagram, or a method schematic for a paper or documentation.
---

# tikz-flowcharts

Use the bundled [rule book](references/design_rules.md) for the standard, the
[style](assets/flowchart_style.tex) for every figure, the [templates](assets/templates/) as
starting points and the [build script](scripts/build_flowcharts.py) to render them. Previews of
the templates are in `assets/previews/`.

## Workflow

1. **Understand the method first.** Read the code, text or notes the figure describes. Write the
   figure's one message as a sentence, and choose the type: pipeline, algorithm, graphical model
   or concept comparison (rule book, section 1). Use the text's notation, names and numbers.
2. **Start from a template.** Copy the closest template next to the project's other figure
   sources, and `\input{flowchart_style}` (copy the style into the project if it is to be built
   without this skill). One source file per figure, under version control.
3. **Assign roles, not colours.** Give each node its role style (`input`, `process`,
   `errorpart`, `output`, `check`; for models `latent`, `observed`, `deterministic`, `known`)
   and each arrow its flow style. Do not introduce new colours.
4. **Write every text element as a sentence** starting with a capital letter, even a single
   word; break lines by hand; mathematics in the paper's notation (rule book, section 3).
5. **Lay out in one reading direction** with equal box widths per column, inputs on the left,
   error model and checks on the right, arrows between edges without crossings, and a legend
   naming every role used (section 4).
6. **Build**: `python scripts/build_flowcharts.py SOURCE_FOLDER OUTPUT_FOLDER --dpi 300`
   (needs pdflatex and pdftoppm). The PDF is for the paper, the PNG for documentation.
7. **Check at full size** against the list in section 6, element by element, and fix before
   handing over: capitals, truncation and wrapping, overlaps, legend completeness, agreement with
   the text. Show the rendered figure to the user.

Respect the target project's instructions where they differ (for example its figure format or
its own palette); the rule book is the default, not an override.
