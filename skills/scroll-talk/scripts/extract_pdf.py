#!/usr/bin/env python3
"""Recover real curves, contours and points from a vector PDF figure (matplotlib and most others).

  python3 extract_pdf.py fig.pdf list
      Page size, tick candidates, tick labels, and every long path with its index, colour and box.
  python3 extract_pdf.py fig.pdf path 42 --x 94.32=1.55 240.99=1.80 --y 37.91=1.075 134.89=0.95 [--n 120] [--log x]
      Path 42 in data units, as JSON [[x,y],...]. Give two calibration ticks per axis as page=value.
  python3 extract_pdf.py fig.pdf dots 42 --x ... --y ...
      Centres of all small closed marks that look like mark 42 (scatter points).

Several panels share a page: calibrate each panel with its own ticks. Raster figures hold no paths: ask for the data.
Needs: pip install pymupdf numpy"""
import argparse, json
import numpy as np
try: import pymupdf as fitz
except ImportError: import fitz

ap = argparse.ArgumentParser(); ap.add_argument('pdf'); ap.add_argument('cmd', choices=['list', 'path', 'dots']); ap.add_argument('i', nargs='?', type=int)
ap.add_argument('--x', nargs=2); ap.add_argument('--y', nargs=2); ap.add_argument('--n', type=int); ap.add_argument('--log', default=''); ap.add_argument('--page', type=int, default=0)
a = ap.parse_args(); pg = fitz.open(a.pdf)[a.page]; D = pg.get_drawings()
key = lambda d: (d['type'], str(d.get('fill')), str(d.get('color')))


def parts(d):
    """Split into sub-paths: a jump between items starts a new one (contour levels often hold two islands)."""
    out, cur = [], []
    for it in d['items']:
        if it[0] == 're': r = it[1]; out.append([(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]); continue
        p, q = (it[1], it[2]) if it[0] == 'l' else (it[1], it[4])
        if cur and abs(cur[-1][0] - p.x) + abs(cur[-1][1] - p.y) > 1e-2: out.append(cur); cur = []
        if not cur: cur = [(p.x, p.y)]
        cur.append((q.x, q.y))
    return out + ([cur] if cur else [])


def axis(cal, log):
    (p0, v0), (p1, v1) = [tuple(map(float, c.split('='))) for c in cal]
    if log: v0, v1 = np.log10([v0, v1])
    f = lambda p: v0 + (np.asarray(p) - p0) / (p1 - p0) * (v1 - v0)
    return (lambda p: 10 ** f(p)) if log else f


if a.cmd == 'list':
    print('page', [round(v, 1) for v in pg.rect], 'paths', len(D)); xt, yt = {}, {}
    for d in D:
        r = d['rect']
        if len(d['items']) == 1 and r.width < .01 and 1 < r.height < 9: xt.setdefault(round(r.y1), set()).add(round(r.x0, 2))
        if len(d['items']) == 1 and r.height < .01 and 1 < r.width < 9: yt.setdefault(round(r.x0), set()).add(round(r.y0, 2))
    for k, v in sorted(xt.items()): len(v) > 1 and print('x ticks at y =', k, sorted(v))
    for k, v in sorted(yt.items()): len(v) > 1 and print('y ticks at x =', k, sorted(v))
    print('text', [(w[4], round((w[0] + w[2]) / 2), round((w[1] + w[3]) / 2)) for w in pg.get_text('words')])
    for i, d in enumerate(D):
        if len(d['items']) > 12: print(i, d['type'], len(d['items']), 'items', [round(v) for v in d['rect']], 'stroke', d.get('color') and [round(c, 2) for c in d['color']], 'fill', d.get('fill') and [round(c, 2) for c in d['fill']], 'parts', len(parts(d)))
    seen = {}
    for i, d in enumerate(D):
        r = d['rect']
        if 2 < r.width < 14 and abs(r.width - r.height) < .5 and len(d['items']) > 3: seen.setdefault((key(d), round(r.width, 1)), []).append(i)
    for (k, w), v in seen.items(): print('marks', len(v), 'x size', w, 'first index', v[0], 'type/fill/stroke', k)
else:
    X, Y = axis(a.x, 'x' in a.log), axis(a.y, 'y' in a.log); R = lambda P: [[float(f'{x:.6g}'), float(f'{y:.6g}')] for x, y in zip(X([p[0] for p in P]), Y([p[1] for p in P]))]
    if a.cmd == 'dots':
        m = D[a.i]['rect']; print(json.dumps(R([((d['rect'].x0 + d['rect'].x1) / 2, (d['rect'].y0 + d['rect'].y1) / 2) for d in D if key(d) == key(D[a.i]) and abs(d['rect'].width - m.width) < .2])))
    else:
        out = []
        for P in parts(D[a.i]):
            P = np.array(P)
            if a.n:  # equal steps along the path, so that two versions can be blended point by point
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.r_[True, np.diff(s) > 0]; t = np.linspace(0, s[-1], a.n); P = np.c_[np.interp(t, s[k], P[k, 0]), np.interp(t, s[k], P[k, 1])]
            out.append(R(P))
        print(json.dumps(out[0] if len(out) == 1 else out))
