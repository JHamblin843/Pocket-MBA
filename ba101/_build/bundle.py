#!/usr/bin/env python3
"""Pack the BA101 site into one self-contained HTML file (data, math fonts and logo inlined),
so it opens straight from a download or an email attachment with no web server."""
import base64, os, re
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SITE, 'dist', 'BA101-pilot.html')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
html = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
kdir = os.path.join(SITE, 'assets', 'katex')
css = open(os.path.join(kdir, 'katex.min.css'), encoding='utf-8').read()
css = re.sub(r',\s*url\(fonts/[^)]+\.(?:woff|ttf)\)\s*format\("[^"]+"\)', '', css)  # keep woff2 only
css = re.sub(r'url\(fonts/([^)]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,' + b64(os.path.join(kdir, 'fonts', m.group(1))) + ')', css)
assert 'url(fonts/' not in css, 'a KaTeX font was not inlined'
link = '<link rel="stylesheet" href="assets/katex/katex.min.css">'
assert html.count(link) == 1
html = html.replace(link, '<style>' + css + '</style>')
logo = 'src="assets/jh-logo.jpg"'
assert html.count(logo) == 1
html = html.replace(logo, 'src="data:image/jpeg;base64,' + b64(os.path.join(SITE, 'assets', 'jh-logo.jpg')) + '"')
def inline(m):
    js = open(os.path.join(SITE, m.group(1)), encoding='utf-8').read()
    js = re.sub(r'</(script)', r'<\\/\1', js, flags=re.I).replace('<!--', '<\\!--')
    return '<script>' + js + '</script>'
html, n = re.subn(r'<script src="(data/[^"]+\.js)"></script>', inline, html)
assert n >= 4, n
assert 'src="assets/' not in html and 'href="assets/' not in html
open(OUT, 'w', encoding='utf-8').write(html)
print(f'bundle: {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB, {n} data files inlined)')
