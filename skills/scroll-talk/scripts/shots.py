#!/usr/bin/env python3
"""Screenshot chosen moments of a talk and tile them into one contact sheet.

  python3 shots.py talk.html --size 1440x810 --at all --out shots/wide
  python3 shots.py talk.html --at a-title,a-title+0.5,a-plot,film:0.3

A stop is a scene id, id+fraction (half way to the next scene), or film:k (opening film at k = 0..1).
Animations are shown in their finished state (talk.still). Needs: pip install playwright pillow; playwright install chromium."""
import argparse, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('html'); ap.add_argument('--size', default='1440x810'); ap.add_argument('--at', default='all'); ap.add_argument('--out', default='shots/s'); ap.add_argument('--cols', type=int, default=3)
a = ap.parse_args(); W, H = map(int, a.size.split('x')); out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True); errs = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    g = b.new_context(viewport={'width': W, 'height': H}, offline=True).new_page()
    g.on('pageerror', lambda e: errs.append(str(e))); g.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
    g.add_init_script('window.requestAnimationFrame=()=>0')  # we draw each frame ourselves
    g.goto(pathlib.Path(a.html).resolve().as_uri()); g.wait_for_function('self.talk&&talk.ready', timeout=30000)
    g.evaluate('talk.still=true;talk.layout()'); ids = g.evaluate('talk.IDS'); files = []
    for s in (ids if a.at == 'all' else a.at.split(',')):
        k = None; f = 0.0
        if s.startswith('film:'): k = float(s[5:]); P = 0
        else:
            i, _, fr = s.partition('+'); P = ids.index(i) + float(fr or 0)
        g.evaluate('([P,k])=>{if(k===null)delete talk.film;else talk.film=k;talk.render(P,0);talk.render(P,0)}', [P, k])
        fn = f'{out}-{s.replace(":", "")}.jpg'; g.screenshot(path=fn, type='jpeg', quality=88); files.append(fn)
    b.close()
w = 1920 // a.cols; h = round(w * H / W); sheet = Image.new('RGB', (w * a.cols, h * -(-len(files) // a.cols)), 'white')
for n, f in enumerate(files): sheet.paste(Image.open(f).resize((w - 6, h - 6)), (n % a.cols * w + 3, n // a.cols * h + 3))
sheet.save(f'{out}-sheet.jpg', quality=90); print(f'{out}-sheet.jpg', *files, sep='\n')
if errs: sys.exit('PAGE ERRORS\n' + '\n'.join(errs))
