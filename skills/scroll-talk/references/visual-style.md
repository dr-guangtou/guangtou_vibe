# Visual style

The look: a night sky, warm light, one confident typeface, very few words. One system for the whole talk; each project changes only its accent color and emblem.

## Color

| Token | Value | Use |
|---|---|---|
| `--night` | `#050f12` | Background everywhere. Blue-green black, softer than pure black on a projector |
| `--bone` | `#f4efe4` | Headlines, measured data, key labels |
| `--mist` | `#a7b9ba` | Body text, axis labels, comparison data |
| `--line` | `#5d7376` | Axes, borders. Grid lines use it at 28% opacity |
| `--hue` | per chapter | Buttons, slider thumb, active tick, the project's own result |
| `--glow` | per chapter | Lighter partner of the hue: labels, highlights on the hue |

Chapter pairs that worked together. Keep neighbors in the talk far apart in hue:

| Pair | Hue / glow |
|---|---|
| Gold, for openings and section pages | `#d9b36c` / `#f6dfae` |
| Orange | `#f5813a` / `#ffb877` |
| Teal | `#35bfae` / `#9cf0e2` |
| Red | `#ec4a5c` / `#ffa29a` |
| Orchid | `#cf74d6` / `#f3c4f5` |
| Blue | `#5a9bf5` / `#b9d7ff` |
| Periwinkle | `#8b93f5` / `#cdd2ff` |
| Green | `#8ec46a` / `#d6f2bd` |

Rules:

- Data is bone, the project's model is the hue, everything else is mist. The audience learns this once and it holds for the whole talk.
- Low to high values: teal `#3fa9b8`, sand `#e3cf9f`, orange `#f5813a`. Ordered series: one hue from light to dark.
- Color never carries meaning alone. Label lines directly, next to the line and in its color.
- No gradients on panels, no glass effects, no boxes around text, no shadows. Light comes from the particles.

## Type

One family, Archivo (open license, embedded as a variable font), with `PingFang SC` and `Noto Sans SC` as fallbacks for Chinese.

| Element | Setting |
|---|---|
| `h1` title pages | weight 440, stretch 118%, `clamp(36px, 4.7vw, 92px)`, line height 1.04 |
| `h2` scene headlines | weight 440, stretch 118%, `clamp(28px, 3.1vw, 60px)`, line height 1.08 |
| Lead line | 1.25 em, bone |
| Body | weight 400, `clamp(16px, 1.32vw, 26px)`, mist |
| Chart text | `G.fs`, about 1/82 of the window width, 13.5 to 26 px |
| Source line | 0.92vw, 13 to 17 px |

Wide, medium-weight headlines are the signature of the look. Do not go bolder: weight 440 on a dark ground already reads strong. Use tabular figures for numbers that change. Headlines get balanced line breaks. Put `&nbsp;` between a number and its unit.

## Layout

- Text sits on the left, at most a third of the width, starting 6% in. The picture owns the right 45 to 50%.
- One picture per scene. A second panel is allowed when both share an axis or tell cause and effect.
- Scenes with controls start near the top (`.top`), so that the controls do not jump when text wraps.
- Fixed furniture, always in the same place: chapter icon and name top left (hidden on the chapter's own title page), source line bottom left, scene ticks on the right edge.
- Leave a lot empty. If a scene feels bare, enlarge the picture; do not add text.
- Tall windows put text on top and the picture below. Hide optional paragraphs there.

## Words

- The headline states the finding as a sentence: "Same core, bigger envelope: a more massive halo", not "Clustering results".
- Up to two short paragraphs of one or two sentences. The speaker says the rest.
- Plain words before symbols. Expand an acronym in speech or in one line on its first scene.
- One number per scene can be a hero, large and in the glow color. Say what it counts.
- Credits appear once, on the chapter's title page.

## Charts

- Baseline and faint horizontal grid only. No frame, no vertical grid.
- The y title sits above the plot, left-aligned and horizontal. Never rotate it.
- Three to five ticks per axis, with round numbers.
- Main line 4 to 5 px, others 2 to 3 px. Round caps and joins.
- Points at least 7 px in radius with a 2 px night-colored ring, so that overlaps stay readable.
- Labels over data get a night-colored outline (`HALO` in the template).
- Prefer the direction people expect. If "stronger" is negative in the paper, flip the sign and name the axis "strength".
- Mark uncertainty with a soft band (13% opacity) or thin bars, not with extra lines.

## Particles

- Each point is a soft dot, `(1 − r²)²`, added to the background. Tens of thousands of small dim points beat hundreds of bright ones.
- Core size 2 to 3 px. A tenth of the points are drawn again, large and very faint, for the glow.
- Colors of the cosmic web: teal in the voids, bone in the knots, a few percent orange "fire" in between.
- Dim the side of the screen that holds text to about 25%.
- When points travel, each leaves at its own moment and drifts off its path in the middle. This makes a swarm, where a straight blend looks like a zoom.
- Idle motion stays barely visible: a sway of a few degrees over a minute.

## Emblems

Every project gets an emblem: a simple drawing sampled into particles. It appears on the map, grows on the title page and then turns into the first figure. Use the project's logo if it has one, otherwise draw the idea, such as a cylinder around galaxies, a bowl, or a star under a spectrum. Silhouette first: it must read at 150 px. Match it with a tiny flat SVG icon for the chapter mark.

## Pace

- One step takes 2.6 s and eases in and out. Jumps across the talk take longer, but never feel like a slideshow rewinding.
- Automatic animations run 7 to 10 s, the opening film 20 to 30 s.
- After an automatic change, everything rests. Two things never move at the same time unless one causes the other.
