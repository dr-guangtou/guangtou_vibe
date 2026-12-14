# note-style Furo Starter

This is the first working implementation of the shared science and technical
documentation style. Sources are ordinary Markdown files rendered by Sphinx
through MyST and styled with Furo.

From this directory, run the following commands.

```sh
uv sync --locked
uv run --locked sphinx-build -E -W --keep-going -b html docs _build/html
uv run python -m http.server 8765 --directory _build/html --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/bilingual_sample.html` for the Chinese/English reading
sample with an interactive exposure-time figure. The English-only scientific
note is at `http://127.0.0.1:8765/signal_noise.html`.

The bilingual sample pairs Chinese and English paragraphs around a labelled
equation, a reference table, and a captioned SVG figure. Its native sliders
change exposure time and background rate, updating the model curve, selected
point, and numerical readouts. The parameters are illustrative. The local
`note_style_interactive.js` script adds this interaction without another library.
Before JavaScript runs, the initial curve and reference values remain visible
and the controls are disabled.

Copy this directory's source files and `uv.lock` into a documentation project,
excluding `.venv/` and `_build/`. Change the project title, replace the sample
notes, and adopt the shared guide in the destination repository's agent manual.
When adding this starter to an existing Python project, merge its dependencies
and configuration with that project's tooling.

The customization uses Furo's palette and font variables, a small CSS file,
and an initial-theme template override. The existing Furo theme buttons are
retained, with a small handler that supports dark-first behavior, blocked
storage, and synchronization between tabs. Recheck this integration when
upgrading Furo.

Source Sans 3 for Latin body text and Source Code Pro for code are bundled under
`docs/_static/fonts/`. The eight variable-weight WOFF2 files total 288,988 bytes
and include normal and italic faces in Latin and Latin Extended subsets. Their
binaries and SIL Open Font License 1.1 texts match the Fontsource 5.3.1 releases;
`fonts/NOTICE.md` records provenance and hashes. The `@font-face` declarations in
`note_style.css` provide the fonts. Chinese uses the unchanged system fallbacks.
The preferred Chinese font's licensing remains pending and its binary is excluded.

MathJax 4.1.3 and matching math fonts are bundled under `docs/_static/vendor/`.
Both font directories are served with the publication's own static files. Keep
their license notices when copying the starter. Chinese search and final Chinese
font distribution remain future profile work.

Overview card grids use the included `sphinx-design` 0.8.0 extension. `index.md`
shows `grid 1 1 2 2` and `grid-item-card` with `:link-type: doc`. The shared CSS
gives titles the link color and an underline on hover or keyboard focus within.

Open `http://127.0.0.1:8765/layout_examples.html` to inspect normal table-cell
word wrapping, an 820-pixel figure constrained to the reading column, and a query
with brace placeholders. Use the `postgresql` Pygments lexer for SQL/ADQL examples
containing `{placeholders}`; the generic `sql` lexer produces error tokens for
those braces in the tested environment. Highlighting does not validate the query.
Use consecutive MyST figure directives for multiple images, each with its own
caption and label.

Always use a fresh `-E -W --keep-going` build for the delivery or commit gate.
Sphinx can omit warnings from unchanged source files during an incremental build.

Run Ruff checks from this starter directory.

```sh
uv run ruff check docs/conf.py
uv run ruff format --check docs/conf.py
```

The included pre-commit configuration uses the same Ruff commands. In a new Git
repository, `uv run pre-commit install` installs those hooks. When adopting the
starter inside an existing project, merge the hooks with that project's tooling.

## Verification

The initial build passed with warnings treated as errors using Sphinx 9.1.1,
MyST parser 5.2.0, and Furo 2025.12.19. Ruff and JavaScript syntax checks passed.
The in-app browser verified dark-first loading, light-mode switching, preference
persistence after reload, rendered equations, and page reflow at a 360 CSS-pixel
viewport. Focused script checks covered blocked storage and cross-tab updates.
Firefox and Safari coverage remains to be checked with representative documents.

The bilingual sample also passed a warning-free build, three numerical reference
checks, and curve/readout checks at the controls' limits. Browser inspection
confirmed Chinese/English passages and mathematics, keyboard slider updates,
both color modes, desktop navigation, and a 360 CSS-pixel layout with stacked
controls and readable plot labels. The controls have 48 CSS-pixel-high input
areas at the tested default text size. No browser warnings or errors were
reported during this sample review.

### Version 0.6 review — 2026-11-15

The reconciled starter passed a fresh `-E -W --keep-going` build and Ruff with
Sphinx Design 0.8.0. All eight font binaries and both license texts matched the
published Fontsource 5.3.1 packages. Browser requests fetched the normal Latin
Source Sans 3 and Source Code Pro files from the local server successfully.

In-app browser checks covered Chinese and English together in dark and light
modes, rendered mathematics, slider updates, two-column desktop cards, stacked
360 CSS-pixel cards, and card navigation with Tab and Enter. A targeted
`font-size-adjust: none` reset keeps Sphinx Design's redundant link text hidden
without removing its accessible name. The 820-pixel image rendered at 328 by 112
CSS pixels at the narrow viewport, and table cells retained normal word wrapping
inside their scroll region without horizontal page overflow. The SQL lexer
comparison confirmed error tokens for braces with `sql` and none with
`postgresql`. No browser warnings or errors were reported during this review.
The browser engine version was not reported; Firefox and Safari remain untested.
