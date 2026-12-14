# Scientific study notes

These notes use **note-style**, a shared reading format for scientific
summaries and engineering documentation. Each project keeps its own source
files and subject hierarchy while using the same reading conventions.

## Reading the notes

The navigation on the left lists the project's topics. The page outline
identifies sections within the current note. On narrow screens, both remain
available through the navigation controls.

Begin with [Signal and noise](signal_noise.md) for an example of a scientific
note containing assumptions, mathematical notation, a parameter table, and
a short code example.

Read the [Chinese/English exposure note](bilingual_sample.md) to compare the two
languages and explore a small interactive signal-to-noise figure.

Overview pages may use a grid of linked chapter cards. These cards form one
column on narrow screens and two columns when there is room.

::::{grid} 1 1 2 2
:gutter: 3

:::{grid-item-card} Signal and noise
:link: signal_noise
:link-type: doc

Assumptions, a labelled equation, a parameter table, and a short code example.
:::

:::{grid-item-card} Exposure time and signal-to-noise
:link: bilingual_sample
:link-type: doc

Chinese/English reading with an interactive exposure-time model.
:::
::::

The [tables, figures, and queries example](layout_examples.md) demonstrates
responsive images, normal table-cell wrapping, and query placeholders.

## Appearance

The initial appearance is dark. The theme control cycles through light,
system preference, and dark, preserving a reader's selection when browser
storage is available.

Latin body text uses bundled Source Sans 3, and code uses bundled Source Code Pro.
Chinese text uses the configured system fallbacks. The preferred Chinese font's
web-embedding license remains pending.

```{toctree}
:caption: Methods
:maxdepth: 2

signal_noise
bilingual_sample
layout_examples
```
