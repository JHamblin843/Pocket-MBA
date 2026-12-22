#!/usr/bin/env python3
"""BA101 build: authored content (content/*.py) -> site data files (data/*.js).
Draws the diagrams, typesets formulas with the pinned local KaTeX, expands the glossary,
checks every quiz answer, video, tool and key term, then writes data/*.js."""
import json, re, os, subprocess, sys, importlib.util, tempfile

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(SITE, '_build')
C = os.path.join(B, 'content')
TMP = tempfile.mkdtemp(prefix='ba101build-')  # scratch space for the formula renderer
os.makedirs(os.path.join(SITE, 'data'), exist_ok=True)

def mod(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(C, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

COURSE = mod('course').COURSE
G = mod('glossary').G
V = mod('videos').V
CHS = {}
for n in range(0, 9):
    if os.path.exists(os.path.join(C, f'ch{n}.py')):
        CHS[n] = mod(f'ch{n}').CH
ERR = []
def err(msg): ERR.append(msg)

# ---------------------------------------------------------------- helpers
def x_(s):  # escape text for SVG
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def T(x, y, s, cls='sv-t', anchor='start', size=None, bold=False, halo=False):
    st = f" style='font-size:{size}px'" if size else ''
    c = cls + (' sv-tb' if bold else '') + (' sv-halo' if halo else '')
    a = '' if anchor == 'start' else f" text-anchor='{anchor}'"
    return f"<text x='{x:.1f}' y='{y:.1f}' class='{c}'{a}{st}>{x_(s)}</text>"
def tip(x, y, label, r=11):  # invisible hover target with a native tooltip
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='transparent'><title>{x_(label)}</title></circle>"
def marker(mid):
    return (f"<defs><marker id='{mid}' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='9' markerHeight='9' "
            f"markerUnits='userSpaceOnUse' orient='auto-start-reverse'><path class='ah-path' d='M0 0L10 5L0 10z'/></marker></defs>")
def arrow(x1, y1, x2, y2, mid):
    return f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' class='sv-arrow' marker-end='url(#{mid})'/>"
def money(v, dec=1):
    s = f"{abs(v):,.{dec}f}"
    return ('−' if v < 0 else '+' if v > 0 else '') + '$' + s + 'M'

# ---------------------------------------------------------------- diagrams
def svg_moneyflow():
    mid = 'mf-ah'
    o = [f"<svg viewBox='0 0 640 420'><title>From revenue to profit</title>{marker(mid)}",
         "<g role='img' aria-label='Revenue minus variable costs is MOV. MOV minus fixed costs is DC, the division profit. DC feeds cash generation, return on assets and growth.'>"]
    def box(x, y, w, h, cls, t1, t2, white=False):
        tc = 'sv-tw' if white else 'sv-t'
        return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' class='{cls}'/>" +
                T(x + w / 2, y + 23, t1, tc, 'middle', bold=True, size=16) + T(x + w / 2, y + 42, t2, tc, 'middle', size=13))
    o.append(box(180, 6, 280, 54, 'sv-bl', 'Revenue', 'price per ton × tons shipped'))
    o.append(arrow(320, 62, 320, 121, mid))
    o += [T(334, 82, '− Variable costs', bold=True), T(334, 99, 'scrap, alloys, most of the power', 'sv-tm', size=13), T(334, 115, 'rise with every ton', 'sv-tm', size=13)]
    o.append(box(180, 124, 280, 54, 'sv-g2', 'MOV: margin over variable', 'left to pay the fixed bills'))
    o.append(arrow(320, 180, 320, 239, mid))
    o += [T(334, 200, '− Fixed costs', bold=True), T(334, 217, 'depreciation, base pay, most of the office', 'sv-tm', size=13), T(334, 233, 'the same at 1 ton or 200,000', 'sv-tm', size=13)]
    o.append(box(180, 242, 280, 54, 'sv-g1', 'DC: division contribution', "the division's profit", white=True))
    for cx in (110, 320, 530):
        o.append(arrow(320, 298, cx, 346, mid))
    o.append(box(15, 350, 190, 60, 'sv-box', 'Cash generation', 'once customers pay'))
    o.append(box(225, 350, 190, 60, 'sv-box', 'ROA', 'DC vs the assets tied up'))
    o.append(box(435, 350, 190, 60, 'sv-box', 'Growth', 'reinvest in the business'))
    o.append('</g></svg>')
    return ''.join(o)

def svg_vvgstack():
    x0, x1, vmax = 280, 660, 1400
    X = lambda v: x0 + (x1 - x0) * v / vmax
    rows = [("Revenue (plant price)", 1350, 0, 1350, 's1', "what VVG calls revenue"),
            ("Steel costs", -650, 700, 1350, 's2', "the biggest single cost"),
            ("Other material costs", -100, 600, 700, 's2', "welding wire, paint, dunnage, bolts"),
            ("Other variable costs", -150, 450, 600, 's2', "bonuses and sales commissions"),
            ("Other costs", -100, 350, 450, 's2', "bad-debt, back-charge, ROA accruals"),
            ("Variable contribution", 350, 0, 350, 's1', "left to fill the fixed-cost bucket")]
    top0, rh = 40, 46
    o = ["<svg class='bechart' viewBox='0 0 680 364'><title>One ton at a Vulcraft-Verco division</title>",
         "<g role='img' aria-label='Per ton: revenue 1,350 dollars, minus steel 650, other material 100, other variable 150 and other costs 100, leaves 350 dollars of variable contribution.'>"]
    # legend
    o.append(f"<rect x='{x0}' y='6' width='14' height='14' rx='3' class='f-s1'/>" + T(x0 + 20, 18, "Revenue and what's left", size=13))
    o.append(f"<rect x='{x0 + 190}' y='6' width='14' height='14' rx='3' class='f-s2'/>" + T(x0 + 210, 18, 'Variable costs taken out', size=13))
    bottom = top0 + rh * len(rows)
    for v in range(0, vmax + 1, 200):
        o.append(f"<line x1='{X(v):.1f}' y1='{top0 - 4}' x2='{X(v):.1f}' y2='{bottom}' class='gl'/>")
        o.append(T(X(v), bottom + 18, f"${v:,}", 'sv-tm', 'middle', size=12))
    o.append(f"<line x1='{x0}' y1='{bottom}' x2='{x1}' y2='{bottom}' class='ax'/>")
    o.append(T((x0 + x1) / 2, bottom + 36, '$ per ton', 'sv-tm', 'middle', size=12))
    for i, (name, amt, a, b, cls, ex) in enumerate(rows):
        t = top0 + rh * i
        o.append(T(6, t + 17, name, bold=True))
        o.append(T(266, t + 17, ('−' if amt < 0 else '') + f"${abs(amt):,}", 'sv-t', 'end', bold=True))
        o.append(T(6, t + 34, ex, 'sv-tm', size=12))
        o.append(f"<rect x='{X(a):.1f}' y='{t + 5}' width='{X(b) - X(a):.1f}' height='24' rx='3' class='f-{cls}'><title>{x_(name)}: {('−' if amt < 0 else '')}${abs(amt):,} a ton</title></rect>")
        if i < len(rows) - 1:  # connector at the running total, which is the next bar's right edge
            xs = X(rows[i + 1][3])
            o.append(f"<line x1='{xs:.1f}' y1='{t + 29}' x2='{xs:.1f}' y2='{t + rh + 5}' class='sv-dash'/>")
    o.append('</g></svg>')
    return ''.join(o)

def svg_breakeven():
    x0, x1, tmax = 70, 530, 300.0
    y0, y1, vmax, vmin = 20, 300, 30.0, -20.0
    X = lambda t: x0 + (x1 - x0) * t / tmax
    Y = lambda v: y0 + (y1 - y0) * (vmax - v) / (vmax - vmin)
    FC = 16.0
    o = ["<svg class='bechart' viewBox='0 0 640 360'><title>Decatur's breakeven chart</title>",
         "<g role='img' aria-label='Four profit lines all start at minus 16 million dollars at zero tons. MOV 0 stays flat; MOV 50 reaches minus 1 million at 300,000 tons; MOV 80 breaks even at 200,000 tons; MOV 150 breaks even at about 106,700 tons.'>"]
    o.append(f"<rect x='{x0}' y='{y0}' width='{x1 - x0}' height='{Y(0) - y0:.1f}' class='dc' opacity='.55'/>")
    o.append(f"<rect x='{x0}' y='{Y(0):.1f}' width='{x1 - x0}' height='{y1 - Y(0):.1f}' class='hole' opacity='.55'/>")
    for v in (-20, -10, 10, 20, 30):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='gl'/>")
    for v in (-20, -10, 0, 10, 20, 30):
        o.append(T(x0 - 8, Y(v) + 4, money(v, 0) if v else '$0', 'sv-tm', 'end', size=12))
    for t in range(0, 301, 50):
        o.append(f"<line x1='{X(t):.1f}' y1='{y1}' x2='{X(t):.1f}' y2='{y1 + 5}' class='ax'/>")
        o.append(T(X(t), y1 + 19, '0' if t == 0 else f'{t}K', 'sv-tm', 'middle', size=12))
    o.append(f"<line x1='{x0}' y1='{y1}' x2='{x1}' y2='{y1}' class='ax'/><line x1='{x0}' y1='{y0}' x2='{x0}' y2='{y1}' class='ax'/>")
    o.append(f"<line x1='{x0}' y1='{Y(0):.1f}' x2='{x1}' y2='{Y(0):.1f}' class='zero'/>")
    o.append(T((x0 + x1) / 2, 350, 'Tons shipped in the month', 'sv-tm', 'middle', size=12))
    o.append(f"<text transform='translate(16 {(y0 + y1) / 2:.0f}) rotate(-90)' class='sv-tm' text-anchor='middle' style='font-size:12px'>DC (profit), $ millions</text>")
    o.append(T(x0 + 10, y0 + 16, 'Profit (DC)', 'sv-tm', size=12))
    o.append(T(x0 + 22, Y(0) + 18, 'Loss', 'sv-tm', size=12))
    lines = [(0, "style='stroke:var(--text2)'", 'MOV $0'), (50, "class='o1'", 'MOV $50'), (80, "class='o2'", 'MOV $80'), (150, "class='o3'", 'MOV $150')]
    for mov, cl, lab in lines:
        end = -FC + mov * tmax / 1000
        if 'style' in cl:
            o.append(f"<line x1='{X(0):.1f}' y1='{Y(-FC):.1f}' x2='{X(tmax):.1f}' y2='{Y(end):.1f}' class='ser' {cl}/>")
        else:
            o.append(f"<line x1='{X(0):.1f}' y1='{Y(-FC):.1f}' x2='{X(tmax):.1f}' y2='{Y(end):.1f}' class='ser {cl[7:-1]}'/>")
        o.append(T(x1 + 8, Y(end) + 4, lab, bold=True, size=13))
        o.append(tip(X(tmax), Y(end), f"{lab} a ton at 300,000 tons: DC {money(end)}"))
    # hole bracket and label
    o.append(f"<path d='M{x0 + 14} {Y(0) + 2:.1f}h-6v{Y(-FC) - Y(0) - 4:.1f}h6' class='brk'/>")
    o.append(T(x0 + 20, y1 - 6, 'The hole: −$16M of fixed cost at zero tons', size=13))
    o.append(tip(X(0), Y(-FC), 'Every line starts in the hole: −$16 million at zero tons', r=13))
    # breakeven points
    for mov, cls, lab, ax, ay, anc in ((150, 'o3', '≈106,700 t', -8, -12, 'end'), (80, 'o2', '200,000 t', -8, -12, 'end')):
        bt = FC * 1000 / mov
        o.append(f"<circle cx='{X(bt):.1f}' cy='{Y(0):.1f}' r='5' class='mk {cls}'/>")
        o.append(T(X(bt) + ax, Y(0) + ay, lab, 'sv-t', anc, bold=True, size=13, halo=True))
        o.append(tip(X(bt), Y(0), f"MOV ${mov}: breaks even at {lab.replace('≈', 'about ').replace(' t', ' tons')}"))
    o.append('</g></svg>')
    return ''.join(o)

def svg_ordermix():
    x0, x1, tmax = 70, 560, 240.0
    y0, y1, vmax, vmin = 24, 300, 25.0, -20.0
    X = lambda t: x0 + (x1 - x0) * t / tmax
    Y = lambda v: y0 + (y1 - y0) * (vmax - v) / (vmax - vmin)
    straight = [(0, -16), (220, 19.2)]
    mixed = [(0, -16), (10, -16.6), (75, -10.75), (145, 0.45), (220, 19.2)]
    pts = lambda P: ' '.join(f'{X(t):.1f},{Y(v):.1f}' for t, v in P)
    o = ["<svg class='bechart' viewBox='0 0 640 360'><title>One month, two order mixes</title>",
         "<g role='img' aria-label='Two profit paths over 220,000 tons, both starting at minus 16 million dollars and ending at plus 19.2 million. The straight line at 160 dollars MOV breaks even at 100,000 tons. The actual mix first dips to minus 16.6 million on secondary tons and breaks even at about 142,200 tons.'>"]
    for v in (-20, -10, 10, 20):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='gl'/>")
    for v in (-20, -10, 0, 10, 20):
        o.append(T(x0 - 8, Y(v) + 4, money(v, 0) if v else '$0', 'sv-tm', 'end', size=12))
    for t in range(0, 241, 50):
        o.append(f"<line x1='{X(t):.1f}' y1='{y1}' x2='{X(t):.1f}' y2='{y1 + 5}' class='ax'/>")
        o.append(T(X(t), y1 + 19, '0' if t == 0 else f'{t}K', 'sv-tm', 'middle', size=12))
    o.append(f"<line x1='{x0}' y1='{y1}' x2='{x1}' y2='{y1}' class='ax'/><line x1='{x0}' y1='{y0}' x2='{x0}' y2='{y1}' class='ax'/>")
    o.append(f"<line x1='{x0}' y1='{Y(0):.1f}' x2='{x1}' y2='{Y(0):.1f}' class='zero'/>")
    o.append(T((x0 + x1) / 2, 350, 'Tons shipped in the month', 'sv-tm', 'middle', size=12))
    o.append(f"<text transform='translate(16 {(y0 + y1) / 2:.0f}) rotate(-90)' class='sv-tm' text-anchor='middle' style='font-size:12px'>DC (profit), $ millions</text>")
    # legend
    o.append(f"<line x1='{x0 + 12}' y1='{y0 + 12}' x2='{x0 + 36}' y2='{y0 + 12}' class='ser s1'/>" + T(x0 + 42, y0 + 16, 'Straight line: all tons at $160 MOV', size=13))
    o.append(f"<line x1='{x0 + 12}' y1='{y0 + 32}' x2='{x0 + 36}' y2='{y0 + 32}' class='ser s2'/>" + T(x0 + 42, y0 + 36, 'Actual mix: four groups of orders', size=13))
    o.append(f"<polyline points='{pts(straight)}' class='ser s1'/>")
    o.append(f"<polyline points='{pts(mixed)}' class='ser s2'/>")
    # direct labels
    o.append(T(X(150) - 8, Y(-16 + 0.16 * 150) - 14, 'All orders at $160', bold=True, anchor='end', size=13, halo=True))
    o.append(T(X(112), Y(-10.75 + 0.16 * 37) + 26, 'Actual mix', bold=True, size=13, halo=True))
    # markers
    o.append(f"<circle cx='{X(10):.1f}' cy='{Y(-16.6):.1f}' r='4.5' class='mk s2'/>")
    o.append(T(X(10) + 8, y1 - 8, 'Secondary tons dig deeper first: −$16.6M', size=13))
    o.append(tip(X(10), Y(-16.6), '10,000 secondary tons at −$60: the hole deepens to −$16.6 million'))
    for t, cls, lab, dx, dy, anc in ((100, 's1', '100,000 t', -8, -12, 'end'), (142.1875, 's2', '≈142,200 t', 8, 20, 'start')):
        o.append(f"<circle cx='{X(t):.1f}' cy='{Y(0):.1f}' r='5' class='mk {cls}'/>")
        o.append(T(X(t) + dx, Y(0) + dy, lab, bold=True, anchor=anc, size=13, halo=True))
        o.append(tip(X(t), Y(0), ('Straight line' if cls == 's1' else 'Actual mix') + ' breaks even at ' + lab.replace('≈', 'about ').replace(' t', ' tons')))
    o.append(f"<circle cx='{X(220):.1f}' cy='{Y(19.2):.1f}' r='5' class='mk s1'/>")
    o.append(T(X(220) - 10, Y(19.2) - 12, 'Both end at +$19.2M', bold=True, anchor='end', size=13, halo=True))
    o.append(tip(X(220), Y(19.2), 'Both mixes: 220,000 tons, $35.2 million of MOV, DC +$19.2 million'))
    o.append('</g></svg>')
    return ''.join(o)

def svg_costmodel():
    mid = 'cm-ah'
    o = [f"<svg viewBox='0 0 640 320'><title>How the cost model prices each order</title>{marker(mid)}",
         "<g role='img' aria-label='Twelve months of OA costs, split fixed and variable, are rebuilt for each order from four categories: plant-wide fixed, product-specific variable, non-rolling variable and rolling variable. Together they give each order its cost and MOV.'>"]
    o.append("<rect x='110' y='6' width='420' height='54' rx='10' class='sv-box'/>")
    o.append(T(320, 29, '12 months of OA costs, every dollar', 'sv-t', 'middle', bold=True))
    o.append(T(320, 48, 'split fixed or variable, on a tons-per-week basis', 'sv-t', 'middle', size=13))
    boxes = [(12, 'sv-g2', ('Plant-wide', 'fixed'), ('spread over', 'hot-side tons')),
             (168, 'sv-bl', ('Product-specific', 'variable'), ('scrap, alloys, zinc,', 'priced per order')),
             (324, 'sv-bl', ('Non-rolling', 'variable'), ('by units', 'processed')),
             (480, 'sv-bl', ('Rolling', 'variable'), ('by linear foot:', 'gauge matters'))]
    for x, cls, (a1, a2), (b1, b2) in boxes:
        cx = x + 73
        o.append(arrow(320, 62, cx, 96, mid))
        o.append(f"<rect x='{x}' y='98' width='146' height='110' rx='10' class='{cls}'/>")
        o.append(T(cx, 124, a1, 'sv-t', 'middle', bold=True))
        o.append(T(cx, 142, a2, 'sv-t', 'middle', bold=True))
        o.append(T(cx, 170, b1, 'sv-t', 'middle', size=13))
        o.append(T(cx, 188, b2, 'sv-t', 'middle', size=13))
        o.append(arrow(cx, 210, 320, 252, mid))
    o.append("<rect x='150' y='256' width='340' height='58' rx='10' class='sv-g1'/>")
    o.append(T(320, 280, "Each order's true cost and MOV", 'sv-tw', 'middle', bold=True, size=16))
    o.append(T(320, 300, 'for pricing extras and choosing orders', 'sv-tw', 'middle', size=13))
    o.append('</g></svg>')
    return ''.join(o)

# ---------------------------------------------------------------- Chapters 1 and 3 diagrams
def aria(s):
    return x_(s).replace("'", '&#39;')

def lines_at(x, y, L, cls='sv-t', anchor='middle', size=13, lh=16, bold=False):
    """Text lines vertically centred on y."""
    y0 = y - (len(L) - 1) * lh / 2 + size * 0.36
    return ''.join(T(x, y0 + i * lh, s, cls, anchor, size=size, bold=bold) for i, s in enumerate(L))

def svg_twopaths():
    rows = [
        ('1889', ['Sparrows Point makes its first steel'], []),
        ('1905', [], ['REO Motor Company is formed; it', 'later evolves into Nuclear Corporation']),
        ('1916', ['Bethlehem Steel buys the plant'], []),
        ('1940s–50s', ["World's largest steelmaking capacity"], []),
        ('1956', ['30,000 workers; 11 of the 18', 'highest-paid US executives'], []),
        ('1962', [], ['Buys Vulcraft and hires Ken Iverson']),
        ('1969', [], ['First mini mill: Darlington, SC']),
        ('1989', [], ['Crawfordsville bets on thin-slab sheet']),
        ('1996', [], ['Berkeley opens; Nucor soon passes', 'Bethlehem as No. 2 US steelmaker']),
        ('Early 2000s', ['Bethlehem goes bankrupt'], ['Decatur joins Nucor (2002)']),
        ('2012', ['Sold for $72 million, then', 'torn down for scrap'], ['Nucor teammates later help', 'tear it down']),
        ('2020', [], ['New mission, with the challenge to be', "the world's safest steel company"]),
        ('Today', ['Bethlehem Steel no longer exists'], ['About 33,000 teammates']),
    ]
    top, dy = 64, 36
    H = top + dy * (len(rows) - 1) + 28
    lab = ('A timeline in two columns, not to scale. Sparrows Point: first steel in 1889; bought by Bethlehem Steel in 1916; '
           'the largest steelmaking capacity in the world in the 1940s and 1950s; 30,000 workers in 1956; Bethlehem bankrupt in the early 2000s; '
           'sold for 72 million dollars in 2012 and torn down for scrap; Bethlehem Steel no longer exists. Nucor: REO Motor Company formed in 1905; '
           'Vulcraft and Ken Iverson in 1962; first mini mill in 1969; Crawfordsville in 1989; passes Bethlehem as No. 2 after Berkeley opens in 1996; '
           'Decatur joins in 2002; new mission in 2020; about 33,000 teammates today.')
    o = [f"<svg viewBox='0 0 640 {H}' style='max-height:none'><title>Two paths: Sparrows Point and Nucor</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(258, 24, 'Bethlehem Steel: Sparrows Point', 'sv-t', 'end', bold=True, size=14))
    o.append(T(382, 24, 'Nucor', 'sv-t', bold=True, size=14))
    o.append(f"<line x1='320' y1='38' x2='320' y2='{H - 10}' class='sv-line' style='opacity:.4'/>")
    for i, (yr, L, R) in enumerate(rows):
        y = top + i * dy
        o.append(f"<rect x='278' y='{y - 11}' width='84' height='22' rx='11' class='sv-box'/>")
        o.append(T(320, y + 4.3, yr, 'sv-t', 'middle', bold=True, size=12))
        if L:
            o.append(f"<circle cx='268' cy='{y}' r='4.5' class='ah-path'/>")
            o.append(lines_at(258, y, L, 'sv-t', 'end', size=13, lh=15))
        if R:
            o.append(f"<circle cx='372' cy='{y}' r='4.5' class='sv-dot'/>")
            o.append(lines_at(382, y, R, 'sv-t', 'start', size=13, lh=15))
    o.append('</g></svg>')
    return ''.join(o)

def svg_focus():
    mid = 'fo-ah'
    lab = ('Before: a mission statement, slogans, the Nucor Way, eleven leadership competencies, division strategies, scorecards, '
           'and 7 initiatives with 32 sub-bullets. In October 2011 Decatur cut it to three, in this order: 1, be the safest; '
           '2, be the most profitable; 3, develop our team.')
    o = [f"<svg viewBox='0 0 640 262'><title>From clutter to focus at Decatur</title>{marker(mid)}",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(20, 22, "Before: all of this, and it wasn't working", 'sv-tm', size=13))
    tags = [('Mission statement', 20, 38, 'sv-box'), ('Slogans', 166, 38, 'sv-box'),
            ('The Nucor Way', 34, 78, 'sv-box'), ('Scorecards', 156, 78, 'sv-box'),
            ('11 leadership competencies', 20, 118, 'sv-box'),
            ('Division strategies', 40, 158, 'sv-box'),
            ('7 initiatives, 32 sub-bullets', 20, 198, 'sv-warn')]
    for s, x, y, cls in tags:
        w = round(len(s) * 6.7 + 22)
        o.append(f"<rect x='{x}' y='{y}' width='{w}' height='30' rx='15' class='{cls}'/>")
        o.append(T(x + w / 2, y + 19.5, s, 'sv-t', 'middle', size=13))
    o.append(T(306, 124, 'October 2011:', 'sv-tm', 'middle', size=12))
    o.append(T(306, 139, 'cut to three', 'sv-tm', 'middle', size=12))
    o.append(arrow(262, 152, 352, 152, mid))
    o.append(T(372, 22, "After: Decatur's strategic intent", 'sv-tm', size=13))
    for i, s in enumerate(['Be the safest', 'Be the most profitable', 'Develop our team']):
        y = 36 + i * 66
        o.append(f"<rect x='372' y='{y}' width='250' height='52' rx='10' class='sv-g3'/>")
        o.append(f"<circle cx='398' cy='{y + 26}' r='15' class='sv-g1'/>")
        o.append(T(398, y + 31.5, str(i + 1), 'sv-tw', 'middle', bold=True, size=15))
        o.append(T(424, y + 31, s, 'sv-t', bold=True, size=15))
    o.append(T(497, 246, 'In that order: safety first, every time.', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_delays():
    data = [('Plant', 67217, 'Plant'), ('Caster', 47472, 'Caster'), ('Hot mill', 32816, 'Hot mill'),
            ('EAF', 21279, 'EAF (electric arc furnace)'), ('Schedule', 18719, 'Schedule'),
            ('Engineering', 4859, 'Engineering'), ('LMF', 3778, 'LMF (ladle metallurgy furnace)'),
            ('Environmental', 1891, 'Environmental'), ('Unassigned', 546, 'Unassigned')]
    x0, xm, vmax = 128, 470, 70000
    X = lambda m: x0 + (xm - x0) * m / vmax
    top, rh, bh = 40, 28, 18
    yb = top + rh * len(data)
    H = yb + 44
    lab = ('Horizontal bars of delay minutes on the hot side, January 1 to September 10, 2015, each minute valued at 420 dollars. '
           'Plant 67,217 minutes, 28.2 million dollars; Caster 47,472, 19.9 million; Hot mill 32,816, 13.8 million; EAF 21,279, 8.9 million; '
           'Schedule 18,719, 7.9 million, which may not cost any MOV; Engineering 4,859; LMF 3,778; Environmental 1,891; Unassigned about 546. '
           'Total 198,577 minutes, 83.4 million dollars, an upper bound.')
    o = [f"<svg class='bechart' viewBox='0 0 640 {H}'><title>Hot-side delay minutes by area, January 1 to September 10, 2015</title>",
         "<defs><pattern id='dl-hatch' patternUnits='userSpaceOnUse' width='6' height='6' patternTransform='rotate(45)'>"
         "<rect width='6' height='6' style='fill:var(--surface)'/><line x1='1.5' y1='0' x2='1.5' y2='6' style='stroke:var(--o2);stroke-width:3'/></pattern></defs>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(x0, 20, 'Total: 198,577 minutes × $420 = $83,402,340 (an upper bound)', 'sv-t', bold=True, size=13))
    for v in (0, 20000, 40000, 60000):
        o.append(f"<line x1='{X(v):.1f}' y1='{top - 6}' x2='{X(v):.1f}' y2='{yb}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), yb + 16, f'{v:,}', 'sv-tm', 'middle', size=12))
    o.append(T((x0 + xm) / 2, yb + 36, 'Delay minutes', 'sv-tm', 'middle', size=12))
    for i, (lab_, m, full) in enumerate(data):
        yc = top + rh * i + rh / 2
        y = yc - bh / 2
        w = X(m) - x0
        r = min(4.0, w / 2)
        d = (f"M{x0} {y:.1f}h{w - r:.2f}a{r:.2f} {r:.2f} 0 0 1 {r:.2f} {r:.2f}v{bh - 2 * r:.2f}"
             f"a{r:.2f} {r:.2f} 0 0 1 -{r:.2f} {r:.2f}h-{w - r:.2f}z")
        if lab_ == 'Unassigned':
            tt = 'Unassigned: about 546 minutes (0.3% of the total; minutes worked out from the slide total)'
            val = '≈546 min'
        else:
            tt = f'{full}: {m:,} minutes × $420 = ${m * 420:,}'
            val = f'{m:,} min · ${m * 420 / 1e6:.1f}M'
        if lab_ == 'Schedule':
            o.append(f"<path d='{d}' fill='url(#dl-hatch)' style='stroke:var(--o2);stroke-width:1.5'><title>{x_(tt + '. With no orders to run, these minutes may not cost any MOV.')}</title></path>")
            val += ' · may not cost MOV'
        else:
            o.append(f"<path d='{d}' class='f-o2'><title>{x_(tt)}</title></path>")
        o.append(T(x0 - 8, yc + 4.5, lab_, 'sv-t', 'end', size=13))
        o.append(T(X(m) + 6, yc + 4.5, val, 'sv-t', size=12, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

def _hbar(xa, xb, y, h, cls_or_style, title, round_end=False):
    w = max(xb - xa, 0.8)
    if round_end and w > 8:
        r = 4
        d = f"M{xa:.2f} {y}h{w - r:.2f}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 -{r} {r}h-{w - r:.2f}z"
        return f"<path d='{d}' {cls_or_style}><title>{x_(title)}</title></path>"
    return f"<rect x='{xa:.2f}' y='{y}' width='{w:.2f}' height='{h}' {cls_or_style}><title>{x_(title)}</title></rect>"

def svg_coilladder():
    x0, k = 150, 0.45
    X = lambda v: x0 + v * k
    prime = [('Hot band made', 544, 0), ('Pickled', 26, 0), ('Tandem mill', 26, 0), ('Galvanized and finished', 103, 0), ('SG&A', 26, 0)]
    remade = [('Hot band made', 544, 0), ('Pickled', 26, 0), ('Tandem mill, where it is wrecked', 26, 0),
              ('Moved and cut up for scrap', 50, 1), ('Second hot band', 150, 1), ('Second pickling', 26, 1),
              ('Second tandem mill', 26, 1), ('Galvanized and finished', 103, 0), ('SG&A', 26, 0)]
    lab = ('Two stacked bars of cost per ton. The coil made prime the first time builds up to 725 dollars a ton, 75 dollars under the 800 dollar price. '
           'The coil wrecked at the tandem mill and remade builds up to 977 dollars, 177 dollars over the price. '
           'The four extra steps of scrapping and redoing it add 252 dollars a ton, exactly the gap between the two coils.')
    o = ["<svg class='bechart' viewBox='0 0 640 214'><title>Cost per ton of a prime coil and a remade coil</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    # legend
    o.append("<rect x='150' y='3' width='12' height='12' rx='2' class='f-s1'/>" + T(168, 14, 'Done once', 'sv-t', size=12))
    o.append("<rect x='246' y='3' width='12' height='12' rx='2' class='f-s2'/>" + T(264, 14, 'Only because it was remade', 'sv-t', size=12))
    for v in range(0, 1001, 200):
        o.append(f"<line x1='{X(v):.1f}' y1='36' x2='{X(v):.1f}' y2='160' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), 196, f'${v:,}', 'sv-tm', 'middle', size=12))
    o.append(T(X(500), 212, 'Cost per ton, built up step by step', 'sv-tm', 'middle', size=12))
    for coil, steps, y, total, name, sub in (('Prime coil', prime, 40, 725, 'Prime the first time', 'Cost $725 a ton'),
                                             ('Remade coil', remade, 114, 977, 'Wrecked and remade', 'Cost $977 a ton')):
        o.append(T(140, y + 13, name, 'sv-t', 'end', bold=True, size=13))
        o.append(T(140, y + 29, sub, 'sv-tm', 'end', size=12))
        cum = 0
        for j, (step, inc, extra) in enumerate(steps):
            a, b = cum, cum + inc
            cum = b
            cls = "class='f-s2'" if extra else "class='f-s1'"
            ttl = f'{coil}: {step}, ${b:,} a ton' if j == 0 else f'{coil}: {step}, +${inc} (now ${b:,} a ton)'
            xa = X(a) + (0 if j == 0 else 1)
            xb = X(b) - (0 if j == len(steps) - 1 else 1)
            o.append(_hbar(xa, xb, y, 34, cls, ttl, round_end=(j == len(steps) - 1)))
    # profit gap on the prime coil
    o.append(f"<rect x='{X(725) + 1:.2f}' y='40' width='{X(800) - X(725) - 1:.2f}' height='34' class='dc'><title>Prime coil: $800 − $725 = +$75 a ton of profit</title></rect>")
    o.append(T((X(725) + X(800)) / 2, 61.5, '+$75', 'sv-t', 'middle', bold=True, size=12))
    o.append(T(X(977) + 6, 135.5, '−$177', 'sv-t', bold=True, size=12))
    o.append(tip(X(977), 131, 'Remade coil: $800 − $977 = −$177 a ton', r=12))
    # price line
    o.append(f"<line x1='{X(800):.1f}' y1='26' x2='{X(800):.1f}' y2='160' class='zero' style='stroke-dasharray:5 4'/>")
    o.append(T(X(800), 24, 'Price: $800 a ton', 'sv-t', 'middle', bold=True, size=12, halo=True))
    # wreck marker and the doing-it-twice bracket
    o.append(f"<line x1='{X(596):.1f}' y1='99' x2='{X(596):.1f}' y2='112' class='brk'/>")
    o.append(T(X(596) - 5, 104, 'Wrecked at the tandem mill', 'sv-tm', 'end', size=12, halo=True))
    o.append(f"<path d='M{X(596):.1f} 153v6h{X(848) - X(596):.1f}v-6' class='brk'/>")
    o.append(T((X(596) + X(848)) / 2, 176, 'Doing it twice: +$252 a ton', 'sv-t', 'middle', bold=True, size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_circle():
    mid = 'cl-ah'
    lab = ('Left, the Circle of Life, a loop: we keep our costs low and our quality and delivery good, so we have an ability to sell more, '
           'so we take more orders, so we have higher production, bonus and profits, which keeps costs low. '
           'Right, the Death Spiral: we have higher costs or bad quality or delivery, so we have less ability to take orders, '
           'so we take less orders, so we produce less and have lower bonus and less profit, which pushes costs higher still.')
    o = [f"<svg viewBox='0 0 640 292'><title>The Circle of Life and the Death Spiral</title>{marker(mid)}",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(168, 20, 'The Circle of Life', 'sv-t', 'middle', bold=True, size=15))
    boxes = [(6, 38, ['We keep our costs low', 'and our quality and', 'delivery good']),
             (182, 38, ['We have an ability', 'to sell more']),
             (182, 184, ['We take more orders']),
             (6, 184, ['We have higher', 'production, bonus,', '& profits'])]
    for x, y, L in boxes:
        o.append(f"<rect x='{x}' y='{y}' width='148' height='74' rx='10' class='sv-g3'/>")
        o.append(lines_at(x + 74, y + 37, L, 'sv-t', 'middle', size=13, lh=16))
    o.append(arrow(156, 75, 179, 75, mid))
    o.append(arrow(256, 114, 256, 181, mid))
    o.append(arrow(180, 221, 157, 221, mid))
    o.append(arrow(80, 182, 80, 115, mid))
    o.append(f"<line x1='343' y1='14' x2='343' y2='280' style='stroke:var(--line);stroke-width:1'/>")
    o.append(T(490, 20, 'The Death Spiral', 'sv-t', 'middle', bold=True, size=15))
    dboxes = [['We have higher costs or', 'bad quality/delivery'], ['We have less ability to take orders'],
              ['We take less orders'], ['We produce less, have lower', 'bonus, and less profit']]
    for i, L in enumerate(dboxes):
        y = 36 + i * 64
        o.append(f"<rect x='362' y='{y}' width='256' height='44' rx='10' class='sv-warn'/>")
        o.append(lines_at(490, y + 22, L, 'sv-t', 'middle', size=13, lh=16))
        if i < 3:
            o.append(arrow(490, y + 46, 490, y + 62, mid))
    o.append(f"<path d='M620 250C638 250 638 58 621 58' class='sv-dash' marker-end='url(#{mid})'/>")
    o.append('</g></svg>')
    return ''.join(o)


# ---------------------------------------------------------------- Chapter 4 diagrams
def _vbar(x, ybase, ytop, w, cls, title, r=3.0):
    h = ybase - ytop
    r = min(r, h / 2) if h > 0 else 0
    d = (f"M{x:.2f} {ybase:.2f}V{ytop + r:.2f}a{r:.2f} {r:.2f} 0 0 1 {r:.2f} {-r:.2f}h{w - 2 * r:.2f}"
         f"a{r:.2f} {r:.2f} 0 0 1 {r:.2f} {r:.2f}V{ybase:.2f}z")
    return f"<path d='{d}' {cls}><title>{x_(title)}</title></path>"

def _hbar_left(xa, xb, y, h, cls, title, r=4.0):  # bar whose rounded end is on the left (a negative value)
    w = max(xb - xa, 0.8)
    r = min(r, w / 2, h / 2)
    d = (f"M{xb:.2f} {y:.2f}h{-(w - r):.2f}a{r:.2f} {r:.2f} 0 0 0 {-r:.2f} {r:.2f}v{h - 2 * r:.2f}"
         f"a{r:.2f} {r:.2f} 0 0 0 {r:.2f} {r:.2f}h{w - r:.2f}z")
    return f"<path d='{d}' {cls}><title>{x_(title)}</title></path>"

def svg_button():
    mid = 'bt-ah'
    effects = [('Creates a bill of lading we can print', 'the shipping paperwork that goes with the coil'),
               ('Removes the coil from inventory', 'its standard cost leaves inventory and the balance sheet'),
               ('Charges that value to cost of sales-standard', "the coil's cost lands on this month's OA"),
               ('Invoices the coil to the customer', 'the cash comes weeks later'),
               ('Recognizes revenue for the sales order', "the revenue lands on this month's OA, with its cost")]
    lab = ('Hitting the button to bill out a coil does five things at once: ' +
           '; '.join(f'{i + 1}, {a[0].lower() + a[1:]}' for i, (a, b) in enumerate(effects)) + '.')
    o = [f"<svg viewBox='0 0 640 290'><title>What happens when you hit the button</title>{marker(mid)}",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    for i, (a, b) in enumerate(effects):
        y = 8 + i * 57
        o.append(arrow(186, 144, 244, y + 22, mid))
        o.append(f"<rect x='248' y='{y}' width='384' height='44' rx='8' class='sv-g3'/>")
        o.append(T(262, y + 19, f'{i + 1}. {a}', 'sv-t', bold=True, size=13))
        o.append(T(277, y + 36, b, 'sv-tm', size=12))
    o.append("<rect x='8' y='108' width='176' height='72' rx='10' class='sv-g1'/>")
    o.append(T(96, 139, 'Hit the button', 'sv-tw', 'middle', bold=True, size=16))
    o.append(T(96, 159, 'bill out the coil', 'sv-tw', 'middle', size=13))
    o.append('</g></svg>')
    return ''.join(o)

def svg_stdchain():
    rows = [('Melt shop', 'melts scrap and casts slabs', 0, 475, 'slabs'),
            ('Hot mill', 'rolls slabs into hot band', 475, 500, 'hot band (HRB)'),
            ('Pickle line', 'cleans and oils the band', 500, 510, 'pickled band (HRPO)'),
            ('Tandem mill', 'cold-rolls it to full hard', 510, 540, 'full hard (CRFH)'),
            ('Galvanizing line', 'coats it with zinc', 540, 625, None)]
    x0, k = 252, 0.44
    X = lambda v: x0 + v * k
    top, rh, bh = 34, 60, 24
    lab = ('Standard value per ton as steel moves through the mill. The melt shop sells slabs at 475 dollars. The hot mill buys at 475 and sells hot band at 500, adding 25. '
           'The pickle line buys at 500 and sells at 510, adding 10. The tandem mill buys at 510 and sells full hard at 540, adding 30. '
           'The galvanizing line buys at 540 and puts galvanized coil into inventory at 625, adding 85, because zinc is added.')
    o = [f"<svg class='bechart' viewBox='0 0 640 352'><title>Each department buys and sells at standard</title>{marker('sc-ah')}",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{x0}' y='6' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 17, 'Standard value it buys', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 170}' y='6' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 188, 17, 'Value it adds', 'sv-t', size=12))
    o.append(f"<line x1='{x0}' y1='{top - 4}' x2='{x0}' y2='{top + rh * 4 + 46}' class='ax'/>")
    for i, (unit, sub, buy, sell, prod) in enumerate(rows):
        y = top + rh * i
        yc = y + 21
        o.append(f"<rect x='8' y='{y}' width='200' height='42' rx='8' class='sv-box'/>")
        o.append(T(20, y + 18, unit, 'sv-t', bold=True, size=14))
        o.append(T(20, y + 34, sub, 'sv-tm', size=12))
        if buy:
            o.append(_hbar(X(0), X(buy), yc - bh / 2, bh, "class='f-s1'", f'{unit} buys at a ${buy} standard'))
            o.append(_hbar(X(buy) + 1, X(sell), yc - bh / 2, bh, "class='f-s2'", f'{unit} adds ${sell - buy}: it sells at ${sell}', round_end=True))
            o.append(T(X(sell) + 6, yc + 4.5, f'${sell} (+${sell - buy})', 'sv-t', bold=True, size=13))
        else:
            o.append(_hbar(X(0), X(sell), yc - bh / 2, bh, "class='f-s2'", f'{unit} sells slabs at a ${sell} standard: scrap plus melting and casting', round_end=True))
            o.append(T(X(sell) + 6, yc + 4.5, f'${sell}', 'sv-t', bold=True, size=13))
        if prod:
            o.append(arrow(108, y + 43, 108, y + rh - 1, 'sc-ah'))
            o.append(T(118, y + 55, prod, 'sv-tm', size=12))
    o.append(T(20, top + rh * 5 + 4, 'Galvanized coil goes into finished-goods inventory at its $625 standard.', 'sv-t', size=13))
    o.append('</g></svg>')
    return ''.join(o)

def svg_costover():
    data = [('Melting and casting', 38.27, '$83,603,428'), ('Hot mill', 8.51, '$18,594,883'),
            ('Pickle line', 10.37, '$22,651,365'), ('Tandem mill', -1.67, 'a $3,653,772 credit'),
            ('Temper', 2.35, '$5,125,314'), ('Annealing', 2.22, '$4,851,543'),
            ('Galvanizing', 4.56, '$9,968,814')]
    vmin, vmax = -5, 45
    x0, x1 = 170, 600
    X = lambda v: x0 + (x1 - x0) * (v - vmin) / (vmax - vmin)
    top, rh, bh = 40, 30, 18
    yb = top + rh * len(data)
    lab = ('Horizontal bars of cost over standard per ton shipped, Decatur 2013: melting and casting 38.27 dollars, hot mill 8.51, pickle line 10.37, '
           'tandem mill minus 1.67, a credit, temper 2.35, annealing 2.22, galvanizing 4.56. Total 64.61 dollars a ton, 141.1 million dollars.')
    o = ["<svg class='bechart' viewBox='0 0 640 300'><title>Cost over standard by department, Decatur 2013</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(x0, 20, 'Total: $64.61 a ton, $141.1 million for the year', 'sv-t', bold=True, size=13))
    for v in (0, 10, 20, 30, 40):
        o.append(f"<line x1='{X(v):.1f}' y1='{top - 6}' x2='{X(v):.1f}' y2='{yb}' class='{'zero' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), yb + 16, f'${v}', 'sv-tm', 'middle', size=12))
    o.append(T((x0 + x1) / 2, yb + 36, 'Cost over standard, $ per ton shipped', 'sv-tm', 'middle', size=12))
    for i, (unit, v, tot) in enumerate(data):
        yc = top + rh * i + rh / 2
        y = yc - bh / 2
        ttl = f'{unit}: ${abs(v):.2f} a ton ' + ('under standard, ' if v < 0 else 'over standard, ') + tot + ' for 2013'
        o.append(T(x0 - 10, yc + 4.5, unit, 'sv-t', 'end', size=13))
        if v >= 0:
            o.append(_hbar(X(0), X(v), y, bh, "class='f-s1'", ttl, round_end=True))
            o.append(T(X(v) + 6, yc + 4.5, f'${v:.2f}', 'sv-t', size=12, halo=True))
        else:
            o.append(_hbar_left(X(v), X(0) - 1, y, bh, "style='fill:var(--ok)'", ttl))
            o.append(T(X(0) + 6, yc + 4.5, f'−${abs(v):.2f}, a credit', 'sv-t', size=12, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

def svg_yieldflow():
    groups = [('Hot side', [('EAF', 182, 167, 'avg ~92.16%', 'Electric arc furnace: 182 tons of scrap in, 167 tons of liquid steel out, 15 tons lost (91.8% on this heat; the slide shows an average of about 92.16%). The first yield loss on the OA.'),
                            ('LMF', 167, 167, 'not calculated', 'Ladle metallurgy furnace: 167 tons in, 167 out. Yield is not calculated on the OA.'),
                            ('Caster', 167, 165, '98.75% fixed', 'Caster: 167 tons of liquid steel in, 165 tons of slab out, 2 tons lost, at a fixed 98.75% yield.'),
                            ('Hot mill', 165, 163, '98.75% fixed', 'Hot mill: 165 tons of slab in, 163 tons of hot band out, 2 tons lost, at a fixed 98.75% yield.')]),
              ('Cold side', [('Pickle line', 163, 154, 'avg ~94.65%', 'Pickle line: 163 tons in, 154 out, 9 tons lost (average yield about 94.65%).'),
                             ('Tandem mill', 154, 153, 'avg ~99.15%', 'Tandem mill: 154 tons in, 153 out, 1 ton lost (average yield about 99.15%).'),
                             ('Galvanizing line', 153, 152, 'avg ~96.86%', 'Galvanizing line: 153 tons in, 152 out on the slide, which also prints a 5-ton loss. The two do not match; see the study note.')])]
    xb0, xb1, tmax = 372, 600, 16
    X = lambda t: xb0 + (xb1 - xb0) * t / tmax
    lab = ('One heat of 182 net tons of scrap through the galvanizing route, with the tons lost at each unit: EAF 15, LMF 0, caster 2, hot mill 2, '
           'pickle line 9, tandem mill 1, galvanizing line 1. 152 tons of galvanized coil come out: 30 tons lost, 23,730 dollars of revenue at 791 dollars a ton.')
    o = ["<svg class='bechart' viewBox='0 0 640 322'><title>Where one heat's steel goes: 182 tons in, 152 out</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    for xx, h, anc in ((12, 'Unit', 'start'), (148, 'Tons in → out', 'start'), (246, 'Yield on the slide', 'start'), (xb0, 'Tons lost', 'start')):
        o.append(T(xx, 16, h, 'sv-tm', anc, bold=True, size=12))
    y = 26
    rows_y = []
    rh, bh = 28, 16
    body = []
    for gname, rows in groups:
        y += 16
        body.append(T(12, y, gname.upper(), 'sv-tm', bold=True, size=11))
        y += 6
        for unit, tin, tout, ylab, ttl in rows:
            yc = y + rh / 2
            rows_y.append(yc)
            loss = tin - tout
            body.append(T(12, yc + 4.5, unit, 'sv-t', bold=True, size=13))
            body.append(T(148, yc + 4.5, f'{tin} → {tout}', 'sv-t', size=13))
            body.append(T(246, yc + 4.5, ylab, 'sv-tm', size=12))
            if loss:
                body.append(_hbar(X(0), X(loss), yc - bh / 2, bh, "class='f-s2'", ttl, round_end=True))
            else:
                body.append(tip(X(0) + 8, yc, ttl, r=9))
            lbl = f'{loss} t' + (' (slide prints 5)' if unit == 'Galvanizing line' else '')
            body.append(T(X(loss) + 6, yc + 4.5, lbl, 'sv-t', size=12, halo=True))
            y += rh
    ybot = y + 4
    for t in (0, 5, 10, 15):
        o.append(f"<line x1='{X(t):.1f}' y1='36' x2='{X(t):.1f}' y2='{ybot}' class='{'ax' if t == 0 else 'gl'}'/>")
        o.append(T(X(t), ybot + 15, f'{t}', 'sv-tm', 'middle', size=12))
    o += body
    o.append(T(12, ybot + 42, '182 tons in → 152 tons out: 30 tons lost × $791 a ton = $23,730 of revenue', 'sv-t', bold=True, size=13))
    o.append('</g></svg>')
    return ''.join(o)

def svg_depr():
    cur = {2002: 0.98, 2003: 10.3, 2004: 19.7, 2005: 24.2, 2006: 26.3, 2007: 28.6, 2008: 29.4, 2009: 33.7, 2010: 44.3,
           2011: 47.2, 2012: 50.8, 2013: 51.1, 2014: 51.3, 2015: 48.1, 2016: 38.5, 2017: 34.8, 2018: 31.2, 2019: 27.9,
           2020: 26.2, 2021: 18.4, 2022: 17.3, 2023: 10.3, 2024: 5.9, 2025: 4.2, 2026: 3.4, 2027: 2.2}
    add = {2016: 3.0}
    add.update({yy: 3.1 for yy in range(2017, 2021)})
    add.update({yy: 2.8 for yy in range(2021, 2028)})
    yrs = sorted(cur)
    x0, x1 = 64, 626
    cw = (x1 - x0) / len(yrs)
    bw = 15
    yb, yt, vmax = 262, 48, 60
    Y = lambda v: yb - (yb - yt) * v / vmax
    lab = ('Columns of Decatur depreciation by year, 2002 to 2027, in millions of dollars, from a schedule prepared about 2015. It climbs from about 1 million in 2002 '
           'to a peak of 51.3 million in 2014, then falls for the assets already owned: 38.5 million in 2016, 26.2 million in 2020 and 2.2 million in 2027. '
           'Committed new projects add about 3 million a year from 2016.')
    o = ["<svg class='bechart' viewBox='0 0 640 300'><title>Decatur's depreciation schedule, 2002–2027</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{x0}' y='6' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 17, 'Assets already owned', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 168}' y='6' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 186, 17, 'Committed new projects (about)', 'sv-t', size=12))
    for v in (0, 20, 40, 60):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(x0 - 8, Y(v) + 4, '$0' if v == 0 else f'${v}M', 'sv-tm', 'end', size=12))
    for i, yy in enumerate(yrs):
        x = x0 + cw * i + (cw - bw) / 2
        c = cur[yy]
        a = add.get(yy, 0)
        if a:
            o.append(f"<rect x='{x:.2f}' y='{Y(c):.2f}' width='{bw}' height='{yb - Y(c):.2f}' class='f-s1'><title>{x_(f'{yy}: ${c:g} million for assets already owned')}</title></rect>")
            o.append(_vbar(x, Y(c) - 2, Y(c + a) - 2, bw, "class='f-s2'", f'{yy}: about ${a:g} million more for committed new projects'))
        else:
            o.append(_vbar(x, yb, Y(c), bw, "class='f-s1'", f'{yy}: ${c:g} million'))
        if yy in (2002, 2007, 2012, 2017, 2022, 2027):
            o.append(T(x + bw / 2, yb + 16, str(yy), 'sv-tm', 'middle', size=12))
    xp = x0 + cw * yrs.index(2014) + cw / 2
    o.append(T(xp + 10, Y(51.3) - 7, '$51.3M peak (2014)', 'sv-t', 'end', bold=True, size=12, halo=True))
    xs = x0 + cw * yrs.index(2016)
    o.append(f"<line x1='{xs:.1f}' y1='{yt - 14}' x2='{xs:.1f}' y2='{yb}' class='sv-dash'/>")
    o.append(T(xs + 6, yt - 4, 'The years ahead, as of about 2015 →', 'sv-tm', size=12))
    o.append(T((x0 + x1) / 2, yb + 30, 'Depreciation a year, $ millions', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_tonwater():
    steps = [('Revenue', 'net sales + freight revenue', 695.18),
             ('Cost of sales at standard', 'standard value of what shipped', -546.25),
             ('Cost over standard', "units' actual minus standard", -64.61),
             ('SG&A', 'plant-wide costs', -23.07),
             ('Freight expense', 'getting it to customers', -19.86),
             ('DC', 'division contribution', 41.40)]
    x0, k = 214, 0.5
    X = lambda v: x0 + v * k
    top, rh, bh = 34, 40, 22
    yb = top + rh * len(steps)
    lab = ('Waterfall of one ton shipped at Decatur in 2013: revenue 695.18 dollars, minus cost of sales at standard 546.25, minus cost over standard 64.61, '
           'minus SG&A 23.07, minus freight expense 19.86, leaves DC of 41.40 dollars a ton, about 6 percent of revenue.')
    o = ["<svg class='bechart' viewBox='0 0 640 318'><title>One ton shipped, from revenue to DC (Decatur, 2013)</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(x0, 18, 'Of every $695.18 of revenue a ton, $41.40 was left as DC: about 6%', 'sv-t', bold=True, size=13))
    for v in (0, 200, 400, 600):
        o.append(f"<line x1='{X(v):.1f}' y1='{top - 6}' x2='{X(v):.1f}' y2='{yb}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), yb + 16, f'${v}', 'sv-tm', 'middle', size=12))
    o.append(T(X(350), yb + 36, '$ per ton shipped, Decatur 2013 full year', 'sv-tm', 'middle', size=12))
    run = 0.0
    prev_x = None
    for i, (name, sub, v) in enumerate(steps):
        y = top + rh * i + (rh - bh) / 2
        yc = y + bh / 2
        o.append(T(x0 - 10, yc - 1, name, 'sv-t', 'end', bold=True, size=13))
        o.append(T(x0 - 10, yc + 13, sub, 'sv-tm', 'end', size=11))
        if i == 0:
            o.append(_hbar(X(0), X(v), y, bh, "class='f-s1'", f'Revenue: ${v:,.2f} a ton', round_end=True))
            o.append(T(X(v) + 6, yc + 4.5, f'${v:,.2f}', 'sv-t', bold=True, size=13, halo=True))
            run = v
        elif name == 'DC':
            o.append(_hbar(X(0), X(v), y, bh, "style='fill:var(--accent)'", f'DC: ${v:.2f} a ton (the OA figure, which includes a small Nucor Sales Corp line)', round_end=True))
            o.append(T(X(v) + 6, yc + 4.5, f'${v:.2f}', 'sv-t', bold=True, size=13, halo=True))
        else:
            after = run + v
            o.append(_hbar(X(after), X(run), y, bh, "class='f-s2'", f'{name}: −${-v:,.2f} a ton, leaving ${after:,.2f}'))
            o.append(T(X(run) + 6, yc + 4.5, f'−${-v:,.2f}', 'sv-t', size=13, halo=True))
            run = after
        if i < len(steps) - 1:
            xc = X(run)
            o.append(f"<line x1='{xc:.1f}' y1='{y + bh:.1f}' x2='{xc:.1f}' y2='{y + rh:.1f}' class='sv-dash' style='stroke-width:1'/>")
    o.append('</g></svg>')
    return ''.join(o)


# ---------------------------------------------------------------- Chapter 5 diagrams
def svg_viu():
    mats = [('Home', 229, 194, ['Home']), ('Borings', 244, 164, ['Borings']), ('Busheling', 275, 244, ['Busheling']),
            ('Bundles', 280, 249, ['Bundles']), ('P&S', 292, 250, ['P&S']), ('Shred', 294, 248, ['Shred']),
            ('Cast', 298, 241, ['Cast']), ('Heavy melt', 299, 242, ['Heavy', 'melt']), ('DRI', 299, 241, ['DRI']),
            ('Low-phos pig iron', 306, 270, ['Low-phos', 'pig iron'])]
    x0, x1 = 58, 630
    gw = (x1 - x0) / len(mats)
    bw = 20
    yb, yt, vmax = 262, 50, 350
    Y = lambda v: yb - (yb - yt) * v / vmax
    lab = ('Paired columns for ten raw materials, in dollars a net ton, read from BA IV: price to buy versus value in use per liquid ton. ' +
           '; '.join(f'{m[0]}: price about {m[2]}, value in use about {m[1]}' for m in mats) +
           '. Borings are the cheapest to buy but carry the biggest gap, about 80 dollars. Home scrap has the lowest value in use.')
    o = ["<svg class='bechart' viewBox='0 0 640 300'><title>Price vs value in use, by raw material</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{x0}' y='8' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 19, 'Price (what it costs to buy)', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 178}' y='8' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 196, 19, 'Value in use (cost per liquid ton)', 'sv-t', size=12))
    for v in (0, 100, 200, 300):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(x0 - 8, Y(v) + 4, f'${v}', 'sv-tm', 'end', size=12))
    for i, (name, viu, price, lines) in enumerate(mats):
        gx = x0 + gw * i + (gw - (2 * bw + 2)) / 2
        o.append(_vbar(gx, yb, Y(price), bw, "class='f-s1'", f'{name}: price about ${price} a net ton'))
        o.append(_vbar(gx + bw + 2, yb, Y(viu), bw, "class='f-s2'", f'{name}: value in use about ${viu} a liquid ton (${viu - price} more than its price)'))
        cx = x0 + gw * i + gw / 2
        for j, ln in enumerate(lines):
            o.append(T(cx, yb + 16 + 13 * j, ln, 'sv-tm', 'middle', size=11))
        if name == 'Borings':
            o.append(T(gx + bw - 1, Y(price) - 5, f'${price}', 'sv-t', 'end', bold=True, size=11, halo=True))
            o.append(T(gx + bw + 2 + bw / 2, Y(viu) - 5, f'${viu}', 'sv-t', 'middle', bold=True, size=11, halo=True))
            o.append(T(cx, 74, 'Cheapest to buy,', 'sv-t', 'middle', bold=True, size=12, halo=True))
            o.append(T(cx, 88, 'but +$80 to melt', 'sv-t', 'middle', size=12, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

POWER = [('Jan', 225494, 3393684.70, 108384536, 3145119.62), ('Feb', 226723, 3412181.15, 115841800, 3425685.82),
         ('Mar', 227285, 3420639.25, 120425449, 4189737.35), ('Apr', 234862, 2388546.54, 128751517, 4452714.69),
         ('May', 238093, 2421405.81, 135945058, 4484600.92), ('Jun', 255612, 5505882.48, 130862380, 4899637.13),
         ('Jul', 236379, 5091603.66, 134078094, 5072190.83), ('Aug', 237525, 5116288.50, 137561702, 4900038.56),
         ('Sep', 236860, 5101964.40, 133396147, 4297009.19), ('Oct', 236950, 2466649.50, 138284297, 3933874.14),
         ('Nov', 237329, 2470594.89, 127149919, 3291812.55), ('Dec', 237974, 3669559.08, 118129136, 3255127.70)]

def svg_power():
    x0, x1 = 52, 630
    gw = (x1 - x0) / 12
    bw = 18
    yb, yt, vmax = 250, 50, 6.0
    Y = lambda v: yb - (yb - yt) * v / vmax
    full = {'Jan': 'January', 'Feb': 'February', 'Mar': 'March', 'Apr': 'April', 'May': 'May', 'Jun': 'June', 'Jul': 'July',
            'Aug': 'August', 'Sep': 'September', 'Oct': 'October', 'Nov': 'November', 'Dec': 'December'}
    lab = ('Paired monthly columns of Decatur power charges for one year, in millions of dollars: demand charge versus energy charge. ' +
           '; '.join(f'{full[m]}: demand {d / 1e6:.1f}, energy {e / 1e6:.1f}' for m, kw, d, kwh, e in POWER) +
           '. Demand charges roughly double from June to September, when the demand rate is 21.54 dollars a kilowatt.')
    o = ["<svg class='bechart' viewBox='0 0 640 290'><title>Demand vs energy charges, by month</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    sx0, sx1 = x0 + gw * 5, x0 + gw * 9
    o.append(f"<rect x='{sx0:.1f}' y='{yt - 16}' width='{sx1 - sx0:.1f}' height='{yb - yt + 16}' style='fill:var(--line);opacity:.4'/>")
    o.append(T((sx0 + sx1) / 2, yt - 4, 'Summer: $21.54 a kW', 'sv-t', 'middle', bold=True, size=12))
    o.append(f"<rect x='{x0}' y='8' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 19, 'Demand charge (peak kW)', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 176}' y='8' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 194, 19, 'Energy charge (kWh used)', 'sv-t', size=12))
    for v in (0, 2, 4, 6):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(x0 - 8, Y(v) + 4, '$0' if v == 0 else f'${v}M', 'sv-tm', 'end', size=12))
    for i, (m, kw, d, kwh, e) in enumerate(POWER):
        gx = x0 + gw * i + (gw - (2 * bw + 2)) / 2
        o.append(_vbar(gx, yb, Y(d / 1e6), bw, "class='f-s1'", f'{full[m]}: demand charge ${d:,.0f} ({kw:,} kW peak at ${d / kw:.2f} a kW)'))
        o.append(_vbar(gx + bw + 2, yb, Y(e / 1e6), bw, "class='f-s2'", f'{full[m]}: energy charge ${e:,.0f} ({kwh / 1e6:,.1f} million kWh at {e / kwh * 100:.2f}¢ a kWh)'))
        o.append(T(x0 + gw * i + gw / 2, yb + 16, m, 'sv-tm', 'middle', size=12))
        if m == 'Jun':
            o.append(T(gx + bw / 2, Y(d / 1e6) - 5, '$5.5M', 'sv-t', 'middle', bold=True, size=11, halo=True))
    o.append(T((x0 + x1) / 2, yb + 34, 'Year: demand $44.5M + energy $49.3M = $93.8M', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_purch():
    mid = 'pu-ah'
    steps = [('Justification', 'Need it? Which reason?'), ('Specification', 'Exactly what we need'),
             ('Negotiation', 'Price, freight, terms'), ('Agreement', 'What both sides accept'),
             ('Terms & conditions', 'Payment, delivery, risk'), ('Acceptance', 'Both sides sign off'),
             ('Delivery', 'Got what we agreed to?'), ('Payment', 'Pay on terms, on time')]
    w, h, gap = 146, 60, 14
    xs = [7 + i * (w + gap) for i in range(4)]
    pos = [(xs[i], 12) for i in range(4)] + [(xs[3 - i], 124) for i in range(4)]
    lab = ('Purchasing is a process of eight steps, in order: ' + '; '.join(f'{i + 1}, {a.lower()}: {b.lower()}' for i, (a, b) in enumerate(steps)) + '.')
    o = [f"<svg viewBox='0 0 640 196'><title>The purchasing process</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    for i in range(3):
        y = 12 + h / 2
        o.append(arrow(xs[i] + w + 1, y, xs[i + 1] - 2, y, mid))
        y2 = 124 + h / 2
        o.append(arrow(xs[3 - i] - 1, y2, xs[2 - i] + w + 2, y2, mid))
    o.append(arrow(xs[3] + w / 2, 12 + h + 2, xs[3] + w / 2, 124 - 3, mid))
    for i, ((a, b), (x, y)) in enumerate(zip(steps, pos)):
        o.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' class='sv-g3'/>")
        o.append(T(x + w / 2, y + 25, f'{i + 1}. {a}', 'sv-t', 'middle', bold=True, size=12))
        o.append(T(x + w / 2, y + 43, b, 'sv-tm', 'middle', size=11))
    o.append('</g></svg>')
    return ''.join(o)

def svg_zopa():
    lo, hi = 36, 62
    x0, x1 = 40, 620
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    lab = ('A price line from 36 to 62 thousand dollars. The buyer hopes to pay 40 thousand and walks away above 52 thousand, its BATNA. '
           'The seller hopes for 58 thousand and walks away below 46 thousand, its BATNA. The overlap, 46 to 52 thousand, is the ZOPA.')
    o = ["<svg class='bechart' viewBox='0 0 640 216'><title>The zone of possible agreement</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{X(46):.1f}' y='30' width='{X(52) - X(46):.1f}' height='142' class='dc'><title>ZOPA: any price from $46,000 to $52,000 beats both sides' alternatives</title></rect>")
    o.append(T((X(46) + X(52)) / 2, 22, 'ZOPA: $46K to $52K', 'sv-t', 'middle', bold=True, size=12))
    o.append(_hbar(X(40), X(52), 52, 26, "class='f-s1'", "Buyer: hopes to pay $40,000; walks away above $52,000, what it would cost to rebuild the old gearbox", round_end=True))
    o.append(T(X(40) - 8, 69, 'Buyer', 'sv-t', 'end', bold=True, size=13))
    o.append(T(X(40), 46, 'Target $40K', 'sv-tm', size=12))
    o.append(T(X(52), 46, 'Walk-away $52K (BATNA)', 'sv-t', 'end', size=12, halo=True))
    o.append(_hbar(X(46), X(58), 104, 26, "class='f-s2'", 'Seller: hopes for $58,000; walks away below $46,000', round_end=True))
    o.append(T(X(46) - 8, 121, 'Seller', 'sv-t', 'end', bold=True, size=13))
    o.append(T(X(46), 146, 'Walk-away $46K (BATNA)', 'sv-t', size=12, halo=True))
    o.append(T(X(58), 146, 'Target $58K', 'sv-tm', 'end', size=12))
    o.append(f"<line x1='{x0}' y1='172' x2='{x1}' y2='172' class='ax'/>")
    for v in range(40, 61, 4):
        o.append(f"<line x1='{X(v):.1f}' y1='172' x2='{X(v):.1f}' y2='177' class='ax'/>")
        o.append(T(X(v), 191, f'${v}K', 'sv-tm', 'middle', size=12))
    o.append(T((x0 + x1) / 2, 209, 'Price for a new gearbox (made-up example)', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_whse():
    x0, x1, vmax = 150, 620, 50
    X = lambda v: x0 + v / vmax * (x1 - x0)
    segs = [('Capital parts', 0, 12.2, 'var(--o3)', 'book and tax capital parts'),
            ('Repairable parts', 12.2, 21.9, 'var(--o2)', 'parts that can be or have been repaired'),
            ('Expense parts', 21.9, 46.0, 'var(--o1)', 'under $2,500, or $2,500 and up and not repairable')]
    lab = ('Two bars in millions of dollars. On the shelves: 46 million, made up of capital parts 12.2, repairable parts 9.7 and expense parts 24.1. '
           'Holding it for a year at 24 to 48 percent: 11.0 to 22.1 million.')
    o = ["<svg class='bechart' viewBox='0 0 640 214'><title>Decatur's warehouse: what's on the shelves and what it costs to hold</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    for v in range(0, 51, 10):
        o.append(f"<line x1='{X(v):.1f}' y1='26' x2='{X(v):.1f}' y2='178' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), 194, f'${v}M', 'sv-tm', 'middle', size=12))
    o.append(T(x0 - 10, 52, 'On the shelves', 'sv-t', 'end', bold=True, size=13))
    o.append(T(x0 - 10, 67, '$46 million', 'sv-tm', 'end', size=12))
    for i, (name, a, b, col, desc) in enumerate(segs):
        xa = X(a) + (1 if i else 0)
        xb = X(b) - (1 if i < 2 else 0)
        if i < 2:
            o.append(f"<rect x='{xa:.2f}' y='38' width='{xb - xa:.2f}' height='30' style='fill:{col}'><title>{x_(f'{name}: ${b - a:.1f} million ({desc})')}</title></rect>")
        else:
            o.append(_hbar(xa, xb, 38, 30, f"style='fill:{col}'", f'{name}: ${b - a:.1f} million ({desc})', round_end=True))
        cx = (X(a) + X(b)) / 2
        o.append(T(cx, 86, name, 'sv-t', 'middle', size=12))
        o.append(T(cx, 101, f'${b - a:.1f}M', 'sv-t', 'middle', bold=True, size=12))
    o.append(T(x0 - 10, 140, 'Holding it a year', 'sv-t', 'end', bold=True, size=13))
    o.append(T(x0 - 10, 155, 'at 24% to 48%', 'sv-tm', 'end', size=12))
    o.append(f"<rect x='{X(0):.2f}' y='126' width='{X(11.04) - X(0):.2f}' height='30' class='f-s2'><title>At 24% a year: $11.0 million</title></rect>")
    o.append(_hbar(X(11.04) + 1, X(22.08), 126, 30, "class='hole' style='stroke:var(--s2);stroke-width:1.5;stroke-dasharray:4 3'", 'Up to 48% a year: $22.1 million', round_end=True))
    o.append(T(X(22.08) + 8, 145, '$11.0M to $22.1M a year', 'sv-t', bold=True, size=12))
    o.append('</g></svg>')
    return ''.join(o)


def svg_o2c():
    mid = 'oc-ah'
    steps = [('Win the order', 'Price, quality, delivery', '6.1'),
             ('Check credit', 'Application, score, limit', '6.5'),
             ('Make the steel', 'Produce and test to the order', 'Ch. 2–5'),
             ('Ship and invoice', 'Revenue counts; the clock starts', '6.3'),
             ('Customer pays', 'Check or ACH to the lockbox', '6.4'),
             ('Cash applied', 'Invoices cleared from A/R', '6.6')]
    w, h, gap = 196, 62, 18
    xs = [7 + i * (w + gap) for i in range(3)]
    y1, y2 = 12, 124
    pos = [(xs[i], y1) for i in range(3)] + [(xs[2 - i], y2) for i in range(3)]
    lab = ('Order to cash in six steps: ' + '; '.join(f'{i + 1}, {a.lower()}: {b.lower()}' for i, (a, b, c) in enumerate(steps)) +
           '. If the customer does not pay on time: the aging report, holds, collections and reserves.')
    o = [f"<svg viewBox='0 0 640 292'><title>Order to cash</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    for i in range(2):
        o.append(arrow(xs[i] + w + 1, y1 + h / 2, xs[i + 1] - 2, y1 + h / 2, mid))
        o.append(arrow(xs[2 - i] - 1, y2 + h / 2, xs[1 - i] + w + 2, y2 + h / 2, mid))
    o.append(arrow(xs[2] + w / 2, y1 + h + 2, xs[2] + w / 2, y2 - 3, mid))
    for i, ((a, b, tag), (x, y)) in enumerate(zip(steps, pos)):
        o.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' class='sv-g3'/>")
        o.append(T(x + w - 8, y + 15, tag, 'sv-tm', 'end', size=10))
        o.append(T(x + w / 2, y + 31, f'{i + 1}. {a}', 'sv-t', 'middle', bold=True, size=13))
        o.append(T(x + w / 2, y + 49, b, 'sv-tm', 'middle', size=11))
    cx = xs[1] + w / 2
    o.append(f"<line x1='{cx:.1f}' y1='{y2 + h + 2}' x2='{cx:.1f}' y2='226' class='sv-arrow' style='stroke-dasharray:4 3' marker-end='url(#{mid})'/>")
    bx, bw, by, bh = cx - 175, 350, 230, 52
    o.append(f"<rect x='{bx:.1f}' y='{by}' width='{bw}' height='{bh}' rx='8' style='fill:none;stroke:var(--text2);stroke-width:1.5;stroke-dasharray:5 4'/>")
    o.append(T(cx, by + 21, 'Not paid on time?', 'sv-t', 'middle', bold=True, size=13))
    o.append(T(cx, by + 39, 'Aging report, holds, collections and reserves (6.5–6.7)', 'sv-tm', 'middle', size=11))
    o.append('</g></svg>')
    return ''.join(o)

def svg_plantdel():
    x0, x1, vmax = 170, 500, 2000
    X = lambda v: x0 + v / vmax * (x1 - x0)
    plant = 1350
    rows = [('Project A', 'El Paso, 761 miles', 425, 60), ('Project B', 'San Antonio, 252 miles', 150, 118)]
    lab = ('Two stacked bars in dollars a ton. Both jobs have a plant price of 1,350 dollars. Project A, El Paso, 761 miles: freight 425, delivered 1,775. '
           'Project B, San Antonio, 252 miles: freight 150, delivered 1,500.')
    o = ["<svg class='bechart' viewBox='0 0 640 214'><title>Plant price vs delivered price</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{x0}' y='8' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 19, 'Plant price', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 104}' y='8' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 122, 19, 'Freight per ton', 'sv-t', size=12))
    o.append(T((X(0) + X(plant)) / 2, 50, 'Same plant price: $1,350 a ton', 'sv-t', 'middle', bold=True, size=12, halo=True))
    for v in range(0, 2001, 500):
        o.append(f"<line x1='{X(v):.1f}' y1='56' x2='{X(v):.1f}' y2='164' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), 180, f'${v:,}', 'sv-tm', 'middle', size=12))
    for name, place, fr, y in rows:
        hh = 34
        o.append(T(x0 - 10, y + 15, name, 'sv-t', 'end', bold=True, size=13))
        o.append(T(x0 - 10, y + 30, place, 'sv-tm', 'end', size=12))
        o.append(f"<rect x='{X(0):.2f}' y='{y}' width='{X(plant) - X(0) - 1:.2f}' height='{hh}' class='f-s1'><title>{name}: plant price $1,350 a ton</title></rect>")
        o.append(_hbar(X(plant) + 1, X(plant + fr), y, hh, "class='f-s2'", f'{name}: freight ${fr} a ton ({place})', round_end=True))
        o.append(T(X(plant + fr) + 8, y + 15, f'${plant + fr:,} delivered', 'sv-t', bold=True, size=12, halo=True))
        o.append(T(X(plant + fr) + 8, y + 30, f'freight ${fr} a ton', 'sv-tm', size=12, halo=True))
    o.append(T((x0 + x1) / 2 + 40, 204, 'Dollars a ton, shipping from Grapeland, Texas (VVG example)', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_terms():
    x0, x1 = 60, 600
    X = lambda d: x0 + d / 30 * (x1 - x0)
    ya = 150
    lab = ("A 30-day timeline for Decatur's standard terms, 0.5%/10 net 30, on the sample invoice. Day 0: the coil ships and the invoice is sent; the clock starts. "
           'Day 10: last day for the 0.5% discount; pay 42,956.94 dollars. Day 30: the full 43,170.71 dollars is due. Waiting the 20 days in between costs 213.77 dollars, about 9.2% a year.')
    o = ["<svg class='bechart' viewBox='0 0 640 232'><title>Decatur's payment terms: 0.5%/10 net 30</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<rect x='{X(0):.1f}' y='{ya - 34}' width='{X(10) - X(0):.1f}' height='34' class='dc'><title>Discount window: days 0 to 10</title></rect>")
    o.append(f"<rect x='{X(10):.1f}' y='{ya - 34}' width='{X(30) - X(10):.1f}' height='34' style='fill:var(--line);opacity:.55'><title>Days 10 to 30: the customer keeps the money 20 more days and gives up $213.77</title></rect>")
    o.append(T((X(0) + X(10)) / 2, ya - 13, 'Discount window', 'sv-t', 'middle', bold=True, size=12))
    o.append(T((X(10) + X(30)) / 2, ya - 13, '20 more days for $213.77: about 9.2% a year', 'sv-t', 'middle', bold=True, size=12))
    events = [(0, 'Coil ships, invoice sent', 'The clock starts', 'start', 30),
              (10, 'Last day for the discount', 'Pay $42,956.94', 'middle', 78),
              (30, 'Full amount due', 'Pay $43,170.71', 'end', 30)]
    for d, a, b, anc, ty in events:
        o.append(f"<line x1='{X(d):.1f}' y1='{ty + 26}' x2='{X(d):.1f}' y2='{ya}' class='gl'/>")
    o.append(f"<line x1='{x0}' y1='{ya}' x2='{x1}' y2='{ya}' class='ax'/>")
    for d in range(0, 31, 5):
        o.append(f"<line x1='{X(d):.1f}' y1='{ya}' x2='{X(d):.1f}' y2='{ya + 5}' class='ax'/>")
        o.append(T(X(d), ya + 20, f'Day {d}' if d in (0, 10, 30) else str(d), 'sv-tm', 'middle', size=12))
    for d, a, b, anc, ty in events:
        o.append(f"<circle cx='{X(d):.1f}' cy='{ya}' r='6' class='mk s1'><title>Day {d}: {x_(a.lower())}</title></circle>")
        o.append(T(X(d), ty, a, 'sv-t', anc, bold=True, size=13))
        o.append(T(X(d), ty + 17, b, 'sv-tm', anc, size=12))
    o.append(T((x0 + x1) / 2, 214, 'Days after the invoice date (sample invoice, April 2014)', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

AGING = [('31–35 days', 91368.55), ('36–40 days', 700730.76), ('41–45 days', 107745.14), ('46–60 days', 63999.67),
         ('61–90 days', 383415.88), ('91–120 days', 758321.25), ('Over 120 days', 953230.00)]

def svg_aging():
    x0, x1, vmax = 130, 560, 1000
    X = lambda v: x0 + v / vmax * (x1 - x0)
    lab = ("Horizontal bars of past-due receivables on BA II's sample aging report, in thousands of dollars: " +
           '; '.join(f'{a}: {v / 1000:,.0f}' for a, v in AGING) +
           '. Current invoices, up to 30 days old, total 10.75 million dollars, 78% of the 13.8 million owed. Past due: 3.06 million, of which 2.09 million is more than 60 days old.')
    o = ["<svg class='bechart' viewBox='0 0 640 300'><title>Where the past-due money sits</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(20, 22, 'Current (up to 30 days): $10.75 million, 78% of the $13.8 million owed', 'sv-t', bold=True, size=13))
    o.append(T(20, 40, 'Past due: $3.06 million, by how old the invoices are', 'sv-tm', size=12))
    o.append(f"<rect x='{x0}' y='52' width='12' height='12' rx='2' class='f-s1'/>" + T(x0 + 18, 63, '31 to 60 days old', 'sv-t', size=12))
    o.append(f"<rect x='{x0 + 140}' y='52' width='12' height='12' rx='2' class='f-s2'/>" + T(x0 + 158, 63, 'More than 60 days old', 'sv-t', size=12))
    top, bh, step = 78, 20, 27
    for v in range(0, 1001, 250):
        o.append(f"<line x1='{X(v):.1f}' y1='{top - 4}' x2='{X(v):.1f}' y2='{top + step * 7 - 3}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), top + step * 7 + 13, '$0' if v == 0 else ('$1M' if v == 1000 else f'${v}K'), 'sv-tm', 'middle', size=12))
    for i, (a, v) in enumerate(AGING):
        y = top + i * step
        cls = 'f-s2' if i >= 4 else 'f-s1'
        o.append(T(x0 - 10, y + 14, a, 'sv-t', 'end', size=12))
        o.append(_hbar(X(0), X(v / 1000), y, bh, f"class='{cls}'", f'{a}: ${v:,.2f}', round_end=True))
        o.append(T(X(v / 1000) + 6, y + 14, f'${v / 1000:,.0f}K', 'sv-t', bold=True, size=12, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

def svg_ccc():
    x0, x1, vmax = 150, 610, 100
    X = lambda d: x0 + d / vmax * (x1 - x0)
    lab = ('A timeline in days for Nucor in 2017. Materials arrive on day 0, and Nucor pays its suppliers on day 22. The steel sits in inventory about 57 days, then ships, '
           'and customers pay 37 days later, on day 94. Cash is tied up from day 22 to day 94: a cash conversion cycle of 72 days.')
    o = ["<svg class='bechart' viewBox='0 0 640 262'><title>Nucor's cash conversion cycle, 2017</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    for v in range(0, 101, 20):
        o.append(f"<line x1='{X(v):.1f}' y1='30' x2='{X(v):.1f}' y2='208' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), 224, 'Day 0' if v == 0 else str(v), 'sv-tm', 'middle', size=12))
    h = 32
    # row 1: our steel, inventory then receivables
    y = 52
    o.append(T(x0 - 10, y + 14, 'Our steel', 'sv-t', 'end', bold=True, size=13))
    o.append(T(x0 - 10, y + 29, 'inventory, then A/R', 'sv-tm', 'end', size=11))
    o.append(f"<rect x='{X(0):.2f}' y='{y}' width='{X(57) - X(0) - 1:.2f}' height='{h}' class='f-s1'><title>Inventory: about 57 days, from materials arriving to the steel shipping</title></rect>")
    o.append(_hbar(X(57) + 1, X(94), y, h, "class='f-s2'", 'Receivables: 37 days, from shipping to the customer paying', round_end=True))
    o.append(T((X(0) + X(57)) / 2, y - 7, 'Inventory: 57 days', 'sv-t', 'middle', bold=True, size=12, halo=True))
    o.append(T((X(57) + X(94)) / 2, y - 7, 'Receivables: 37 days', 'sv-t', 'middle', bold=True, size=12, halo=True))
    # row 2: our bills
    y = 108
    o.append(T(x0 - 10, y + 14, 'Our bills', 'sv-t', 'end', bold=True, size=13))
    o.append(T(x0 - 10, y + 29, 'payables', 'sv-tm', 'end', size=11))
    o.append(_hbar(X(0), X(22), y, h, "style='fill:var(--o1)'", 'Payables: 22 days, from materials arriving to Nucor paying its suppliers', round_end=True))
    o.append(T(X(22) + 8, y + 21, 'Payables: 22 days', 'sv-t', bold=True, size=12, halo=True))
    # row 3: our cash
    y = 164
    o.append(T(x0 - 10, y + 14, 'Our cash', 'sv-t', 'end', bold=True, size=13))
    o.append(T(x0 - 10, y + 29, 'tied up', 'sv-tm', 'end', size=11))
    o.append(f"<line x1='{X(22):.1f}' y1='{108 + h}' x2='{X(22):.1f}' y2='{y}' class='sv-arrow' style='stroke-dasharray:4 3;stroke-width:1.5'/>")
    o.append(f"<line x1='{X(94):.1f}' y1='{52 + h}' x2='{X(94):.1f}' y2='{y}' class='sv-arrow' style='stroke-dasharray:4 3;stroke-width:1.5'/>")
    o.append(f"<rect x='{X(22):.2f}' y='{y}' width='{X(94) - X(22):.2f}' height='{h}' rx='4' class='hole' style='stroke:var(--s2);stroke-width:1.5'><title>Cash conversion cycle: 72 days, from paying suppliers on day 22 to collecting on day 94</title></rect>")
    o.append(T((X(22) + X(94)) / 2, y + 21, 'Cash conversion cycle: 72 days', 'sv-t', 'middle', bold=True, size=12))
    o.append(T((x0 + x1) / 2, 246, 'Days, Nucor 2017 averages (BA V)', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)


# ---------------------------------------------------------------- Chapter 7 diagrams
def svg_three():
    mid = 'th-ah'
    boxes = [('Income statement', 'Did we make money?', 'Revenue − expenses = net income', 'Over a period of time'),
             ('Balance sheet', 'What do we own and owe?', 'Assets = liabilities + equity', 'On one day: a snapshot'),
             ('Statement of cash flows', 'Where did the cash go?', 'Operating, investing, financing', 'Over a period of time')]
    w, h, gap, y0 = 196, 118, 20, 10
    xs = [12 + i * (w + gap) for i in range(3)]
    lab = ('Three boxes. The income statement answers did we make money, over a period of time. The balance sheet answers what do we own and owe, on one day. '
           'The statement of cash flows answers where did the cash go, over a period of time. Arrows show net income adding to retained earnings on the balance sheet, '
           'and the change in cash explaining the cash line on the balance sheet.')
    o = [f"<svg viewBox='0 0 640 236'><title>Three statements, three questions</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    for i, (a, q, f, p) in enumerate(boxes):
        x = xs[i]
        o.append(f"<rect x='{x}' y='{y0}' width='{w}' height='{h}' rx='8' class='{'sv-g1' if i == 1 else 'sv-g3'}'/>")
        hi = i == 1  # the dark green middle box takes white text
        o.append(T(x + w / 2, y0 + 26, a, 'sv-tw' if hi else 'sv-t', 'middle', bold=True, size=14))
        o.append(T(x + w / 2, y0 + 50, q, 'sv-tw' if hi else 'sv-t', 'middle', size=13))
        o.append(T(x + w / 2, y0 + 78, f, 'sv-tw' if hi else 'sv-tm', 'middle', size=11.5))
        o.append(T(x + w / 2, y0 + 98, p, 'sv-tw' if hi else 'sv-tm', 'middle', size=11))
    yb, yl = y0 + h, 168
    # income statement -> balance sheet (net income -> retained earnings)
    xa, xb = xs[0] + w / 2, xs[1] + 60
    o.append(f"<polyline points='{xa:.1f},{yb + 2} {xa:.1f},{yl} {xb:.1f},{yl} {xb:.1f},{yb + 4}' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    o.append(T((xa + xb) / 2, yl + 20, 'Net income adds to', 'sv-t', 'middle', size=12))
    o.append(T((xa + xb) / 2, yl + 35, 'retained earnings', 'sv-t', 'middle', size=12))
    # cash flows -> balance sheet (change in cash -> cash)
    xc, xd = xs[2] + w / 2, xs[1] + w - 60
    o.append(f"<polyline points='{xc:.1f},{yb + 2} {xc:.1f},{yl} {xd:.1f},{yl} {xd:.1f},{yb + 4}' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    o.append(T((xc + xd) / 2, yl + 20, 'The change in cash', 'sv-t', 'middle', size=12))
    o.append(T((xc + xd) / 2, yl + 35, 'explains the cash line', 'sv-t', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def _legend3(x, y, items):
    o = []
    for style, name, wtxt in items:
        o.append(f"<rect x='{x}' y='{y - 11}' width='14' height='14' rx='3' {style}/>" + T(x + 20, y + 1, name, size=12.5))
        x += wtxt
    return ''.join(o)

def _waterfall(steps, x0, k, top, rh, bh, ticks, axis_title, title, lab, vbh, money_fmt):
    """steps: (name, sub, value, kind) with kind 'add' | 'sub' | 'total'."""
    X = lambda v: x0 + v * k
    yb = top + rh * len(steps)
    o = [f"<svg class='bechart' viewBox='0 0 640 {vbh}'><title>{x_(title)}</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(_legend3(x0, 18, [("class='f-s1'", 'Adds', 84), ("class='f-s2'", 'Subtracts', 112), ("style='fill:var(--accent)'", 'Total', 80)]))
    for v in ticks:
        o.append(f"<line x1='{X(v):.1f}' y1='{top - 6}' x2='{X(v):.1f}' y2='{yb}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(X(v), yb + 16, f'${v:,}', 'sv-tm', 'middle', size=12))
    o.append(T((X(ticks[0]) + X(ticks[-1])) / 2, yb + 34, axis_title, 'sv-tm', 'middle', size=12))
    run = 0.0
    for i, (name, sub, v, kind) in enumerate(steps):
        y = top + rh * i + (rh - bh) / 2
        yc = y + bh / 2
        o.append(T(x0 - 10, yc - 1 if sub else yc + 4.5, name, 'sv-t', 'end', bold=True, size=13))
        if sub:
            o.append(T(x0 - 10, yc + 13, sub, 'sv-tm', 'end', size=11))
        if kind == 'total':
            o.append(_hbar(X(0), X(v), y, bh, "style='fill:var(--accent)'", f'{name}: {money_fmt(v, False)}', round_end=True))
            o.append(T(X(v) + 6, yc + 4.5, money_fmt(v, False), 'sv-t', bold=True, size=13, halo=True))
            run = v
        elif kind == 'add':
            after = run + v
            o.append(_hbar(X(run), X(after), y, bh, "class='f-s1'", f'{name}: {money_fmt(v, True)}, bringing the total to {money_fmt(after, False)}'))
            o.append(T(X(after) + 6, yc + 4.5, money_fmt(v, True), 'sv-t', size=13, halo=True))
            run = after
        else:
            after = run + v
            o.append(_hbar(X(after), X(run), y, bh, "class='f-s2'", f'{name}: {money_fmt(v, True)}, leaving {money_fmt(after, False)}'))
            o.append(T(X(run) + 6, yc + 4.5, money_fmt(v, True), 'sv-t', size=13, halo=True))
            run = after
        if i < len(steps) - 1:
            xc = X(run)
            o.append(f"<line x1='{xc:.1f}' y1='{y + bh:.1f}' x2='{xc:.1f}' y2='{y + rh:.1f}' class='sv-dash' style='stroke-width:1'/>")
    o.append('</g></svg>')
    return ''.join(o)

def _mfmt(v, signed):
    s = f'${abs(v):,.0f}M'
    if signed:
        return ('+' if v > 0 else '−') + s
    return ('−' if v < 0 else '') + s

def svg_div2corp():
    steps = [('Steel mills', 'sheet, bar, plate and structural mills', 2383, 'add'),
             ('Steel products', 'joist, deck, rebar, tubing and more', 1229, 'add'),
             ('Raw materials', 'scrap recycling and DRI', 153, 'add'),
             ('Corporate and eliminations', 'costs not charged to a segment', -1197, 'sub'),
             ('Earnings before income taxes', 'and noncontrolling interests', 2568, 'total'),
             ('Income taxes', 'provision for income taxes', -530, 'sub'),
             ('Noncontrolling interests', "partners' share of earnings", -294, 'sub'),
             ('Net earnings', 'attributable to Nucor stockholders', 1744, 'total')]
    lab = ('Waterfall for Nucor in 2025, in millions of dollars. Steel mills earned 2,383 before income taxes, steel products 1,229 and raw materials 153: 3,765 in all. '
           'Corporate and eliminations took away 1,197, leaving earnings before income taxes of 2,568. Income taxes took 530 and noncontrolling interests 294, '
           'leaving net earnings attributable to Nucor stockholders of 1,744.')
    return _waterfall(steps, 244, 0.088, 44, 38, 22, [0, 1000, 2000, 3000], '$ millions, Nucor 2025',
                      'From segment earnings to net earnings, Nucor 2025', lab, 392, _mfmt)

def svg_cash25():
    steps = [('Cash at the start', 'January 1, 2025', 3558, 'total'),
             ('Operating activities', 'cash from running the business', 3234, 'add'),
             ('Investing activities', 'mostly $3.4B of capital spending', -3226, 'sub'),
             ('Financing activities', 'dividends, buybacks and debt', -1315, 'sub'),
             ('Exchange rates', 'currency effects', 9, 'add'),
             ('Cash at the end', 'December 31, 2025', 2260, 'total')]
    lab = ('Waterfall of Nucor cash in 2025, in millions of dollars. Cash started the year at 3,558. Operating activities added 3,234. Investing activities used 3,226, '
           'mostly capital spending. Financing activities used 1,315. Exchange rates added 9. Cash ended the year at 2,260, down 1,298.')
    return _waterfall(steps, 204, 0.054, 44, 40, 22, [0, 2000, 4000, 6000], '$ millions, Nucor 2025',
                      "Where Nucor's cash went in 2025", lab, 330, _mfmt)

def svg_bs2025():
    tot = 35104
    top, hgt = 50, 290
    k = hgt / tot
    lx, rx, cw = 190, 322, 100
    left = [('Current assets: $11.8B', 'cash, receivables, inventory', 11765, "class='f-s1'"),
            ('PP&E: $15.3B', 'plants and equipment, net', 15306, "class='f-s1'"),
            ('Goodwill, other: $8.0B', 'mostly from acquisitions', 8033, "class='f-s1'")]
    right = [('Current liabilities: $4.0B', 'payables, wages, debt due soon', 4004, "class='f-s2'"),
             ('Long-term debt: $6.9B', 'bonds and loans', 6909, "class='f-s2'"),
             ('Other liabilities: $2.1B', 'deferred taxes and other', 2067, "class='f-s2'"),
             ('Equity: $22.1B', "the owners' stake, incl. partners'", 22124, "style='fill:var(--accent)'")]
    lab = ('Two stacked columns for Nucor on December 31, 2025. What Nucor owns, 35.1 billion dollars: current assets 11.8 billion, property, plant and equipment 15.3 billion, '
           'goodwill and other assets 8.0 billion. How it was paid for, also 35.1 billion: current liabilities 4.0 billion, long-term debt 6.9 billion, '
           'other liabilities 2.1 billion and equity 22.1 billion.')
    o = ["<svg class='bechart' viewBox='0 0 640 390'><title>What Nucor owned, and how it was paid for, December 31, 2025</title>",
         f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(_legend3(lx, 16, [("class='f-s1'", 'Assets', 92), ("class='f-s2'", 'Liabilities', 110), ("style='fill:var(--accent)'", 'Equity', 80)]))
    o.append(T(lx + cw / 2, top - 8, 'What Nucor owns', 'sv-t', 'middle', bold=True, size=12))
    o.append(T(rx + cw / 2, top - 8, "How it's paid for", 'sv-t', 'middle', bold=True, size=12))
    def column(x, segs, side):
        y = top
        for i, (name, sub, v, style) in enumerate(segs):
            h = v * k
            gap = 2 if i < len(segs) - 1 else 0
            o.append(f"<rect x='{x}' y='{y:.2f}' width='{cw}' height='{h - gap:.2f}' rx='3' {style}><title>{x_(name.split(':')[0])}: ${v:,} million</title></rect>")
            yc = y + h / 2
            if side == 'left':
                o.append(T(x - 10, yc - 2, name, 'sv-t', 'end', bold=True, size=12))
                o.append(T(x - 10, yc + 12, sub, 'sv-tm', 'end', size=11))
            else:
                o.append(T(x + cw + 10, yc - 2, name, 'sv-t', bold=True, size=12))
                o.append(T(x + cw + 10, yc + 12, sub, 'sv-tm', size=11))
            y += h
    column(lx, left, 'left')
    column(rx, right, 'right')
    yb = top + hgt
    o.append(T(lx + cw / 2, yb + 18, 'Total: $35.1B', 'sv-t', 'middle', bold=True, size=12))
    o.append(T(rx + cw / 2, yb + 18, 'Total: $35.1B', 'sv-t', 'middle', bold=True, size=12))
    o.append(T(320, yb + 40, 'Assets = liabilities + equity: $35.1B = $13.0B + $22.1B', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)


SVGS = {
    'moneyflow': (svg_moneyflow, 'From revenue to profit', None),
    'vvgstack': (svg_vvgstack, 'One ton at a Vulcraft-Verco division ($ per ton)', 'Source: VVG Business Acumen presentation. "Other costs" are bad-debt, back-charge and ROA accruals.'),
    'breakeven': (svg_breakeven, "Decatur's breakeven chart: one month, four slopes", 'Fixed cost of $16 million a month, from BA I (Decatur, 2013–14). Hover over a line end or a dot for its numbers.'),
    'ordermix': (svg_ordermix, 'One month, two order mixes', 'From BA I (Decatur). Same 220,000 tons, same $160 average MOV, same $16 million hole. Hover over the dots for their numbers.'),
    'costmodel': (svg_costmodel, "How Decatur's cost model prices each order", 'From BA II, Cost Model and Order to Cash (Decatur).'),
    'twopaths': (svg_twopaths, 'Two paths: Sparrows Point and Nucor', 'Not to scale. Sources: BA I (Decatur); Nucor company history (nucor.com) and 2026 proxy statement, quoted December 2026.'),
    'focus': (svg_focus, "From clutter to focus: Decatur's strategic intent, 2011", 'From BA I facilitator notes and the Nucor Decatur Business Acumen cheat sheet (April 2015).'),
    'delays': (svg_delays, "Where the minutes went: Decatur's hot side, January 1 to September 10, 2015", 'From BA IV, slide 79. Every minute is valued at $420: one caster at 210 tons an hour × $120 of MOV. That makes the total an upper bound: schedule minutes with no orders cost no MOV, and not every area runs at a caster\'s rate. Unassigned minutes are worked out from the slide total. Hover over a bar for its numbers.'),
    'coilladder': (svg_coilladder, 'Two coils, one price: the cost of doing it twice', 'From BA III, slides 39–47 (Decatur). Each segment is one step from the table below. Hover over a segment for its numbers.'),
    'circle': (svg_circle, 'The Circle of Life and the Death Spiral', 'Wording from BA I, slides 64–65 (Decatur).'),
    'button': (svg_button, 'What happens when you "hit the button" to bill out a coil', 'From BA III, slide 84 (Decatur): the five effects, lightly reworded. The gray line in each box explains it.'),
    'stdchain': (svg_stdchain, 'Each department buys and sells at standard ($ a ton)', 'From BA III, slide 78, and the standard costing talk (Decatur, about 2015): the same teaching values as the table above. Anneal and temper are skipped on this route. Hover over a bar for its numbers.'),
    'costover': (svg_costover, "Decatur's 2013 cost over standard, by department", "From BA III, slides 81 and 85 (Decatur's full-year 2013 OA, per ton shipped). Hover over a bar for its dollars."),
    'yieldflow': (svg_yieldflow, "Where one heat's steel goes: 182 tons in, 152 out", 'From BA III, slides 32–34 (Decatur). Tons are whole net tons, so step yields differ a little from the slide averages. Anneal and temper are skipped on this route. Hover over a bar for its numbers.'),
    'depr': (svg_depr, "Decatur's depreciation schedule, 2002–2027", 'From BA III, slide 61 (Decatur, prepared about 2015). Later years show only assets owned then, plus about $3 million a year of committed projects read from the chart; the schedule tapers to almost nothing by 2035. Hover over a column for its value.'),
    'tonwater': (svg_tonwater, 'One ton shipped: from revenue to DC (Decatur, 2013)', "From BA III, slides 81–86 (Decatur's full-year 2013 OA), divided by 2,184,572 tons shipped. Cost of sales includes a small inventory purchase variance. The rounded steps leave $41.39; the OA's $41.40 includes a $14,468 Nucor Sales Corp line. Hover over a bar for its numbers."),
}

# ---------------------------------------------------------------- formulas (KaTeX)
FX = {
    'costover': [r"\text{Cost over standard} = \text{Month's actual cost} - \text{Standard cost}"],
    'totalcost': [r"\text{Total cost} = \text{COS-standard} + \text{Cost over standard} + \text{SG\&A}"],
    'yield': [r"\text{Yield} = \frac{\text{Good tons out}}{\text{Tons in}}",
              r"\text{EAF: }\frac{167}{182} = 91.8\%\quad\Rightarrow\quad\text{yield loss} = 8.2\%"],
    'yield1': [r"1\%\times 2{,}546{,}229\ \text{tons charged} = 25{,}462\ \text{tons}",
               r"\text{Revenue: } 25{,}462\times\$575 = \$14{,}640{,}650",
               r"\text{Profit (at MOV): } 25{,}462\times\$110 = \$2{,}800{,}820"],
    'alloc': [r"\text{Allocation \$} = \text{Allocation \%}\times\text{Shared cost}",
              r"\text{Melt shop: } 43\%\times\$1{,}000{,}000 = \$430{,}000"],
    'deprsl': [r"\text{Depreciation a year} = \frac{\text{Cost}}{\text{Useful life}} = \frac{\$100{,}000}{10\ \text{years}} = \$10{,}000"],
    'dc': [r"\text{DC} = \text{Revenue} - \text{Total cost}",
           r"\text{Revenue} = \text{Net sales} + \text{Freight revenue}",
           r"\text{Total cost} = \text{COS-standard} + \text{Cost over standard} + \text{SG\&A} + \text{Freight expense}"],
    'derive': [r"\text{Profit} = \text{Revenue} - \text{Cost}",
               r"\text{Profit} = \text{Revenue} - \text{Variable cost} - \text{Fixed cost}",
               r"\text{Profit} = \left(\frac{\text{Revenue}}{\text{ton}} - \frac{\text{VC}}{\text{ton}}\right)\times\text{tons} - \text{FC}",
               r"\text{Profit} = \left(\frac{\text{MOV}}{\text{ton}}\times\text{tons}\right) - \text{FC}"],
    'betons': [r"0 = \text{MOV per ton}\times\text{Tons} - \text{FC}",
               r"\Rightarrow\quad\text{Breakeven tons} = \frac{\text{FC}}{\text{MOV per ton}}"],
    'movhr': [r"\text{Profit} = \frac{\text{MOV}}{\text{ton}}\times\text{tons} - \text{FC}",
              r"\text{Profit} = \frac{\text{MOV}}{\cancel{\text{ton}}}\times\frac{\cancel{\text{tons}}}{\text{hour}}\times\text{hours} - \text{FC}",
              r"\text{Profit} = \frac{\text{MOV}}{\text{hour}}\times\text{hours} - \text{FC}"],
    'nthr': [r"\frac{\text{tons}}{\text{hour}} = \frac{\text{speed}\,\left(\tfrac{\text{ft}}{\text{min}}\right)\times 720\times\text{width (in)}\times\text{gauge (in)}\times 0.283}{2{,}000}",
             r"\text{Order A: }\frac{450\times 720\times 42\times 0.020\times 0.283}{2{,}000} = 38.5\ \text{tons an hour}",
             r"\text{Order B: }\frac{450\times 720\times 60\times 0.040\times 0.283}{2{,}000} = 110.0\ \text{tons an hour}"],
    'valtime': [r"\frac{\$}{\text{hour}} = \frac{\text{tons}}{\text{hour}}\times\frac{\text{MOV}}{\text{ton}} = 210\times\$120 = \$25{,}200",
                r"\frac{\$}{\text{minute}} = \frac{\$25{,}200}{60} = \$420"],
    'cobble': [r"\text{Turn a caster around: } 90\text{ min}\times\$420 = \$37{,}800",
               r"\text{Scrap one coilbox coil: } 25\text{ tons}\times\$200 = \$5{,}000",
               r"\$37{,}800\div\$5{,}000 = 7.56\ \Rightarrow\ \text{take up to 7 coils}"],
}
SVGS.update({
    'viu': (svg_viu, 'What scrap costs to buy vs what it costs to melt ($ a net ton)', 'From BA IV, slide 32 (Decatur, about 2014–15). Values are read from the slide\'s bar chart, so each is approximate. "Home" is our own home scrap. Hover over a bar for its numbers.'),
    'power': (svg_power, "One year of Decatur's power bill: demand vs energy", 'From BA IV, slide 40 (Decatur, about 2014). The year totals $93.8 million; BA IV rounds it to $94 million. Hover over a bar for its dollars, units and rate.'),
    'purch': (svg_purch, 'Purchasing is a process: eight steps', 'Steps from BA IV, slides 48–49 (Decatur). The gray line under each step is our summary of what to check.'),
    'zopa': (svg_zopa, 'The zone of possible agreement: an example', 'Made-up numbers. The idea and labels follow BA IV, slide 54 (Decatur), which calls each side\'s walk-away point its BATNA.'),
    'whse': (svg_whse, "Decatur's warehouse: what's on the shelves, and what it costs to hold", 'From BA IV, slides 58 and 62 (warehouse training, September 2012). The holding cost uses BA IV\'s 24% to 48% a year. Hover over a bar for its numbers.'),
})
FX.update({
    'roi': [r"\text{ROI} = \frac{\text{Gain} - \text{Cost}}{\text{Cost}}\times 100\%",
            r"\text{Simple payback} = \frac{\text{Cost}}{\text{Savings a month}}"],
    'roiex': [r"\text{Payback} = \frac{\$30{,}000}{\$5{,}000\text{ a month}} = 6\text{ months}",
              r"\text{First-year ROI} = \frac{\$60{,}000 - \$30{,}000}{\$30{,}000}\times 100\% = 100\%"],
    'viu': [r"\text{Value in use} = \frac{\text{Price} + \text{Melting cost}}{\text{Metallic yield}}"],
    'viupig': [r"\text{Flux: }\frac{\$0.0331\times 85.65\text{ lb}}{0.94} = \frac{\$2.84}{0.94} = \$3.02\text{ a liquid ton}",
               r"\text{Value in use} = \$317.91 + \$3.02 + \$2.14 + \$9.25 = \$332.32\text{ a liquid net ton}"],
    'carry': [r"\text{Carrying cost a year} = \text{Inventory value}\times\text{Carrying-cost rate}",
              r"\text{Decatur's warehouse: }\$46\text{M}\times 24\% = \$11.0\text{M}\quad\text{to}\quad\$46\text{M}\times 48\% = \$22.1\text{M}"],
    'turns': [r"\text{Turns} = \frac{\text{Cost of goods sold}}{\text{Average inventory}}\qquad\text{Days on hand} = \frac{365}{\text{Turns}}",
              r"\text{VVG, 2019: }\frac{\$85.0\text{M}}{\$15.0\text{M}} = 5.67\text{ turns}\qquad\frac{365}{5.67}\approx 64\text{ days}"],
    'penny': [r"720\text{ teammates}\times\$0.01\times 2{,}100{,}000\text{ tons} = \$15{,}120{,}000\text{ a year}",
              r"\text{One teammate: }\$0.01\times 2{,}100{,}000\text{ tons} = \$21{,}000\text{ a year}"],
    'powerrate': [r"\text{Energy only: }\frac{\$49.3\text{M}}{1{,}528.8\text{M kWh}}\approx 3.2\text{ cents a kWh}",
                  r"\text{All in: }\frac{\$44.5\text{M} + \$49.3\text{M}}{1{,}528.8\text{M kWh}}\approx 6.1\text{ cents a kWh}",
                  r"\text{June demand: }\frac{\$5{,}505{,}882}{255{,}612\text{ kW}} = \$21.54\text{ a kW}"],
})
SVGS.update({
    'o2c': (svg_o2c, 'Order to cash: from the order to the bank', 'Steps follow BA II, Cost Model and Order to Cash (Decatur), slides 29–65, simplified. The small tag on each step names the lesson that covers it.'),
    'plantdel': (svg_plantdel, 'Same plant price, different delivered price', 'From the VVG Business Acumen presentation, slide 49. Hover over a bar for its numbers.'),
    'terms': (svg_terms, "Decatur's standard terms on the sample invoice: 0.5%/10 net 30", 'From BA II, slides 56–57 (Decatur, April 2014). The yearly rate is our math: 0.5 ÷ 99.5 × 365 ÷ 20.'),
    'aging': (svg_aging, "BA II's sample aging report: where the past-due money sits", 'From BA II, slide 60 (Decatur): column totals across 14 customer accounts. Hover over a bar for its exact dollars.'),
    'ccc': (svg_ccc, "Nucor's cash conversion cycle, 2017", 'From BA V, slide 99: Nucor averages of about 57 days of inventory, 37 days to collect and 22 days to pay. Hover over a bar for its numbers.'),
})
FX.update({
    'delivered': [r"\text{Delivered price} = \text{Plant price} + \text{Freight per ton}",
                  r"\text{Project A: }\$1{,}350 + \$425 = \$1{,}775\qquad\text{Project B: }\$1{,}350 + \$150 = \$1{,}500"],
    'cwt': [r"\$19.85\text{ a CWT}\times 20\text{ CWT a ton} = \$397\text{ a net ton}",
            r"\$11.90\text{ a CWT}\times 20 = \$238\text{ a net ton of surcharge}",
            r"\text{Before freight: }\$397 + \$238 = \$635\text{ a net ton}"],
    'disc': [r"0.5\%\times(\$26{,}729.22 + \$16{,}024.06) = 0.5\%\times\$42{,}753.28 = \$213.77",
             r"\text{Paid by April 23: }\$43{,}170.71 - \$213.77 = \$42{,}956.94"],
    'discrate': [r"\text{Yearly rate} = \frac{\text{Discount}}{100\% - \text{Discount}}\times\frac{365}{\text{Net days} - \text{Discount days}}",
                 r"\text{Decatur, 0.5\%/10 net 30: }\frac{0.5}{99.5}\times\frac{365}{20}\approx 9.2\%\text{ a year}",
                 r"\text{BA V, 2\%/10 net 30: }\frac{2}{98}\times\frac{365}{20}\approx 37.2\%\text{ a year}"],
    'dso': [r"\text{DSO} = \text{A/R}\times\frac{\text{Days in the month}}{\text{Invoiced sales in the month}}",
            r"\text{VVG's example: }\$10{,}000{,}000\times\frac{28\text{ days}}{\$10{,}000{,}000} = 28\text{ days}"],
    'dsoday': [r"\text{A day of sales} = \frac{\$1{,}518{,}678{,}029}{365}\approx\$4.16\text{ million}",
               r"\text{Five days faster: }5\times\$4.16\text{ million}\approx\$20.8\text{ million of cash}"],
    'ada': [r"\text{ADA}\approx 1.5\%\times\text{Total A/R} = 1.5\%\times\$13{,}805{,}687\approx\$207{,}085"],
    'ccc': [r"\text{CCC} = \text{Days inventory} + \text{Days receivable} - \text{Days payable}",
            r"\text{Nucor, 2017: } 57 + 37 - 22 = 72\text{ days}"],
    'adagreater': [r"\text{Allowance} = \max(\$1{,}495{,}924,\ \$1{,}757{,}542) = \$1{,}757{,}542",
                   r"\text{Charged to DC} = \$1{,}757{,}542 - \$1{,}648{,}025 = \$109{,}517"],
    'vvgsnap': [r"\text{July 27: } 15\%\times\$75{,}000 + 2.5\%\times\$65{,}000 = \$11{,}250 + \$1{,}625 = \$12{,}875"],
})
SVGS.update({
    'three': (svg_three, 'Three statements, three questions', 'The balance sheet is a snapshot on one day; the income statement and the statement of cash flows cover the period between two balance sheets.'),
    'div2corp': (svg_div2corp, 'From segment earnings to net earnings: Nucor, 2025', "From Nucor's fourth-quarter 2025 results release (unaudited), in $ millions. Hover over a bar for its numbers."),
    'bs2025': (svg_bs2025, 'What Nucor owned, and how it was paid for: December 31, 2025', "From Nucor's fourth-quarter 2025 results release (unaudited). Equity includes $1.2 billion of noncontrolling interests, the partners' share. Hover over a block for its exact value."),
    'cash25': (svg_cash25, "Where Nucor's cash went in 2025", "From Nucor's fourth-quarter 2025 results release (unaudited), in $ millions. Hover over a bar for its numbers."),
})
FX.update({
    'ni': [r"\text{Net income} = \text{Revenue} - \text{Expenses}",
           r"\text{Nucor Guitar Shop, 2016: }\$27{,}800 - \$14{,}850 = \$12{,}950"],
    'margin': [r"\text{Gross margin} = \frac{\$32{,}494 - \$28{,}616}{\$32{,}494}\approx 11.9\%\qquad\text{Net margin} = \frac{\$1{,}744}{\$32{,}494}\approx 5.4\%",
               r"\text{Nucor 2025, in }\$\text{ millions}"],
    'ale': [r"\text{Assets} = \text{Liabilities} + \text{Equity}",
            r"\text{BA V's home: }\$100{,}000 = \$80{,}000 + \$20{,}000",
            r"\text{Nucor, December 31, 2025: }\$35{,}104 = \$12{,}980 + \$22{,}124\ (\$\text{ millions})"],
    'bv': [r"\text{Book value} = \text{Cost} - \text{Accumulated depreciation}",
           r"\text{Guitar shop: }\$100{,}000 - \$2{,}000 = \$98{,}000"],
    're': [r"\text{Ending retained earnings} = \text{Beginning} + \text{Net income} - \text{Dividends}",
           r"\text{Nucor 2025: }\$30{,}271 + \$1{,}744 - \text{about }\$511 \approx \$31{,}504\ (\$\text{ millions})"],
    'wc': [r"\text{Working capital} = \text{Current assets} - \text{Current liabilities}",
           r"\text{Nucor 2025: }\$11{,}765 - \$4{,}004 = \$7{,}761\ (\$\text{ millions})"],
    'cr': [r"\text{Current ratio} = \frac{\text{Current assets}}{\text{Current liabilities}}",
           r"\text{Nucor 2025: }\frac{\$11{,}765}{\$4{,}004}\approx 2.94\qquad\text{2024: }\frac{\$12{,}475}{\$4{,}977}\approx 2.51"],
    'dcash': [r"\text{Change in cash} = \text{Operating} + \text{Investing} + \text{Financing}",
              r"\text{Nucor 2025: }\$3{,}234 - \$3{,}226 - \$1{,}315 + \$9\ (\text{exchange rates}) = -\$1{,}298\ (\$\text{ millions})"],
    'fcf': [r"\text{Free cash flow} = \text{Operating cash flow} - \text{Capital expenditures}",
            r"\text{Nucor 2025: }\$3{,}234 - \$3{,}422 = -\$188\qquad\text{2016: }\$1{,}738 - \$605 = \$1{,}133\ (\$\text{ millions})"],
    'ebitda': [r"\text{EBITDA} = \text{Net earnings} + \text{Taxes} + \text{Interest}",
               r"\qquad + \text{Depreciation} + \text{Amortization} + \text{Losses and impairments}",
               r"\text{Nucor 2025: }\$2{,}038 + \$530 + \$59 + \$1{,}226 + \$254 + \$67 = \$4{,}174\ (\$\text{ millions})"],
    'eps': [r"\text{EPS}\approx\frac{\text{Net earnings}}{\text{Average diluted shares}} = \frac{\$1{,}744\text{ million}}{230.9\text{ million}}\approx\$7.55",
            r"\text{Reported diluted EPS, 2025: }\$7.52"],
})
# ---------------------------------------------------------------- Chapter 8 diagrams
def svg_roatree():
    mid = 'rt-ah'
    lab = ("A tree. At the top is ROA, return on assets. It's what we earn, DC plus depreciation this year, divided by what we've invested: "
           "current assets as a 13-month average plus half of last year's fixed assets. Under what we earn sits the first lever, earn more: "
           "better price and order mix, lower cost and higher yield, and more good tons an hour. Under what we've invested sit two levers. "
           "Carry less shrinks current assets: less inventory, faster collections and fewer idle spares. "
           "Invest wisely keeps fixed assets earning: projects that beat the hurdle, and reporting what we retire.")
    o = [f"<svg viewBox='0 0 640 328'><title>What drives ROA</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append("<rect x='230' y='8' width='180' height='52' rx='8' class='sv-g1'/>")
    o.append(T(320, 30, 'ROA', 'sv-tw', 'middle', bold=True, size=17))
    o.append(T(320, 49, 'Return on assets', 'sv-tw', 'middle', size=12))
    o.append(f"<polyline points='320,61 320,78 137,78 137,95' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    o.append(f"<polyline points='320,78 459,78 459,95' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    o.append("<rect x='12' y='98' width='250' height='72' rx='8' class='sv-g3'/>")
    o.append(T(137, 121, 'What we earn', 'sv-t', 'middle', bold=True, size=14))
    o.append(T(137, 141, 'DC + depreciation', 'sv-t', 'middle', size=13))
    o.append(T(137, 159, 'this year', 'sv-tm', 'middle', size=12))
    o.append(T(276, 142, '÷', 'sv-t', 'middle', bold=True, size=24))
    o.append("<rect x='290' y='98' width='338' height='72' rx='8' class='sv-g3'/>")
    o.append(T(459, 121, "What we've invested", 'sv-t', 'middle', bold=True, size=14))
    o.append(T(459, 141, 'Current assets (13-month average)', 'sv-t', 'middle', size=13))
    o.append(T(459, 159, '+ ½ × fixed assets (last year)', 'sv-t', 'middle', size=13))
    o.append(arrow(137, 171, 137, 203, mid))
    o.append(f"<polyline points='459,171 459,187 371.5,187 371.5,203' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    o.append(f"<polyline points='459,187 546.5,187 546.5,203' fill='none' class='sv-arrow' marker-end='url(#{mid})'/>")
    levers = [(12, 250, 'Earn more', 'raises the top of the fraction', ['Better price and order mix', 'Lower cost, higher yield', 'More good tons an hour']),
              (290, 163, 'Carry less', 'shrinks current assets', ['Less inventory', 'Faster collections', 'Fewer idle spares']),
              (465, 163, 'Invest wisely', 'fixed assets that earn', ['Beat the hurdle', 'Report what we retire'])]
    for x, w, h1, sub, items in levers:
        o.append(f"<rect x='{x}' y='206' width='{w}' height='114' rx='8' style='fill:var(--surface2);stroke:var(--line);stroke-width:1.5'/>")
        o.append(T(x + w / 2, 228, h1, 'sv-t', 'middle', bold=True, size=14))
        o.append(T(x + w / 2, 245, sub, 'sv-tm', 'middle', size=12))
        for i, it in enumerate(items):
            o.append(T(x + w / 2, 270 + i * 19, it, 'sv-t', 'middle', size=13))
    o.append('</g></svg>')
    return ''.join(o)

def svg_riskladder():
    mid = 'rl-ah'
    steps = [('Safety, environmental, regulatory', 'Protect people and permits; may be required'),
             ('Defensive', 'Keep the volume we make today'),
             ('Cost reduction', 'Raise the margin over variable cost'),
             ('Product expansion', 'More volume, higher productivity'),
             ('New markets and products', 'New revenue; prove the market first')]
    h, gap, top = 44, 8, 10
    lab = ('Five kinds of capital projects, stacked from the bottom: ' + '; '.join(f'{a.lower()}: {b.lower()}' for a, b in steps) +
           '. An arrow climbing beside them reads: increasing complexity, increasing risk, more analysis required.')
    o = [f"<svg viewBox='0 0 640 272'><title>Kinds of capital projects, by risk</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    for i, (a, b) in enumerate(steps):
        y = top + (4 - i) * (h + gap)
        w = 300 + 50 * i
        o.append(f"<rect x='12' y='{y}' width='{w}' height='{h}' rx='8' class='sv-g3'><title>{x_(a)}: {x_(b.lower())}</title></rect>")
        o.append(T(24, y + 19, a, 'sv-t', bold=True, size=13))
        o.append(T(24, y + 36, b, 'sv-tm', size=12))
    yb = top + 4 * (h + gap) + h
    o.append(arrow(540, yb, 540, top + 3, mid))
    for i, t in enumerate(['Increasing', 'complexity,', 'increasing', 'risk, more', 'analysis', 'required']):
        o.append(T(554, 96 + i * 17, t, 'sv-t', size=12.5))
    o.append('</g></svg>')
    return ''.join(o)

def svg_tvm():
    mid = 'tv-ah'
    cols = [(110, 'Today'), (320, 'In 1 year'), (530, 'In 2 years')]
    rows = [(50, 'Growing forward at 10% a year', ['$100.00', '$110.00', '$121.00'], 0, '× 1.10', 1,
             ['$100 today', 'Grows to $110.00 in a year', 'Grows to $121.00 in two years']),
            (134, 'Discounting back at 10% a year', ['$82.64', '$90.91', '$100.00'], 2, '÷ 1.10', -1,
             ['Worth $82.64 today', 'Worth $90.91 a year from now', '$100 arriving in two years'])]
    lab = ('Two timelines at 10% a year. Growing forward: 100 dollars today becomes 110 dollars in one year and 121 dollars in two years, multiplying by 1.10 each year. '
           'Discounting back: 100 dollars that arrives in two years is worth 90.91 dollars a year from now and 82.64 dollars today, dividing by 1.10 each year.')
    o = [f"<svg viewBox='0 0 640 216'><title>The time value of money at 10% a year</title>{marker(mid)}", f"<g role='img' aria-label='{aria(lab)}'>"]
    for x, name in cols:
        o.append(T(x, 20, name, 'sv-t', 'middle', bold=True, size=13))
    bw, bh = 120, 36
    for ytitle, title, vals, start, op, d, tips in rows:
        o.append(T(12, ytitle, title, 'sv-tm', size=12))
        yb = ytitle + 8
        yc = yb + bh / 2
        for i in range(2):
            xa, xb = cols[i][0] + bw / 2, cols[i + 1][0] - bw / 2
            o.append(arrow(xa + 4, yc, xb - 4, yc, mid) if d > 0 else arrow(xb - 4, yc, xa + 4, yc, mid))
            o.append(T((xa + xb) / 2, yc - 8, op, 'sv-t', 'middle', bold=True, size=12))
        for i, (x, _) in enumerate(cols):
            hi = i == start
            o.append(f"<rect x='{x - bw / 2:.0f}' y='{yb}' width='{bw}' height='{bh}' rx='8' class='{'sv-g1' if hi else 'sv-g3'}'><title>{x_(tips[i])}</title></rect>")
            o.append(T(x, yb + 24, vals[i], 'sv-tw' if hi else 'sv-t', 'middle', bold=True, size=15))
    o.append(T(320, 204, 'At 10% a year, $82.64 today, $90.91 in a year and $100 in two years are all worth the same.', 'sv-tm', 'middle', size=12))
    o.append('</g></svg>')
    return ''.join(o)

def svg_cagr():
    yrs = ['Jan 2005', 'Jan 2006', 'Jan 2007', 'Jan 2008']
    act = [10000, 13000, 14000, 19500]
    r = (19500 / 10000) ** (1 / 3) - 1
    st = [10000 * (1 + r) ** i for i in range(4)]
    x0, x1, y0, y1, vlo, vhi = 84, 556, 46, 290, 8000, 20000
    X = lambda i: x0 + 14 + (x1 - x0 - 14) * i / 3  # first point sits clear of the axis labels
    Y = lambda v: y0 + (y1 - y0) * (vhi - v) / (vhi - vlo)
    dash = "style='stroke-dasharray:7 5'"
    lab = ("Line chart of the guide's example. The actual value went from 10,000 dollars in January 2005 to 13,000 in 2006, up 30%; 14,000 in 2007, up 8%; "
           "and 19,500 in 2008, up 39%. A dashed line shows steady growth at the compound annual growth rate, 24.9% a year: about 12,493, then 15,608, then 19,500. "
           "Both lines start and end at the same values.")
    o = ["<svg class='bechart' viewBox='0 0 640 344'><title>Actual growth vs steady growth at the CAGR</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(f"<line x1='{x0}' y1='16' x2='{x0 + 26}' y2='16' class='ser s1'/><circle cx='{x0 + 13}' cy='16' r='4.5' class='mk s1'/>")
    o.append(T(x0 + 34, 20.5, 'Actual value', size=12.5))
    o.append(f"<line x1='{x0 + 140}' y1='16' x2='{x0 + 166}' y2='16' class='ser s3' {dash}/>")
    o.append(T(x0 + 174, 20.5, 'Steady growth at the CAGR, 24.9% a year', size=12.5))
    for v in range(8000, 20001, 2000):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='gl'/>")
        o.append(T(x0 - 8, Y(v) + 4, f'${v // 1000}K', 'sv-tm', 'end', size=12))
    o.append(f"<line x1='{x0}' y1='{y1}' x2='{x1}' y2='{y1}' class='ax'/>")
    for i, yname in enumerate(yrs):
        o.append(f"<line x1='{X(i):.1f}' y1='{y1}' x2='{X(i):.1f}' y2='{y1 + 5}' class='ax'/>")
        o.append(T(X(i), y1 + 19, yname, 'sv-tm', 'middle', size=12))
    o.append(T((x0 + x1) / 2, y1 + 42, "The participant's guide's example: $10,000 invested in January 2005", 'sv-tm', 'middle', size=12))
    o.append(f"<text transform='translate(18 {(y0 + y1) / 2:.0f}) rotate(-90)' class='sv-tm' text-anchor='middle' style='font-size:12px'>Value of the investment</text>")
    o.append("<polyline points='" + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(st)) + f"' class='ser s3' {dash}/>")
    o.append("<polyline points='" + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(act)) + "' class='ser s1'/>")
    for i, v in enumerate(st):
        if 0 < i < 3:
            o.append(f"<circle cx='{X(i):.1f}' cy='{Y(v):.1f}' r='4' class='mk s3'><title>Steady path, {yrs[i]}: about ${v:,.0f}</title></circle>")
    growth = ['', '+30%', '+8%', '+39%']
    for i, v in enumerate(act):
        t = f'Actual, {yrs[i]}: ${v:,}' + (f' ({growth[i]} on the year before)' if i else '')
        o.append(f"<circle cx='{X(i):.1f}' cy='{Y(v):.1f}' r='5' class='mk s1'><title>{x_(t)}</title></circle>")
    o.append(T(156, 210, '+30%', 'sv-t', 'end', bold=True, size=13, halo=True))
    o.append(T(340, 196, '+8%', 'sv-t', 'middle', bold=True, size=13, halo=True))
    o.append(T(470, 134, '+39%', 'sv-t', 'start', bold=True, size=13, halo=True))
    o.append(T(X(0) + 10, Y(10000) + 18, '$10,000', 'sv-t', 'start', size=12, halo=True))
    o.append(T(X(3) + 10, Y(19500) + 4, '$19,500', 'sv-t', 'start', size=12, halo=True))
    o.append(T(432, 100, 'Steady: +24.9% every year', 'sv-t', 'end', size=12.5, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

ROABONUS = [(0, 0), (11.75, 0), (20, 5.9), (30, 12.7), (40, 19.6), (48, 25), (60, 26.5), (80, 28.7), (100, 31)]

def svg_roabonus():
    pts = ROABONUS
    x0, x1, y0, y1 = 70, 600, 30, 290
    X = lambda v: x0 + (x1 - x0) * v / 100
    Y = lambda v: y0 + (y1 - y0) * (35 - v) / 35
    lab = ("Line chart of BA V's 2017 ROA bonus curve, read from its chart. The bonus is zero until financial ROA reaches about 12%. "
           "It then climbs about 0.7 of a point for each point of ROA, to about 25% at 48% ROA, and flattens to about a tenth of a point per point, reaching about 31% at 100% ROA. "
           "Read points: 20% ROA, about 5.9% bonus; 30%, 12.7%; 40%, 19.6%; 60%, 26.5%; 80%, 28.7%.")
    o = ["<svg class='bechart' viewBox='0 0 640 342'><title>BA V's 2017 ROA bonus curve</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    for v in range(5, 36, 5):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='gl'/>")
    for v in range(0, 36, 5):
        o.append(T(x0 - 8, Y(v) + 4, f'{v}%', 'sv-tm', 'end', size=12))
    o.append(f"<line x1='{x0}' y1='{y1}' x2='{x1}' y2='{y1}' class='ax'/>")
    for v in range(0, 101, 10):
        o.append(f"<line x1='{X(v):.1f}' y1='{y1}' x2='{X(v):.1f}' y2='{y1 + 5}' class='ax'/>")
        o.append(T(X(v), y1 + 19, f'{v}%', 'sv-tm', 'middle', size=12))
    o.append(T((x0 + x1) / 2, y1 + 42, "Division's financial ROA (lesson 8.1's formula)", 'sv-tm', 'middle', size=12))
    o.append(f"<text transform='translate(18 {(y0 + y1) / 2:.0f}) rotate(-90)' class='sv-tm' text-anchor='middle' style='font-size:12px'>ROA bonus payout</text>")
    o.append("<polyline points='" + ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in pts) + "' class='ser s1'/>")
    for a, b in pts[1:]:
        t = 'Starts paying at about 12% financial ROA' if a == 11.75 else f'At {a:g}% financial ROA: about {b:g}% bonus'
        o.append(f"<circle cx='{X(a):.1f}' cy='{Y(b):.1f}' r='4.5' class='mk s1'><title>{x_(t)}</title></circle>")
    o.append(T(X(19), Y(1.5), '← Starts paying at about 12% ROA', 'sv-t', size=12.5, halo=True))
    o.append(T(X(2), Y(24), 'Steep part: about 0.7 point', 'sv-t', size=12.5, halo=True))
    o.append(T(X(2), Y(24) + 16, 'of bonus per point of ROA', 'sv-t', size=12.5, halo=True))
    o.append(T(X(100), Y(33.6), 'Flatter above 48%: about 0.1 point per point', 'sv-t', 'end', size=12.5, halo=True))
    o.append('</g></svg>')
    return ''.join(o)

def svg_abc():
    A = [100, 95, 85, 75, 65, 55, 45, 35]
    B = [100] * 8
    C = [100, 105, 110, 115, 120, 125, 130, 135]
    x0, x1, y0, y1, vmax = 70, 500, 40, 290, 140
    X = lambda i: x0 + 14 + (x1 - x0 - 14) * i / 7  # first point sits clear of the axis labels
    Y = lambda v: y0 + (y1 - y0) * (vmax - v) / vmax
    lab = ("Line chart of profits by year for three companies, in millions of dollars, read from BA V's chart. All three earn 100 in year 1. "
           "Company C grows by 5 a year to 135 in year 8: 940 over eight years. Company B stays at 100: 800. Company A shrinks to 35: about 555. "
           "So C is worth the most, then B, then A.")
    o = ["<svg class='bechart' viewBox='0 0 640 340'><title>Same profit this year, different futures</title>", f"<g role='img' aria-label='{aria(lab)}'>"]
    o.append(T(x0, 20, 'All three earn $100M in year 1. Which is worth more?', 'sv-tm', size=12.5))
    for v in range(0, 141, 20):
        o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='{'ax' if v == 0 else 'gl'}'/>")
        o.append(T(x0 - 8, Y(v) + 4, f'${v}M' if v else '$0', 'sv-tm', 'end', size=12))
    for i in range(8):
        o.append(f"<line x1='{X(i):.1f}' y1='{y1}' x2='{X(i):.1f}' y2='{y1 + 5}' class='ax'/>")
        o.append(T(X(i), y1 + 19, str(i + 1), 'sv-tm', 'middle', size=12))
    o.append(T((x0 + x1) / 2, y1 + 42, "Year (BA V's chart starts in 2017)", 'sv-tm', 'middle', size=12))
    o.append(f"<text transform='translate(18 {(y0 + y1) / 2:.0f}) rotate(-90)' class='sv-tm' text-anchor='middle' style='font-size:12px'>Profit a year</text>")
    series = [('C', C, 's3', 'growing', 940), ('B', B, 's1', 'flat', 800), ('A', A, 's2', 'shrinking', 555)]
    for name, vals, cls, kind, tot in series:
        o.append("<polyline points='" + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals)) + f"' class='ser {cls}'/>")
        for i, v in enumerate(vals):
            if i:
                o.append(tip(X(i), Y(v), f'Company {name}, year {i + 1}: about ${v}M', r=8))
        ye = Y(vals[-1])
        o.append(T(x1 + 12, ye - 2, f'{name}: {kind}', 'sv-t', bold=True, size=13))
        o.append(T(x1 + 12, ye + 14, f'8 years: ${tot}M', 'sv-tm', size=12))
    o.append(f"<circle cx='{X(0):.1f}' cy='{Y(100):.1f}' r='5' class='mk' style='stroke:var(--text2)'><title>All three companies earn $100 million in year 1</title></circle>")
    o.append('</g></svg>')
    return ''.join(o)

SVGS.update({
    'roatree': (svg_roatree, 'What drives ROA: earn more, carry less, invest wisely', "The formula is BA V's division ROA (slide 38). The levers summarize lesson 8.2."),
    'riskladder': (svg_riskladder, 'Kinds of capital projects, from lowest to highest risk', "Order and arrow wording from BA V, slide 58. The gray line under each kind is our summary of slide 57."),
    'tvm': (svg_tvm, 'The time value of money at 10% a year', 'From BA V, slide 60. BA V shows $90.90; the exact value is $90.91. Hover over a box for what it means.'),
    'cagr': (svg_cagr, "The guide's CAGR example: the actual path vs a steady path", "From the participant's guide. The steady path grows 24.9% every year; both paths start at $10,000 and end at $19,500. Hover over a point for its value."),
    'roabonus': (svg_roabonus, "BA V's ROA bonus curve, 2017", "Read from BA V's 2017 chart (slide 46), so every value is approximate, and the plan may have changed since. Ask your controller for your division's current curve. Hover over a point for its reading."),
    'abc': (svg_abc, 'Same profit this year, different futures', "From BA V, slide 81. Later years are read from the chart, so they're approximate. Hover over a line for its values."),
})
FX.update({
    'roasimple': [r"\text{ROA} = \frac{\text{What we earn}}{\text{What we've invested to earn it}}",
                  r"\frac{\$50\text{M}}{\$200\text{M}} = 25\%\qquad\frac{\$50\text{M}}{\$500\text{M}} = 10\%"],
    'roadiv': [r"\text{ROA} = \frac{\text{DC} + \text{Depreciation}}{\text{Current assets} + \tfrac{1}{2}\times\text{Fixed assets}}"],
    'decbase': [r"\text{Asset base} = \$282\text{M} + \tfrac{1}{2}\times\$826\text{M} = \$282\text{M} + \$413\text{M} = \$695\text{M}",
                r"\text{At an illustrative \$250M of DC + depreciation: }\frac{\$250\text{M}}{\$695\text{M}}\approx 36\%"],
    'roatext': [r"\text{ROA (annual report)} = \frac{\text{Net income}}{\text{Average total assets}}",
                r"\text{Nucor 2025: }\frac{\$1{,}744}{\$34{,}522}\approx 5.1\%\quad(\$\text{ millions})"],
    'roamoves': [r"\text{Start: }\frac{250}{695} = 36.0\%",
                 r"\text{Cut \$10M of inventory: }\frac{250}{695 - 10} = \frac{250}{685} = 36.5\%",
                 r"\text{Add a \$10M project that earns nothing yet: }\frac{250}{695 + 5} = \frac{250}{700} = 35.7\%"],
    'roarule': [r"\text{A project lifts ROA when its yearly DC + depreciation} > \text{ROA}\times\tfrac{1}{2}\times\text{its cost}",
                r"36\%\times\tfrac{1}{2}\times\$10\text{M} = \$1.8\text{M a year}\qquad\frac{250 + 2.5}{695 + 5} = \frac{252.5}{700}\approx 36.1\%"],
    'avg13': [r"\$20\text{M}\times\frac{11\text{ month-ends}}{13\text{ month-ends}}\approx\$16.9\text{M still in the average}"],
    'tvm': [r"\text{Future value} = \text{Today's value}\times(1 + r)^{n}\qquad\$100\times 1.10^{2} = \$121",
            r"\text{Value today} = \frac{\text{Future value}}{(1 + r)^{n}}\qquad\frac{\$100}{1.10^{2}} = \$82.64"],
    'hurdle': [r"\text{Hurdle rate} = \text{Cost of funds} + \text{Project risk} = 8\% + 12\% = 20\%"],
    'npvirr': [r"\text{NPV} = \frac{\text{Cash}_1}{1 + r} + \frac{\text{Cash}_2}{(1 + r)^{2}} + \cdots + \frac{\text{Cash}_n}{(1 + r)^{n}} - \text{Cost}",
               r"\text{IRR} = \text{the rate } r \text{ that makes NPV} = 0",
               r"\text{Payback} = \frac{\text{Cost}}{\text{Cash a year}}"],
    'furnace': [r"\text{Payback} = \frac{\$1{,}000\text{K}}{\$500\text{K a year}} = 2\text{ years}",
                r"\text{NPV at 20\%} = \frac{500}{1.2} + \frac{500}{1.2^{2}} + \cdots + \frac{500}{1.2^{5}} - 1{,}000 = 500\times 2.991 - 1{,}000\approx +\$495\text{K}",
                r"\text{IRR: }\frac{500}{1 + r} + \cdots + \frac{500}{(1 + r)^{5}} = 1{,}000\ \Rightarrow\ r\approx 41\%"],
    'aftertax': [r"\text{Cash a year} = (\text{Revenue} - \text{Cash costs})\times(1 - \text{Tax rate}) + \text{Depreciation}\times\text{Tax rate}"],
    'cagr': [r"\text{CAGR} = \left(\frac{\text{End value}}{\text{Start value}}\right)^{1/\text{years}} - 1",
             r"\left(\frac{\$19{,}500}{\$10{,}000}\right)^{1/3} - 1 = 1.95^{1/3} - 1\approx 24.9\%"],
    'double': [r"\text{Double in 7 years: } 2^{1/7} - 1\approx 10.4\%\text{ a year}\qquad\text{in 5 years: } 2^{1/5} - 1\approx 14.9\%\text{ a year}"],
    'nucorcagr': [r"\text{Nucor's net earnings, 2016 to 2025: }\left(\frac{\$2{,}038\text{M}}{\$900\text{M}}\right)^{1/9} - 1\approx 9.5\%\text{ a year}"],
    'prodbonus': [r"\text{Base pay} = \text{Wage}\times\text{Actual time}\qquad\text{Bonus} = \text{Wage}\times(\text{Allowed time} - \text{Actual time})",
                  r"\text{Total pay} = \text{Wage}\times\text{Allowed time} = \$15\times 100 = \$1{,}500",
                  r"\text{(whenever the team beats the allowed time)}"],
    'fcfval': [r"\text{FCF} = \text{Net income} + \text{Non-cash charges} + \text{Interest}\times(1 - \text{Tax rate})",
               r"\qquad{} - \text{Capital spending} - \text{Increase in current assets} + \text{Increase in current liabilities}"],
    'ev': [r"\text{Market cap} = \text{Share price}\times\text{Shares}",
           r"\text{Enterprise value} = \text{Market cap} + \text{Debt} - \text{Cash}",
           r"\text{BA V's shortcut: enterprise value}\approx\text{EBITDA}\times 10"],
    'nucorev': [r"\text{Market cap}\approx\$145.23\times 229.3\text{M shares}\approx\$33.3\text{B}",
                r"\text{EV}\approx\$33.3\text{B} + \$7.1\text{B} - \$2.7\text{B}\approx\$37.7\text{B}",
                r"\frac{\text{EV}}{\text{EBITDA}}\approx\frac{\$37.7\text{B}}{\$4.2\text{B}}\approx 9"],
    'pe': [r"\text{P/E} = \frac{\text{Share price}}{\text{Earnings per share}} = \frac{\$145.23}{\$7.52}\approx 19"],
    'dupont': [r"\text{ROE} = \frac{\text{Net income}}{\text{Equity}} = \frac{\text{Net income}}{\text{Assets}}\times\frac{\text{Assets}}{\text{Equity}} = \text{ROA}\times\text{Leverage}",
               r"\text{Nucor 2025: } 5.1\%\times 1.67\approx 8.5\%",
               r"\text{Same ROA, \$2.50 of assets per \$1 of equity: } 5.1\%\times 2.50\approx 12.8\%"],
    'quick': [r"\text{Quick ratio} = \frac{\text{Cash} + \text{Receivables}}{\text{Current liabilities}}",
              r"\text{Nucor 2025: }\frac{\$2{,}260 + \$3{,}105}{\$4{,}004}\approx 1.34\qquad\text{With short-term investments: }\frac{\$5{,}804}{\$4{,}004}\approx 1.45"],
})
TEX = {}
for k, lines in FX.items():
    for i, t in enumerate(lines):
        TEX[f'fx:{k}:{i}'] = t
for n, ch in CHS.items():
    for s in ch['sections']:
        for j, e in enumerate(s.get('equations') or []):
            TEX[f'eq:{n}:{s["id"]}:{j}'] = e['latex']
json.dump(TEX, open(f'{TMP}/tex_in.json', 'w'))
r = subprocess.run(['node', os.path.join(B, 'render_tex.js'), f'{TMP}/tex_in.json', f'{TMP}/tex_out.json'], capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip())
HTML = json.load(open(f'{TMP}/tex_out.json'))
for k, v in HTML.items():
    if isinstance(v, dict):
        err(f'KaTeX error in {k}: {v["error"]}')

# ---------------------------------------------------------------- tools present in the app
APP = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
TOOLS = set(re.findall(r'TOOLS\.([a-z]+)=', APP))

# ---------------------------------------------------------------- chapters
VBYID, placed = {}, {}
out = {}
for n, ch in CHS.items():
    secs = []
    for s in ch['sections']:
        blocks = []
        for b in s.get('blocks', []):
            t = b['t']
            if t == 'svg':
                fn, cap, note = SVGS[b['id']]
                svg = fn()
                blocks.append({'t': 'svgfig', 'cap': cap, 'svg': svg, **({'tnote': note} if note else {})})
                continue
            if t == 'fx':
                blocks.append({'t': 'fx', 'h': [HTML[f'fx:{b["id"]}:{i}'] for i in range(len(FX[b['id']]))]})
                continue
            if t == 'tool' and b['id'] not in TOOLS:
                err(f'{s["id"]}: tool {b["id"]} not in the app')
            if t == 'vid':
                if b['id'] not in V: err(f'{s["id"]}: unknown video {b["id"]}')
                elif b['id'] in placed: err(f'video {b["id"]} placed twice')
                else: placed[b['id']] = (n, s['id'])
            if t == 'tbl':
                if isinstance(b.get('notes'), str):  # the app expects a list of notes
                    b = dict(b); b['notes'] = [b['notes']]
                ncol = len(b['head'][0]) if b.get('head') else len(b['rows'][0])
                for row in b['rows']:
                    if len(row) != ncol: err(f'{s["id"]}: table "{b.get("cap")}" row has {len(row)} cells, expected {ncol}')
            blocks.append(b)
        eqs = []
        for j, e in enumerate(s.get('equations') or []):
            e = dict(e); e['html'] = HTML.get(f'eq:{n}:{s["id"]}:{j}') if isinstance(HTML.get(f'eq:{n}:{s["id"]}:{j}'), str) else None
            eqs.append(e)
        for qi, q in enumerate(s.get('check') or []):
            if not (0 <= q['answer'] < len(q['opts'])): err(f'{s["id"]} check {qi}: answer out of range')
            if len(set(q['opts'])) != len(q['opts']): err(f'{s["id"]} check {qi}: duplicate options')
            if not q.get('why'): err(f'{s["id"]} check {qi}: no explanation')
        if not s['id'].endswith('.0'):
            for k in ('takeaways', 'team', 'check'):
                if not s.get(k): err(f'{s["id"]}: missing {k}')
            for k in ('src', 'nucor'):
                if not s.get(k): print(f'note: {s["id"]} has no {k}')
        sec = {'id': s['id'], 'title': s['title'], 'blocks': blocks, 'quizzes': [],
               'takeaways': s.get('takeaways', []), 'nucor': s.get('nucor'), 'check': s.get('check', []),
               'equations': eqs, 'tables': [], 'visual': None, 'team': s.get('team'), 'src': s.get('src', [])}
        if s.get('deep'):
            sec['deep'] = True; sec['teaser'] = s.get('teaser', '')
        secs.append(sec)
    ids = {s['id'] for s in secs}
    for v in ch.get('extraVocab', []):
        if v.get('section') and v['section'] not in ids: err(f'ch{n} extraVocab {v["term"]}: no section {v["section"]}')
    out[n] = {'n': n, 'title': ch['title'], 'tagline': ch.get('tagline', ''), 'why': ch.get('why', ''),
              'takeaways': ch.get('takeaways', []), 'keyTerms': ch.get('keyTerms', []), 'aliases': {},
              'extraVocab': ch.get('extraVocab', []), 'sections': secs,
              'videos': [b['id'] for s in secs for b in s['blocks'] if b['t'] == 'vid']}

# videos: where each one sits decides its chapter and lesson
for vid, (title, url, vch, vsec, why, length, channel, beyond, nucor) in V.items():
    if vid not in placed:
        err(f'video {vid} is not placed in any lesson'); continue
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
    if len(d) >= 260: print(f'note: long definition (no flashcard): {term}')
    gloss.append({'id': i, 'raw': term.upper(), 'term': term, 'base': base, 'acr': acr, 'def': d,
                  'keyIn': sorted(keyIn), 'aliases': list(al), 'ch': ch})
for n, c in out.items():
    for k in c['keyTerms']:
        if not any(g['raw'] == k.upper() or g['base'].upper() == k.upper() for g in gloss):
            err(f'ch{n} key term {k} not in glossary')

# ---------------------------------------------------------------- capstone
CAPOUT = None
if os.path.exists(os.path.join(C, 'capstone.py')):
    CAPOUT = mod('capstone').CAP
    secids = {(n, s['id']) for n, c in out.items() for s in c['sections']}
    def cap_links(where, links):
        for l in links:
            if (l[0], l[1]) not in secids: err(f'capstone {where}: no lesson {l[0]}/{l[1]}')
    for i, wu in enumerate(CAPOUT['warmups']): cap_links(f'warm-up {i + 1}', wu['links'])
    for st in CAPOUT['model']['steps']: cap_links(f'model step "{st["h"]}"', st['links'])
    used = sorted(i for wk in CAPOUT['weeks'] for i in wk.get('warm', []))
    if used != list(range(len(CAPOUT['warmups']))): err(f'capstone warm-ups placed {used}')
    ids = [q['id'] for q in CAPOUT['decisions']]
    if ids != ['orders', 'terms', 'scrap', 'delay', 'spare', 'cap']: err(f'capstone decisions {ids}')
    for q in CAPOUT['decisions']:
        if not 0 <= q['week'] < len(CAPOUT['weeks']): err(f'capstone decision {q["id"]}: no week {q["week"]}')
    Pc, md = CAPOUT['params'], CAPOUT['model']['d']
    if (Pc['capTons'] != Pc['rate'] * Pc['hours'] or Pc['openTons'] != Pc['capTons'] - Pc['bookedTons']
            or sum(c['tons'] for c in Pc['contracts']) != Pc['bookedTons'] or Pc['openGalv'] != Pc['galvHours'] - Pc['galvBooked']):
        err('capstone capacity numbers do not add up')
    mt = sum(Pc['orders'][k]['tons'] for k in md['orders'])
    mg = sum(Pc['orders'][k]['tons'] / Pc['orders'][k]['galv'] for k in md['orders'] if Pc['orders'][k]['galv'])
    if mt > Pc['openTons'] or mg > Pc['openGalv']: err('capstone model plan is over capacity')
    for q in CAPOUT['decisions']:
        if q['type'] == 'radio' and not any(o[0] == md[q['id']] for o in q['opts']): err(f'capstone model answer for {q["id"]} is not an option')
    for blk in [b for wk in CAPOUT['weeks'] for b in wk['blocks']] + CAPOUT['mill']:
        if blk['t'] == 'tbl' and any(len(r) != len(blk['headers']) for r in blk['rows']): err(f'capstone table "{blk["cap"]}" has ragged rows')

# ---------------------------------------------------------------- write
if ERR:
    print('\n'.join('ERROR ' + e for e in ERR)); sys.exit(1)
def w(name, var, obj):
    with open(os.path.join(SITE, 'data', name), 'w', encoding='utf-8') as f:
        f.write('window.MBA=window.MBA||{};' + var + '=' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + ';')
w('course.js', 'MBA.course', COURSE)
w('glossary.js', 'MBA.glossary', gloss)
w('videos.js', 'MBA.videos', VBYID)
if CAPOUT: w('capstone.js', 'MBA.capstone', CAPOUT)
elif os.path.exists(os.path.join(SITE, 'data', 'capstone.js')): os.remove(os.path.join(SITE, 'data', 'capstone.js'))
for n, c in out.items():
    with open(os.path.join(SITE, 'data', f'ch{n}.js'), 'w', encoding='utf-8') as f:
        f.write('window.MBA=window.MBA||{};MBA.ch=MBA.ch||{};MBA.ch[%d]=' % n + json.dumps(c, ensure_ascii=False, separators=(',', ':')) + ';')
nq = sum(len(s['check']) for c in out.values() for s in c['sections'])
nl = sum(1 for c in out.values() for s in c['sections'] if not s['id'].endswith('.0'))
print(f'chapters {sorted(out)} | lessons {nl} | quick checks {nq} | videos {len(VBYID)} | glossary {len(gloss)} | formulas {len(TEX)} | capstone {"yes" if CAPOUT else "no"}')
print('written:', {f: os.path.getsize(os.path.join(SITE, 'data', f)) for f in sorted(os.listdir(os.path.join(SITE, 'data')))})
