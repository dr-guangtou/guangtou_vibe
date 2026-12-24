#!/usr/bin/env python3
"""Turn a talk source into one offline HTML file.

  python3 build.py talk.src.html talk.html [--data data.json] [--embed NAME=path ...]

Replaces @@NAME@@ markers. Images and fonts become base64, .js is inlined, .json is compacted.
@@FONT@@ and @@COSMIC@@ default to the files in ../assets, @@DATA@@ to {}.
Then checks: no marker left, no external file, JavaScript parses, file size."""
import argparse, base64, json, pathlib, re, shutil, subprocess, sys, tempfile

A = pathlib.Path(__file__).resolve().parent.parent / 'assets'
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--data'); ap.add_argument('--embed', nargs='*', default=[])
a = ap.parse_args()


def load(p):
    p = pathlib.Path(p)
    if p.suffix == '.json':
        return json.dumps(json.loads(p.read_text('utf8')), separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/')
    if p.suffix in ('.js', '.html', '.css', '.svg'):
        return p.read_text('utf8')
    return base64.b64encode(p.read_bytes()).decode()


parts = {'FONT': load(A / 'archivo-latin-wdth-normal.woff2'), 'COSMIC': load(A / 'cosmic_web.js'), 'DATA': load(a.data) if a.data else '{}'}
for e in a.embed:
    k, p = e.split('=', 1); parts[k] = load(p)
s = pathlib.Path(a.src).read_text('utf8')
for k, v in parts.items():
    s = s.replace(f'@@{k}@@', v)
pathlib.Path(a.out).write_text(s, 'utf8')

bad = []
left = sorted(set(re.findall(r'@@[A-Z_0-9]+@@', s)))
if left: bad.append(f'markers left: {left}')
ext = sorted(set(re.findall(r'''(?:src|href)=["'](https?://[^"']+)|url\(["']?(https?://[^)"']+)''', s)))
if ext: bad.append(f'external files (will fail offline): {ext[:5]}')
if shutil.which('node'):
    for i, js in enumerate(re.findall(r'<script>(.*?)</script>', s, re.S)):
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf8') as f: f.write(js)
        r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True)
        if r.returncode: bad.append(f'script {i} does not parse:\n' + '\n'.join(l[:300] for l in r.stderr.splitlines()[:6]))
print(f'{a.out}: {len(s.encode()) / 1e6:.2f} MB')
if bad: sys.exit('\n'.join(bad))
