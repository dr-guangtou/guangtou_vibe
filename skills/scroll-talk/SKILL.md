---
name: scroll-talk
description: Build a research talk as a scroll-driven interactive web page (one offline HTML file) instead of PowerPoint or Keynote, in a dark, modern, astronomy-inspired style with particle animations, live charts and clicker support. Use this skill whenever someone wants an interactive or animated presentation, scrollytelling, a "scroll talk", an annual review or project highlights as a web page, a talk in the style of the Mothra telescope site, or wants to add, change or fix a scene, chapter, animation or figure in such a talk, even if they only say "slides but more alive". Also use it to turn figures from a paper draft into animated talk scenes. Not for editing an existing .pptx or Keynote file.
---

# Scroll talk

A scroll talk is a set of full-screen scenes. Scrolling, a clicker or the arrow keys move from one to the next, and the pictures transform along the way instead of cutting. It is one HTML file that opens in any browser with no network.

This skill holds what worked for a real 36-scene annual review: a tested starter, a visual style, scene recipes and the mistakes already made once.

| File | Use |
|---|---|
| `assets/template.html` | Working starter: opening film, project map, two chapters, closing page. **Start from a copy of it.** |
| `assets/preview.jpg` | What the starter looks like. Look at it first. |
| `assets/cosmic_web.js` | The physics behind the opening film |
| `references/visual-style.md` | Colors, type, layout, chart look, wording. **Read before writing any scene.** |
| `references/recipes.md` | How to build each kind of scene, with code. Read the part you need. |
| `scripts/build.py` | Source + data + images → one offline file, with checks |
| `scripts/shots.py` | Screenshots of chosen moments, tiled into one sheet |
| `scripts/live.py` | Gives the talk as a speaker would and fails on any error |
| `scripts/extract_pdf.py` | Pulls real curves and points out of a vector PDF figure |

Setup: `pip install playwright pillow pymupdf numpy && playwright install chromium`. Node is optional and gives a syntax check.

## Workflow

### 1. Gather material and write the storyboard

Read the paper drafts, not just the figures. For each project, find the one claim, the one or two key figures, the lead's name and any limits the authors state.

Then write one line per scene: *headline that states the finding / what is on screen / what moves*. A project needs 4 to 6 scenes: title, what it is, one or two results, one line on why it matters. Fewer good scenes beat many.

Decide what moves with one question: does the motion explain something? Good reasons are a quantity changing with time, a model with and without an ingredient, the same objects seen in a new space, or a machine coming apart. Otherwise keep the figure still. Most scenes should be still.

Ask the speaker only what the files cannot tell you: section order, credit lines, theme line, what must stay private.

### 2. Get real shapes for the figures

Run `extract_pdf.py` on vector PDFs and use the curves, contours and points it returns. Real shapes look right to experts, and a hand-drawn imitation does not. The talk may simplify (fewer curves, no error bars on minor series) as long as the source line says so. Check one number per figure against the draft's text, for example how many points fall inside a contour.

### 3. Build scene by scene

```bash
cp assets/template.html talk.src.html
python3 scripts/build.py talk.src.html talk.html --data data.json --embed HERO=hero.webp
```

In the source, `@@HERO@@` becomes the base64 image and `DATA` holds the JSON. Keep numbers in `data.json`, not in the code.

Work on one chapter until the speaker likes its style, then do the rest. A style correction is cheap after five scenes and expensive after thirty.

### 4. Look at it, then give it

```bash
python3 scripts/shots.py talk.html --at a-title,a-title+0.5,a-plot   # look at the sheet, half-way moments included
python3 scripts/shots.py talk.html --size 1024x768                   # projector
python3 scripts/shots.py talk.html --size 720x860                    # narrow window
python3 scripts/live.py talk.html
```

Open the sheets and actually look. In a real talk most faults were visual: labels on top of curves, a white-out where particles pile up, text over a bright background. `live.py` covers keys, reload, resize, missing files and script errors.

Neither script replaces one full run on the speaker's own laptop and projector. Tell them so.

## How the engine works

**Position.** `P` is one number, the current place in the talk: 3 means scene 3 is settled, 3.5 is half way to scene 4. The page is a tall empty track; scroll distance maps to `P`, and `render(P, now)` draws everything from it. Because every picture depends on `P`, going backward, jumping and reloading all work with no extra code.

