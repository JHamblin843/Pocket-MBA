#!/usr/bin/env python3
"""BA-TAG build: authored content (content/*.py) -> course data (data/*.js) in the academy's course format,
the same format BA101 uses. It checks every quiz answer, explanation, video, key term and link to another
course, typesets formulas with the pinned local KaTeX, draws the diagrams, then writes data/*.js.
Run:  python3 _build/build.py"""
import random, glob, importlib.util, json, os, re, subprocess, sys, tempfile

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(SITE, '_build')
C = os.path.join(B, 'content')
TMP = tempfile.mkdtemp(prefix='batag-build-')  # scratch space for the formula renderer
os.makedirs(os.path.join(SITE, 'data'), exist_ok=True)


def mod(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(C, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


COURSE = mod('course').COURSE
G = mod('glossary').G
V = mod('videos').V
CHS = {n: mod(f'ch{n}').CH for n in range(1, 10) if os.path.exists(os.path.join(C, f'ch{n}.py'))}
ERR = []
def err(msg): ERR.append(msg)

# ---------------------------------------------------------------- the other academy courses, for "go further" links
# BA101 sits next to this folder; BA201's data is at the academy root (Pocket-MBA) or in ../mba-academy (working copy).
OTHER = {'101': ('BA101', ['../ba101/data']), '201': ('BA201', ['../data', '../mba-academy/data'])}
def load_lessons(dirs):
    for d in dirs:
        files = glob.glob(os.path.join(SITE, d, 'ch*.js'))
        if not files: continue
        out = {}
        for f in files:
            s = open(f, encoding='utf-8').read()
            m = re.search(r'MBA\.ch\[(\d+)\]=', s)
            if not m: continue
            ch = json.loads(s[m.end():s.rstrip().rstrip(';').__len__()])
            out[int(m.group(1))] = {sec['id']: sec['title'] for sec in ch['sections']}
        return out
    return None
LESSONS = {cid: (code, load_lessons(dirs)) for cid, (code, dirs) in OTHER.items()}

# ---------------------------------------------------------------- diagram helpers (same classes as BA101's diagrams)
def x_(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def T(x, y, s, cls='sv-t', anchor='start', size=None, bold=False, halo=False):
    st = f" style='font-size:{size}px'" if size else ''
    c = cls + (' sv-tb' if bold else '') + (' sv-halo' if halo else '')
    a = '' if anchor == 'start' else f" text-anchor='{anchor}'"
    return f"<text x='{x:.1f}' y='{y:.1f}' class='{c}'{a}{st}>{x_(s)}</text>"
def tip(x, y, label, r=11):
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='transparent'><title>{x_(label)}</title></circle>"
def marker(mid):
    return (f"<defs><marker id='{mid}' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='9' markerHeight='9' "
            f"markerUnits='userSpaceOnUse' orient='auto-start-reverse'><path class='ah-path' d='M0 0L10 5L0 10z'/></marker></defs>")
def arrow(x1, y1, x2, y2, mid):
    return f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' class='sv-arrow' marker-end='url(#{mid})'/>"
def bar(x, y, w, h, cls, label):
    return f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='4' class='{cls}'><title>{x_(label)}</title></rect>"

SVGS = mod('diagrams').make(T=T, tip=tip, marker=marker, arrow=arrow, bar=bar, x_=x_) if os.path.exists(os.path.join(C, 'diagrams.py')) else {}

# ---------------------------------------------------------------- formulas
TEX = {}
for n, ch in CHS.items():
    for s in ch['sections']:
        for j, e in enumerate(s.get('equations') or []):
            TEX[f'eq:{n}:{s["id"]}:{j}'] = e['latex']
HTML = {}
if TEX:
    json.dump(TEX, open(f'{TMP}/tex_in.json', 'w'))
    r = subprocess.run(['node', os.path.join(B, 'render_tex.js'), f'{TMP}/tex_in.json', f'{TMP}/tex_out.json'], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    HTML = json.load(open(f'{TMP}/tex_out.json'))
    for k, v in HTML.items():
        if isinstance(v, dict): err(f'KaTeX error in {k}: {v["error"]}')

# ---------------------------------------------------------------- chapters
VBYID, placed, out = {}, {}, {}
for n, ch in CHS.items():
    secs = []
    for s in ch['sections']:
        blocks = []
        for b in s.get('blocks', []):
            t = b['t']
            if t == 'svg':
                if b['id'] not in SVGS: err(f'{s["id"]}: unknown diagram {b["id"]}'); continue
                fn, cap, note = SVGS[b['id']]
                blocks.append({'t': 'svgfig', 'cap': cap, 'svg': fn(), **({'tnote': note} if note else {})})
                continue
            if t == 'see':  # links to lessons in the other courses; titles come from those courses' data
                items = []
                for cid, cn, sid in b['items']:
                    code, les = LESSONS.get(cid, (None, None))
                    if code is None: err(f'{s["id"]}: unknown course {cid}'); continue
                    if les is None: print(f'note: {s["id"]}: {code} data not found, link to {sid} not checked'); title = ''
                    elif sid not in les.get(cn, {}): err(f'{s["id"]}: {code} has no lesson {sid} in chapter {cn}'); continue
                    else: title = les[cn][sid]
                    items.append({'c': cid, 'code': code, 'n': cn, 'id': sid, 'title': title})
                blocks.append({'t': 'see', 'items': items})
                continue
            if t == 'tbl':
                if isinstance(b.get('notes'), str):  # the app expects a list of notes
                    b = dict(b); b['notes'] = [b['notes']]
                ncol = len(b['head'][0]) if b.get('head') else len(b['rows'][0])
                for row in b['rows']:
                    if len(row) != ncol: err(f'{s["id"]}: table "{b.get("cap")}" row has {len(row)} cells, expected {ncol}')
            if t == 'vid':
                if b['id'] not in V: err(f'{s["id"]}: unknown video {b["id"]}')
                elif b['id'] in placed: err(f'video {b["id"]} placed twice')
                else: placed[b['id']] = (n, s['id'])
            blocks.append(b)
        eqs = []
        for j, e in enumerate(s.get('equations') or []):
            e = dict(e); h = HTML.get(f'eq:{n}:{s["id"]}:{j}')
            e['html'] = h if isinstance(h, str) else None
            eqs.append(e)
        checks = []
        for qi, q in enumerate(s.get('check') or []):
            if not (0 <= q['answer'] < len(q['opts'])): err(f'{s["id"]} check {qi}: answer out of range'); continue
            # The program puts the right answer in the same spot almost every time (first for scenarios, second for quiz
            # questions). Shuffle each question's options the same way on every build, so position gives nothing away.
            order = list(range(len(q['opts'])))
            random.Random(f'batag:{s["id"]}:{qi}').shuffle(order)
            q = dict(q, opts=[q['opts'][i] for i in order], answer=order.index(q['answer']))
            checks.append(q)
        s = dict(s, check=checks)
        for qi, q in enumerate(s.get('check') or []):
            if not (0 <= q['answer'] < len(q['opts'])): err(f'{s["id"]} check {qi}: answer out of range')
            if len(set(q['opts'])) != len(q['opts']): err(f'{s["id"]} check {qi}: duplicate options')
            if not q.get('why'): err(f'{s["id"]} check {qi}: no explanation')
        for k in ('takeaways', 'check', 'src'):
            if not s.get(k): err(f'{s["id"]}: missing {k}')
        if not s['check'][0]['q'].startswith('Scenario: '): err(f'{s["id"]}: the first check should be the day\'s scenario')
        sec = {'id': s['id'], 'title': s['title'], 'blocks': blocks, 'quizzes': [],
               'takeaways': s.get('takeaways', []), 'nucor': s.get('nucor'), 'check': s.get('check', []),
               'equations': eqs, 'tables': [], 'visual': None, 'team': s.get('team'), 'src': s.get('src', [])}
        secs.append(sec)
    ids = {s['id'] for s in secs}
    for v in ch.get('extraVocab', []):
        if v.get('section') and v['section'] not in ids: err(f'ch{n} extraVocab {v["term"]}: no section {v["section"]}')
    out[n] = {'n': n, 'title': ch['title'], 'tagline': ch.get('tagline', ''), 'why': ch.get('why', ''),
              'takeaways': ch.get('takeaways', []), 'keyTerms': ch.get('keyTerms', []), 'aliases': {},
              'extraVocab': ch.get('extraVocab', []), 'sections': secs,
              'videos': [b['id'] for s in secs for b in s['blocks'] if b['t'] == 'vid']}
    if [c['n'] for c in COURSE['chapters']].count(n) != 1: err(f'chapter {n} is not in the course map')

# ---------------------------------------------------------------- videos: where each one sits decides its chapter and lesson
for vid, (title, url, vch, vsec, why, length, channel, beyond, nucor) in V.items():
    if vid not in placed: err(f'video {vid} is not placed in any lesson'); continue
    pn, ps = placed[vid]
    if (pn, ps) != (vch, vsec): print(f'note: video {vid} listed for {vsec}, placed in {ps}')
    if not re.match(r'^https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}$', url): err(f'video {vid}: odd url {url}')
    VBYID[vid] = {'title': title, 'channel': channel, 'url': url, 'why': why, 'length': length, 'ch': pn, 'sec': ps, 'beyond': beyond, 'nucor': nucor}

# ---------------------------------------------------------------- glossary
gloss, seen = [], set()
for i, (term, d, ch, key, al) in enumerate(G):
    if term.lower() in seen: err(f'glossary duplicate {term}')
    seen.add(term.lower())
    base = re.sub(r'\s*\([^)]*\)', '', term).strip()
    acr = re.findall(r'\(([A-Z0-9/&\- ]{2,12})\)', term)
    keyIn = set(key)
    for n, c in out.items():
        kts = {k.strip().upper() for k in c['keyTerms']}
        if term.upper() in kts or base.upper() in kts: keyIn.add(n)
    gloss.append({'id': i, 'raw': term.upper(), 'term': term, 'base': base, 'acr': acr, 'def': d,
                  'keyIn': sorted(keyIn), 'aliases': list(al), 'ch': ch})
for n, c in out.items():
    for k in c['keyTerms']:
        if not any(g['raw'] == k.upper() or g['base'].upper() == k.upper() for g in gloss):
            err(f'ch{n} key term {k} not in glossary')

# ---------------------------------------------------------------- write
if ERR:
    print('\n'.join('ERROR ' + e for e in ERR)); sys.exit(1)
def w(name, var, obj):
    with open(os.path.join(SITE, 'data', name), 'w', encoding='utf-8') as f:
        f.write('window.MBA=window.MBA||{};' + var + '=' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';')
for f in glob.glob(os.path.join(SITE, 'data', 'ch*.js')):  # a chapter removed from content leaves no stale file behind
    if int(re.search(r'ch(\d+)\.js$', f).group(1)) not in out: os.remove(f)
w('course.js', 'MBA.course', COURSE)
w('glossary.js', 'MBA.glossary', gloss)
w('videos.js', 'MBA.videos', VBYID)
for n, c in out.items():
    with open(os.path.join(SITE, 'data', f'ch{n}.js'), 'w', encoding='utf-8') as f:
        f.write('window.MBA=window.MBA||{};MBA.ch=MBA.ch||{};MBA.ch[%d]=' % n + json.dumps(c, ensure_ascii=False, separators=(',', ':')) + ';')
nq = sum(len(s['check']) for c in out.values() for s in c['sections'])
nl = sum(len(c['sections']) for c in out.values())
print(f'chapters {sorted(out)} | lessons {nl} | questions {nq} | videos {len(VBYID)} | glossary {len(gloss)} | formulas {len(TEX)} | diagrams {len(SVGS)}')
