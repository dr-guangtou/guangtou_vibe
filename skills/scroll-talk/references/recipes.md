# Scene recipes

Contents: [Opening film](#opening-film) · [Map and emblems](#map-and-emblems) · [Particles that become data](#particles-that-become-data) · [With and without](#with-and-without) · [Time that plays](#time-that-plays) · [Model run live](#a-model-run-live) · [Many galaxies](#images-many-objects-one-atlas) · [3D machine](#a-machine-that-comes-apart) · [Light path](#light-path-or-flow) · [Flowchart zoom](#flowchart-that-zooms) · [Chain of evidence](#chain-of-evidence) · [Closing](#closing) · [From paper figure to scene](#from-paper-figure-to-scene)

All code uses the helpers in `assets/template.html`: `mix`, `ss`, `win`, `lin`, `lg`, `axes`, `line`, `T`, `show`, `scene`, `program`, `stencil`, `dots`.

## Opening film

Structure formation, from a smooth field to a web of galaxies, plays once and then the title appears.

It uses the Zel'dovich approximation: a particle that starts at `q` is at `q + D(t)·ψ(q)`. The displacement field `ψ` is computed once at load, and only the growth factor `D` changes. One number per frame moves every particle, so 100,000 particles cost almost nothing. `growth(z)` and `ageGyr(z)` give a true clock for the caption.

- It is an approximation: right on large scales, and it has no real collapse inside halos. Say so if asked, and do not call it an N-body simulation.
- Ease the clock so that early times pass slowly, since that is where the change is.
- Particles start dim and even in color, then take their color from today's density as `D` grows.
- To light up galaxies, pick a few hundred particles in dense places. Draw each as a large point whose fragment shader paints a small elliptical or spiral, fading in at its own time.
- Playback: `IN.k` runs from 0 to 1. A key, click or scroll sets `IN.fast`, which finishes the film in about a second rather than cutting.

For a talk outside astronomy keep the mechanism and replace the field: any `start + s(t) · displacement` works.

## Map and emblems

One page per section shows its projects as emblems. Each is a button that jumps to the chapter, and the same particles later become the chapter's title picture.

`stencil(w, h, paint)` runs any canvas drawing and returns its filled pixels with colors; the template samples those. For a 3D emblem, give each particle a z and rotate in the shader.

Hand over between two modules at a whole number of `P`, where both draw the same picture. The change is then invisible (see `open` → `a-title`).

## Particles that become data

Give each particle one target per picture as vertex attributes, and blend in the vertex shader:

```glsl
float a = st(m.x, tag.y), b = st(m.y, tag.z);          // own start time per particle
vec2 P = mix(mix(A, B, a), C, b);
P += (tag.zw - .5) * V.y * (.3*4.*a*(1.-a) + .3*4.*b*(1.-b));   // swarm in flight, zero at both ends
```

Store targets in data units from 0 to 1, and pass the plot rectangle as a uniform. Resizing then needs no new buffers, and points line up with the SVG axes.

Sources for the target positions:
- a **histogram or mass function**: draw x from the cumulative distribution and y uniformly below the curve,
- a **contour plot**: throw points inside each contour by rejection, with weights 68 / 27 / 5% for the 68, 95 and 99.5% shells,
- a **relation**: mean line plus the published scatter.

If the points are drawn from a model or a contour, the source line says "points are illustrative".

## With and without

The clearest way to show what an ingredient does. Two states, one toggle, the same axes. The scene arrives without it, waits about four seconds while the speaker sets it up, then changes by itself.

- Particles hold both positions. Pair them by the quantity that hardly changes (sort both sets by x, pair by rank), so that points move the way the physics says.
- Contours: resample both to the same number of points with equal steps, then rotate one list until the summed distance is smallest (after removing mean and size). Without this the outline twists as it moves.
- Curves on the same grid blend value by value.
- Show the score in large type and fade it out during the change: "0 of 47 inside the model", then "34 of 47".
- Put data on top in bone. Data never moves; only the model does.

See `A`, `setA` and `a-plot` in the template.

## Time that plays

A curve draws itself while a picture beside it shows the same moment. See `B` and `b-time` in the template. States to handle: arrival (start after 500 ms), finished, taken over by slider or button, left and revisited, reduced motion, screenshot.

- Stack panels with one shared time axis when several quantities respond to one cause. Only the lowest has tick labels.
- Keep finished runs as faint lines, so that a second run (slow against fast) compares itself.
- A picture made of particles can follow the numbers: give each star a random threshold and show it while `threshold < value(t)`.
- Say the time in words, large: "3.2 billion years", with a small line that says since when.

## A model run live

If a model is a formula with a few parameters, port it to JavaScript or to the shader and let the speaker move it. Check the port against the original code at two or three points before using it. For a grid that is too heavy, precompute it, store it as bytes (value scaled to 0 to 255, deflated, base64) and interpolate between neighbors. A 4-dimensional grid of 100,000 values takes under 100 KB.

## Images, many objects, one atlas

- Use WebP. A hero image is at most 1600 px wide, about 150 KB.
- Blend an image into the night with a radial mask, so that its edge never shows.
- For a mosaic, tile up to 128 cutouts into one 4096 × 2048 atlas and draw instanced quads. The quads can then shrink into points and become the next plot.
- For a zoom from logo to galaxy, scale both around the same anchor and cross-fade while they move.

## A machine that comes apart

- Simplify the CAD model first: one mesh per named part, 100,000 to 200,000 triangles in total. Store vertices as 16-bit integers.
- Compute flat normals in the fragment shader with `dFdx` and `dFdy`, so none are stored.
- One uniform `explode` from 0 to 1 moves each part along the axis by its own amount.
- Label after everything stops. Labels are SVG at projected positions, spread so that lines never cross, with the name in bone and its job in mist.
- Let the speaker turn it with one slider. Free rotation gets lost on stage.
- Follow-on scenes reuse the same mesh from another camera. Blend position and log distance, not matrices.

Ask first whether an internal model may be shown.

## Light path or flow

Draw the system once as SVG in a fixed 1000-unit box and scale the group. Moving light is a dashed stroke with round caps and a tiny dash (`stroke-dasharray=".1 46"`), animated through `stroke-dashoffset`. Next scenes shrink the drawing to the top and hang the results below it, with thin lines from each part to its bar. The audience always knows which part a number belongs to.

## Flowchart that zooms

One SVG of the whole workflow, with a camera `[cx, cy, zoom]` for each scene. Blend the logarithm of the zoom, not the zoom itself, or the motion lurches. Fade the chart out at high zoom while the detail page fades in. Give these steps `data-weight` near 2: the screen changes completely, and people need time.

## Chain of evidence

For "every number can be traced": a vertical line of steps that light up one after another, such as claim, record, settings, test, verdict. Offer two or three real examples as buttons, and include one that failed. A refuted claim convinces more than three confirmed ones.

## Closing

Return to the opening picture with a small change (another angle, or growing once more), one sentence and thanks. It frames the talk and leaves something beautiful on screen during questions.

## From paper figure to scene

1. `extract_pdf.py fig.pdf list`: find the long paths, their colors and the ticks of each panel.
2. `path` or `dots` with two calibration ticks per axis. Use `--n` for curves that will blend.
3. Compare one derived number with the text. If the paper says 34 points are inside a contour, count them.
4. Drop what the talk does not need: extra tracks, secondary contours, half of the legend.
5. Restyle fully. A pasted figure with a white background breaks the spell.
6. Write what you dropped or simplified in the source line.
