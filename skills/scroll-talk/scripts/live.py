#!/usr/bin/env python3
"""Give the talk the way a speaker would: offline, real clock, clicker keys. Fails on any page error, web request or wrong scene.

  python3 live.py talk.html          (about 6 s per scene; software rendering, so use a small window)"""
import pathlib, sys, time
from playwright.sync_api import sync_playwright

bad = []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    g = b.new_context(viewport={'width': 640, 'height': 400}, offline=True).new_page()
    g.on('pageerror', lambda e: bad.append('error: ' + str(e)))
    g.on('request', lambda r: bad.append('request: ' + r.url[:80]) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    url = pathlib.Path(sys.argv[1]).resolve().as_uri(); g.goto(url); g.wait_for_function('self.talk&&talk.ready', timeout=30000); ids = g.evaluate('talk.IDS')

    def settle(want, how):
        t = time.time()
        while time.time() - t < 25:
            g.wait_for_timeout(150)
            if g.evaluate('Math.abs(talk.raw-Math.round(talk.raw))<.001') and g.evaluate('location.hash.slice(1)') == want: break
        now = g.evaluate("[...document.querySelectorAll('.scene')].filter(s=>s.style.visibility==='visible'&&+s.style.opacity>.98).map(s=>s.id).join()")
        print(f'{how:22s} {now:16s} {time.time() - t:4.1f} s'); (now == want) or bad.append(f'{how}: wanted {want}, got {now}')

    g.wait_for_timeout(2500); g.keyboard.press('PageDown'); g.wait_for_timeout(1500); settle(ids[0], 'key skips the film')
    for i in ids[1:]: g.keyboard.press('PageDown'); settle(i, 'PageDown')
    g.keyboard.press('PageUp'); settle(ids[-2], 'PageUp')
    for n, c in enumerate(g.evaluate("[...document.querySelectorAll('.scene[data-chapter]')].filter(s=>s.dataset.chapter[0]!=='|').map(s=>s.id)")[:9], 1): g.keyboard.press(str(n)); settle(c, f'digit {n}')
    k = g.evaluate('location.hash.slice(1)'); g.reload(); g.wait_for_function('self.talk&&talk.ready'); settle(k, 'reload keeps the place')
    g.set_viewport_size({'width': 500, 'height': 640}); settle(k, 'resize keeps the place')
    b.close()
if bad: sys.exit('FAILED\n' + '\n'.join(bad))
print('All good')
