# Tables, figures, and queries

This page demonstrates publishing patterns from the first real note conversion.
The data and figure are illustrative. Use it to review table wrapping, figure
sizing, and syntax highlighting when adapting the starter.

## Tables

Table cells wrap at normal word boundaries. A wide table may scroll within its
own region, keeping short English words and technical identifiers intact.

| Product | Used | Purpose | Example identifier |
| --- | --- | --- | --- |
| Source catalog | Yes | Select targets and compare repeat observations within the same aperture. | `illustrative_source_catalog` |
| Exposure summary | Yes | Check integration time, background level, and detector settings. | `illustrative_exposure_summary` |

## Figures

The image below requests a width of 820 pixels. The shared CSS limits it to the
available reading column and preserves its aspect ratio on narrow screens.

```{figure} _static/exposure_counts.svg
:width: 820px
:alt: Expected source counts rise from zero to 3600 electrons as exposure increases from zero to 1800 seconds.
:name: figure_exposure_counts

Expected source counts for the illustrative rate of 2 electrons per second.
The SVG is maintained with this example and contains no measured data.
```

Use one image per MyST figure directive. For a pair of images, use two consecutive
figure directives with individual captions and labels.

## Query templates

Use the `postgresql` lexer for SQL or ADQL examples containing brace placeholders.
It accepts the placeholders without the error tokens produced by the generic
`sql` lexer in the tested build. The braces below identify values to substitute
before running the query; they are not SQL or ADQL parameter syntax.

```postgresql
SELECT source_id, ra, dec
FROM example_catalog
WHERE ra BETWEEN {minimum_ra} AND {maximum_ra}
```

Pygments highlighting does not validate ADQL semantics. Check the query against
the target archive when adapting it to a real data service.
