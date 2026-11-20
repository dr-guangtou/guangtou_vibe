# Design rules for publication flowcharts

These rules define the owner's standard for method, pipeline, algorithm and graphical-model
figures. They were first applied to the method section of a MaNGA spectral-stacking paper and are
written here so that any project can reuse them. The TikZ source is the original; the paper
compiles it to vector PDF and the documentation shows a 300 dpi PNG of the same file.

## 1. Purpose before drawing

- One figure, one message. Write that message as a sentence before placing a node; it becomes the
  caption's first sentence.
- Choose the figure type from the message:
  - **Pipeline**: how data move through stages (template `assets/templates/pipeline.tex`).
  - **Algorithm**: what one stage does, step by step, with its equations
    (`algorithm.tex`).
  - **Graphical model**: the random variables of a statistical model and their dependencies, in
    plate notation (`graphical_model.tex`).
  - **Concept comparison**: two side-by-side panels, "(a) ..." and "(b) ...", that contrast an
    old and a new way on a few explicit elements (for example pixels and the arrows that map
    them), with the consequence written under each panel.
- A figure shows what the method does, with the notation of the text: the same symbols, the
  same names of stages and runs, the same numbers. Read the method's code or text before
  drawing; never draw a step the implementation does not have.

## 2. Roles and colours

One colour per role, the same in every figure of a project (Okabe–Ito palette, colour-blind
safe; defined in `assets/flowchart_style.tex`):

| Role | Style | Border | Fill |
| --- | --- | --- | --- |
| Input (data, catalogs, external products) | `input` | grey `#6E6E6E` | grey 10% |
| Processing step | `process` | blue `#0072B2` | blue 9% |
| Error or uncertainty model | `errorpart` | orange `#E69F00` (darkened) | orange 14% |
| Result | `output` | green `#009E73` | green 11% |
| Independent check or validation | `check` | purple `#CC79A7`, dashed | purple 9% |

- Arrows carry the colour of what they transport: `flow` (dark grey) for data, `errorflow`
  (orange) for error information, `checkflow` (purple, dashed) for checks.
- Vermillion `#D55E00` marks a warning inside text (for example "not book-kept"), sparingly.
- Fills stay pale so that black text keeps full contrast; never use saturated fills.
- Graphical models: `latent` (white circle), `observed` (grey circle), `deterministic` (blue
  diamond), `known` (orange square, a fixed input such as a measured error), `edge` arrows and a
  `plate` with its range written in its lower left corner.

## 3. Text

- **Every text element is a sentence**: a box description, a legend entry, an axis or node name,
  an annotation, a panel title. It starts with a capital letter, even when it is a single word
  ("Observed", "Input", "Inner"). A leading symbol or number stays as it is ("$\eta$ at a
  single channel ...", "3 indices $\times$ 3 annuli").
- A box has a bold heading and a description. The description is its own element and starts
  with a capital: `\textbf{Calibration}\\ Bias and flat correction`. A heading followed by a
  colon or full stop on the same line continues as a sentence: `\textbf{Sample.} Galaxies with
  ...`, `\textbf{Inputs}: S8 indices ...`.
- Text that continues a sentence keeps its lower case: after a colon or semicolon, in a list
  inside one sentence, or values inside a formula line ("$b$ = inner, middle, outer"). When a
  new statement starts on a new line, end the previous one with a full stop and capitalise.
- No hyphenation (the style disables it). Break lines by hand with `\\` at phrase boundaries,
  so that no line ends on an article or a preposition. Balance line lengths in a box.
- Mathematics in math mode, with the paper's notation; units with a thin space
  (`337\,km\,s$^{-1}$`); ranges with an en dash (`1--16 Gyr`); a real minus sign in numbers
  (`$-1.4$`). Typeset names (`Mg\,$b$`, `H$\beta$`) as in the paper.
- Fonts: Latin Modern (matches LaTeX). `\small` in boxes, `\footnotesize` for notes, legends
  and step numbers, `\scriptsize` for annotations of graphical-model nodes. No text smaller than
  `\scriptsize`.
- Every number in a figure is a measured value that the text also states, with the same
  rounding. No placeholders, no approximate numbers that the text does not support.

## 4. Layout

- One reading direction. A pipeline or algorithm runs top to bottom in one column of equal box
  widths (`text width` fixed per column). Inputs enter from the left at the step that uses them;
  the error model sits on the right; checks sit on the right of what they check.
- Uniform spacing: one `node distance` per figure (5–6 mm); side columns 12–15 mm from the main
  column.
- Arrows run between box edges, straight or with right angles (`-|`, `|-`); they do not cross.
  Label an arrow only when the transported quantity is not obvious, with a `note` placed above a
  horizontal segment.
- Numbered steps: a `stepnumber` circle on the box's north west corner, numbers matching the
  numbered steps of the text.
- A legend at the bottom names every role and node type used in the figure, and nothing else:
  a `\matrix` row of `swatch` boxes and sentence labels.
- Panels: `(a)`, `(b)` titles in bold (`paneltitle`), aligned on one baseline; the same scale
  and element sizes in both panels.
- Leave the canvas no larger than the content: `standalone` with `border=6pt`.

## 5. Build

```sh
python scripts/build_flowcharts.py SOURCE_FOLDER OUTPUT_FOLDER --dpi 300
```

Each source is compiled with pdflatex (vector PDF for the paper) and rendered with pdftoppm to
PNG (for documentation). The style is found in the source folder or in this skill's `assets/`.
Keep the TikZ sources under version control next to the scripts of the project; regenerate the
images from them, never edit an image.

## 6. Checks before handing a figure over

Open every rendered PNG at full size and read it, element by element:

1. Every text element starts with a capital letter (rule 3), including legend entries, loop
   labels from `\foreach` and the descriptions under box headings.
2. No text is truncated or wrapped where it should not be. A box with `text width` wraps long
   lines silently; widen the box or rephrase.
3. No text touches a box edge, an arrow, a node or other text; no arrow crosses a box.
4. Every colour and node type in the figure is in the legend, and the legend has nothing else.
5. Symbols, names and numbers agree with the text and the code.
6. The figure reads in its intended direction without the caption.

## 7. Pitfalls met

- **Style names that are TikZ keys.** A style called `step` or `label` clashes with TikZ's own
  keys (`step` needs a value; `label` places labels). Use specific names (`algostep`,
  `annotation`).
- **Text hidden in loops and matrices.** Labels written as `\foreach` values or as cells of a
  legend `\matrix` escape a search for node text; check them in the rendered figure.
- **Silent wrapping.** A one-word addition to a full line in a box with `text width` moves the
  word to a new line. Read the rendered line, then widen the box.
- **Cut phrases.** Editing a multi-line note can leave a phrase without its noun; read each line
  as a sentence.
- **Line breaks need alignment.** `\\` inside a node works only with `align=...` (set in `box`,
  `note` and `annotation`).