**Holding still.** `plateau()` flattens `P` around whole numbers, so a small scroll does not disturb a settled scene. `data-weight="2"` on a section makes the step after it twice as slow.

**Scenes are found by id.** Order comes from the HTML. Never write a scene number in code. The original talk did, and adding one project later meant shifting dozens of constants.

**Modules.** `scene('my-id', {...})` registers drawing code. Every callback gets `p`, the distance from that scene, so 0 is settled, −1 is one scene earlier and 0.5 is on the way out:

| Callback | When |
|---|---|
| `draw(p, now, dt)` | Every frame. Show or hide layers, advance animations |
| `gl(p, now)` | Every frame, after the canvas is cleared. Draw particles |
| `enter()` / `leave()` | When the nearest scene changes |
| `layout()` | At start and on resize. Redraw SVG from `G` |

**Fading.** `win(a,b,c,d,p)` fades in from a to b and out from c to d. Figures use `win(-.28,-.05,.05,.28,p)`. Text fades within 0.25 of its scene, so two headlines never overlap.

**Layers.** Particles go on the WebGL canvas. Axes, curves and labels are SVG strings rebuilt when data change, which keeps text sharp at any size. Headlines and controls are HTML.

**Geometry.** Every rectangle lives in `geom()`, once for wide windows and once for tall ones. Nothing else computes positions.

**Keys.** → ↓ Space PageDown next, ← ↑ PageUp back (clickers send PageDown and PageUp), digits jump to chapters, `m` map, `f` full screen, `b` black screen, `h` hide the source line, `r` replay the opening.

### Add a scene

1. Add a `<section class="scene" id="...">` in the right place, with `data-src` for the source line.
2. Add an empty `<svg class="layer" id="..." role="img" aria-label="...">` before it if it needs a chart.
3. Register a module with `layout` to draw the chart and `draw` to fade it.

### Add a project

1. Give its title section `data-chapter="Name|#hue|#glow"`.
2. Add a `.pick` button to the map and one drawing to `EMBLEM`, in the same order. The map lays itself out for two to five projects.
3. Add an icon to `ICON`, under the same name.
4. Copy the `b-title` module for its title page, with `only:` set to the emblem's index.

## Rules learned the hard way

- **Ask for the next frame before rendering.** `requestAnimationFrame(frame); render(...)`. In the other order, one exception freezes the talk in front of an audience.
- **Start animations on arrival, not on scroll.** An animation tied to scroll finishes while the scene is still fading in. Start it when `|p| < 0.015`, wait half a second, and reset it when the scene is far away so that it replays on a second visit.
- **The speaker always wins.** The first touch of a slider or button cancels the automatic run for that visit.
- **Any key skips the opening film**, but moving the mouse or pressing `f` does not.
- **Give the keys back.** Blur a button or slider after use, or the next arrow press moves the slider instead of the talk.
- **Particles add up to white.** Blending is additive, so a smaller picture with the same particles gets brighter. Scale brightness by area (`eb` in the template), and dim points near a dense center.
- **One script scope.** All code shares one block, so a reused constant name breaks the page. `build.py` catches it.
- **Guard negative indices.** `i % n` is negative for negative `i` in JavaScript.
- **Slow down dense steps.** If a step changes the whole screen, give it `data-weight` between 1.3 and 2.
- **Respect reduced motion.** With `calm` on, scenes jump and animations show their final state.
- **Screenshots need `talk.still`.** It shows finished states. A screenshot of a running animation tells you little.

## Honesty and privacy

- Every scene with data has a source line: which paper and figure, "in preparation" if unpublished, and what is illustrative.
- Keep the authors' caution. If the draft says "preliminary evidence", the headline says "favor", not "prove".
- Check the notes beside internal figures and models. If they say to keep something local, draw your own schematic and say that you did.
- Leave student, vendor and collaborator details to the speaker. Use only credit lines they gave you.
- The file contains all its data. Anyone who gets the file gets the data.

## Hand over

Give the speaker the HTML file, the list of keys, which statements to check with which co-author, and what you could not test. Keep the source and `data.json` beside the built file, so that the next change starts from them.
