# BA-TAG diagrams, drawn with the same SVG classes as BA101's so they follow the light and dark themes.
# make() returns {id: (draw function, caption, note)}; lessons place them with {"t": "svg", "id": ...}.


def make(T, tip, marker, arrow, bar, x_):

    def axis():
        """Day 5: the scenario's two quarters on a truncated axis and on an honest one."""
        q1, q2, top, bot, H = 185, 192, 54, 236, 182
        o = ["<svg viewBox='0 0 640 300'><title>The same two quarters on two y-axes</title>",
             "<g role='img' aria-label='Quarterly revenue of $185 million and $192 million drawn twice. With the axis starting at $180 million, "
             "the second bar looks 2.4 times as tall. With the axis starting at zero, the bars look almost the same: the real change is 3.8%.'>"]
        for x0, lo, hi, ticks, head, sub in ((40, 180, 195, (180, 185, 190, 195), 'Axis starts at $180M', 'Looks like a jump of about 140%'),
                                            (360, 0, 200, (0, 100, 200), 'Axis starts at $0', 'The real change: +3.8%')):
            y = lambda v: bot - (v - lo) / (hi - lo) * H
            o.append(T(x0 + 120, 24, head, 'sv-t', 'middle', bold=True, size=15))
            o.append(f"<line x1='{x0 + 30}' y1='{top - 6}' x2='{x0 + 30}' y2='{bot}' class='sv-line'/>")
            o.append(f"<line x1='{x0 + 30}' y1='{bot}' x2='{x0 + 240}' y2='{bot}' class='sv-line'/>")
            for t in ticks:
                o.append(T(x0 + 24, y(t) + 4, f'${t}M', 'sv-tm', 'end', size=12))
            for i, (v, lab) in enumerate(((q1, 'Q1'), (q2, 'Q2'))):
                bx = x0 + 60 + i * 95
                o.append(bar(bx, y(v), 60, bot - y(v), 'sv-g1' if i else 'sv-g2', f'{lab}: ${v}M'))
                o.append(T(bx + 30, y(v) - 8, f'${v}M', 'sv-t', 'middle', bold=True, size=13))
                o.append(T(bx + 30, bot + 18, lab, 'sv-tm', 'middle', size=12))
            o.append(T(x0 + 135, 284, sub, 'sv-t', 'middle', size=13))
        o.append("</g></svg>")
        return ''.join(o)

    def line():
        """Day 10: the scenario's three-step line; coating caps it."""
        steps = (('Cutting', 200), ('Coating', 150), ('Packaging', 250))
        mid = 'ln-ah'
        o = [f"<svg viewBox='0 0 640 230'><title>A line moves only as fast as its slowest step</title>{marker(mid)}",
             "<g role='img' aria-label='Cutting can do 200 tons a day, coating 150 and packaging 250. Coating is the bottleneck, "
             "so the whole line makes 150 tons a day, whatever cutting can do.'>"]
        for i, (name, cap) in enumerate(steps):
            x = 30 + i * 205
            w, h = 170, 30 + cap * 0.36
            yb = 150
            cls, tc = ('sv-warn', 'sv-t') if cap == 150 else ('sv-g1', 'sv-tw')
            o.append(bar(x, yb - h, w, h, cls, f'{name}: {cap} tons a day'))
            o.append(T(x + w / 2, yb - h / 2 - 2, name, tc, 'middle', bold=True, size=15))
            o.append(T(x + w / 2, yb - h / 2 + 18, f'{cap} t/day', tc, 'middle', size=13))
            if i < 2:
                o.append(arrow(x + w + 4, 120, x + 201, 120, mid))
        o.append(T(320, 182, 'Coating is the bottleneck: the line makes 150 tons a day.', 'sv-t', 'middle', bold=True, size=14))
        o.append(T(320, 204, 'Faster cutting only piles up work in front of coating.', 'sv-tm', 'middle', size=13))
        o.append("</g></svg>")
        return ''.join(o)

    def ccc():
        """Day 31: Nucor's internal targets on one timeline: CCC = DSO + DIO - DPO."""
        k, x0 = 5.2, 40
        X = lambda d: x0 + d * k
        mid = 'cc-ah'
        o = [f"<svg viewBox='0 0 640 290'><title>The cash conversion cycle on one timeline</title>{marker(mid)}",
             "<g role='img' aria-label='Day 0: buy materials. Inventory is held 73 days (DIO), then sold and invoiced. Customers pay 30 days later (DSO), on day 103. "
             "Suppliers are paid on day 30 (DPO). Cash is tied up from day 30 to day 103: a cash conversion cycle of 73 days.'>"]
        rows = ((0, 73, 46, 'sv-g1', 'sv-tw', 'Inventory: DIO 73 days'),
                (73, 103, 46, 'sv-bl', 'sv-t', 'Receivables: DSO 30'),
                (0, 30, 104, 'sv-warn', 'sv-t', 'Payables: DPO 30'),
                (30, 103, 162, 'sv-g2', 'sv-t', 'Cash tied up: CCC = 30 + 73 − 30 = 73 days'))
        for a, b, y, cls, tcls, lab in rows:
            o.append(bar(X(a), y, X(b) - X(a), 34, cls, lab))
            o.append(T((X(a) + X(b)) / 2, y + 22, lab, tcls, 'middle', bold=True, size=13))
        o.append(f"<line x1='{X(0)}' y1='222' x2='{X(103) + 14}' y2='222' class='sv-arrow' marker-end='url(#{mid})'/>")
        for d, lab in ((0, 'Buy materials'), (30, 'Pay suppliers'), (73, 'Sell and invoice'), (103, 'Collect cash')):
            o.append(f"<line x1='{X(d):.1f}' y1='38' x2='{X(d):.1f}' y2='226' class='sv-dash'/>")
            o.append(T(X(d), 244, f'Day {d}', 'sv-t', 'middle', bold=True, size=12))
            o.append(T(X(d), 262, lab, 'sv-tm', 'middle', size=12))
        o.append(T(X(0), 28, 'Nucor’s internal targets, as given in the lesson', 'sv-tm', 'start', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def spread():
        """Day 14: two lines with the same 850-ton average and very different spread (illustrative days)."""
        A = [842, 858, 851, 836, 864, 849, 855, 846, 861, 839, 853, 857, 844, 845]
        B = [720, 1010, 640, 930, 1100, 760, 600, 980, 870, 690, 1050, 820, 700, 1030]
        assert sum(A) == 850 * 14 and sum(B) == 850 * 14, (sum(A), sum(B))
        x0, x1, top, bot, lo, hi = 70, 520, 40, 250, 550, 1150
        X = lambda i: x0 + i * (x1 - x0) / 13
        Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)
        o = ["<svg viewBox='0 0 640 300'><title>Same average, different spread</title>",
             "<g role='img' aria-label='Fourteen illustrative days. Line A stays between 836 and 864 tons a day. Line B swings between 600 and 1,100. "
             "Both average 850 tons a day.'>"]
        for v in (600, 850, 1100):
            o.append(f"<line x1='{x0}' y1='{Y(v):.1f}' x2='{x1}' y2='{Y(v):.1f}' class='{'sv-dash' if v == 850 else 'sv-line'}' style='opacity:{1 if v == 850 else .25}'/>")
            o.append(T(x0 - 8, Y(v) + 4, f'{v:,}', 'sv-tm', 'end', size=12))
        o.append(T(x0 - 8, top - 14, 'Tons a day', 'sv-tm', 'end', size=12))
        for i in (0, 6, 13):
            o.append(T(X(i), bot + 20, f'Day {i + 1}', 'sv-tm', 'middle', size=12))
        for vals, cls in ((B, 'sv-line'), (A, 'sv-lineg')):
            pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals))
            o.append(f"<polyline points='{pts}' class='{cls}' stroke-linejoin='round'/>")
        for name, vals in (('Line A', A), ('Line B', B)):
            for i, v in enumerate(vals):
                o.append(tip(X(i), Y(v), f'{name}, day {i + 1}: {v:,} tons', r=8))
        o.append(T(x1 + 12, Y(850) - 10, 'Line A: 836–864', 'sv-t', 'start', bold=True, size=13))
        o.append(T(x1 + 12, Y(850) + 8, 'steady', 'sv-tm', 'start', size=12))
        o.append(T(x1 + 12, Y(1030) + 4, 'Line B: 600–1,100', 'sv-t', 'start', bold=True, size=13))
        o.append(T(x1 + 12, Y(1030) + 22, 'swings', 'sv-tm', 'start', size=12))
        o.append(T(x1 + 12, Y(850) + 34, 'Both average 850', 'sv-tm', 'start', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def confound():
        """Day 15: a confounder drives both variables; the lesson's example and a mill example."""
        mid = 'cf-ah'
        o = [f"<svg viewBox='0 0 640 270'><title>A confounder drives both variables</title>{marker(mid)}",
             "<g role='img' aria-label='Left: hot weather raises both ice cream sales and drownings, so the two are correlated without either causing the other. "
             "Right, a mill example: the product mix a shift runs can drive both which shift it is and the defect rate, so the shift may not be the cause.'>"]
        for cx, top_lab, a_lab, b_lab in ((160, 'Hot weather', 'Ice cream sales', 'Drownings'),
                                          (480, 'Product mix run', 'Night shift', 'Defect rate')):
            o.append(bar(cx - 80, 30, 160, 44, 'sv-g1', f'Confounder: {top_lab}'))
            o.append(T(cx, 50, top_lab, 'sv-tw', 'middle', bold=True, size=14))
            o.append(T(cx, 66, 'the confounder', 'sv-tw', 'middle', size=12))
            for bx, lab in ((cx - 150, a_lab), (cx + 10, b_lab)):
                o.append(bar(bx, 160, 140, 44, 'sv-box', lab))
                o.append(T(bx + 70, 187, lab, 'sv-t', 'middle', bold=True, size=13))
            o.append(arrow(cx - 30, 76, cx - 78, 156, mid))
            o.append(arrow(cx + 30, 76, cx + 78, 156, mid))
            o.append(f"<line x1='{cx - 8}' y1='182' x2='{cx + 8}' y2='182' class='sv-dash'/>")
            o.append(T(cx, 228, 'Move together,', 'sv-tm', 'middle', size=12))
            o.append(T(cx, 244, 'but neither causes the other', 'sv-tm', 'middle', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def evtree():
        """Day 17: the scenario as a decision tree."""
        o = ["<svg viewBox='0 0 640 280'><title>The Day 17 choice as a decision tree</title>",
             "<g role='img' aria-label='Option A: 90% chance of gaining $2 million, 10% chance of losing $1 million, expected value $1.7 million. "
             "Option B: 60% chance of gaining $4 million, 40% chance of losing $3 million, expected value $1.2 million. A is higher.'>"]
        o.append(bar(20, 118, 70, 44, 'sv-box', 'Decision'))
        o.append(T(55, 145, 'Choose', 'sv-t', 'middle', bold=True, size=13))
        opts = ((70, 'Option A', 'EV $1.7M', 'sv-g1', 'sv-tw', (('90%', '+$2M', 0.9 * 2), ('10%', '−$1M', -0.1)), 'The higher expected value'),
                (210, 'Option B', 'EV $1.2M', 'sv-bl', 'sv-t', (('60%', '+$4M', 2.4), ('40%', '−$3M', -1.2)), ''))
        for y, name, ev, cls, tc, leaves, flag in opts:
            o.append(f"<line x1='90' y1='140' x2='190' y2='{y}' class='sv-line'/>")
            o.append(bar(190, y - 24, 130, 48, cls, f'{name}: {ev}'))
            o.append(T(255, y - 4, name, tc, 'middle', bold=True, size=14))
            o.append(T(255, y + 14, ev, tc, 'middle', size=13))
            for j, (p, out, contrib) in enumerate(leaves):
                ly = y - 30 + j * 60
                o.append(f"<line x1='320' y1='{y}' x2='420' y2='{ly}' class='sv-line'/>")
                o.append(T(370, (y + ly) / 2 - 6, p, 'sv-t', 'middle', bold=True, size=13, halo=True))
                o.append(bar(420, ly - 16, 90, 32, 'sv-box', f'{p} chance of {out}'))
                o.append(T(465, ly + 5, out, 'sv-t', 'middle', bold=True, size=13))
                o.append(T(522, ly + 5, f'{p} × {out}', 'sv-tm', 'start', size=12))
            if flag:
                o.append(T(255, y - 34, flag, 'sv-t', 'middle', bold=True, size=12))
        o.append(T(20, 268, 'Expected value = probability × outcome, added up. A: 1.8 − 0.1 = $1.7M. B: 2.4 − 1.2 = $1.2M.', 'sv-tm', 'start', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def dealtypes():
        """Day 26: deal types around a steel mill's supply chain."""
        mid = 'dt-ah'
        o = [f"<svg viewBox='0 0 640 290'><title>Deal types around a steel mill</title>{marker(mid)}",
             "<g role='img' aria-label='A supply chain runs from suppliers such as scrap and coating chemicals, to the steel mill, to fabricators, to builders. "
             "Buying a supplier or a customer is a vertical deal. Buying another steel mill is horizontal. Buying an unrelated business is a conglomerate deal.'>"]
        chain = (('Suppliers', 'scrap, chemicals'), ('Steel mill', 'the buyer'), ('Fabricator', 'a customer'), ('Builder', 'end user'))
        for i, (a, b) in enumerate(chain):
            x = 20 + i * 155
            cls, tc = ('sv-g1', 'sv-tw') if i == 1 else ('sv-box', 'sv-t')
            o.append(bar(x, 96, 135, 52, cls, f'{a}: {b}'))
            o.append(T(x + 67.5, 118, a, tc, 'middle', bold=True, size=14))
            o.append(T(x + 67.5, 136, b, tc, 'middle', size=12))
            if i < 3:
                o.append(arrow(x + 137, 122, x + 153, 122, mid))
        o.append(T(87, 60, 'Vertical,', 'sv-t', 'middle', bold=True, size=13))
        o.append(T(87, 77, 'toward suppliers', 'sv-tm', 'middle', size=12))
        o.append(T(397, 60, 'Vertical,', 'sv-t', 'middle', bold=True, size=13))
        o.append(T(397, 77, 'toward customers', 'sv-tm', 'middle', size=12))
        o.append(T(320, 20, 'Along the supply chain', 'sv-tm', 'middle', size=12))
        o.append(bar(175, 212, 135, 52, 'sv-g2', 'Another steel mill'))
        o.append(T(242.5, 234, 'Another mill', 'sv-t', 'middle', bold=True, size=14))
        o.append(T(242.5, 252, 'a competitor', 'sv-t', 'middle', size=12))
        o.append(f"<line x1='242.5' y1='150' x2='242.5' y2='210' class='sv-dash'/>")
        o.append(T(252, 186, 'Horizontal: same level', 'sv-t', 'start', bold=True, size=13))
        o.append(bar(470, 212, 150, 52, 'sv-box', 'Unrelated business'))
        o.append(T(545, 234, 'Unrelated business', 'sv-t', 'middle', bold=True, size=13))
        o.append(T(545, 252, 'outside the chain', 'sv-tm', 'middle', size=12))
        o.append(T(545, 200, 'Conglomerate', 'sv-t', 'middle', bold=True, size=13))
        o.append("</g></svg>")
        return ''.join(o)

    def football():
        """Day 27: three methods give three ranges (illustrative, built around the scenario's $50M EBITDA)."""
        x0, x1, lo, hi = 230, 610, 300, 500
        X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
        rows = (('Comparable companies', '6.5–7.5 × EBITDA', 325, 375, 'sv-g2'),
                ('Precedent transactions', '8.5–9.5 × EBITDA', 425, 475, 'sv-g1'),
                ('Discounted cash flow', 'made-up range', 380, 460, 'sv-bl'))
        o = ["<svg viewBox='0 0 640 250'><title>Three valuation methods, three ranges</title>",
             "<g role='img' aria-label='Illustrative ranges for a business with $50 million of EBITDA. Comparable companies: $325 to $375 million. "
             "Precedent transactions, which include a control premium: $425 to $475 million. A made-up DCF range: $380 to $460 million.'>"]
        for v in (300, 350, 400, 450, 500):
            o.append(f"<line x1='{X(v):.1f}' y1='30' x2='{X(v):.1f}' y2='192' class='sv-line' style='opacity:.25'/>")
            o.append(T(X(v), 212, f'${v}M', 'sv-tm', 'middle', size=12))
        for i, (name, sub, a, b, cls) in enumerate(rows):
            y = 40 + i * 52
            o.append(T(x0 - 12, y + 14, name, 'sv-t', 'end', bold=True, size=13))
            o.append(T(x0 - 12, y + 31, sub, 'sv-tm', 'end', size=12))
            o.append(bar(X(a), y, X(b) - X(a), 34, cls, f'{name}: ${a}M to ${b}M'))
            o.append(T(X(b) + 6, y + 22, f'${a}–{b}M', 'sv-t', 'start', size=12, halo=True))
        o.append(T(x0, 238, 'Enterprise value, illustrative: built around $50M of EBITDA', 'sv-tm', 'start', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def process():
        """Day 29: the stages of a deal, with the two where many deals are won or lost."""
        mid = 'pr-ah'
        stages = ('Strategy and targets', 'Approach and NDA', 'Valuation and LOI', 'Due diligence',
                  'Definitive agreement', 'Regulatory approval', 'Closing', 'Integration')
        o = [f"<svg viewBox='0 0 640 250'><title>The stages of an M&amp;A deal</title>{marker(mid)}",
             "<g role='img' aria-label='Eight stages in order: strategy and targets; approach and non-disclosure agreement; valuation and letter of intent; "
             "due diligence; definitive agreement; regulatory approval; closing; integration. Due diligence and integration are where many deals are won or lost.'>"]
        for i, name in enumerate(stages):
            row, col = divmod(i, 4)
            x, y = 20 + col * 155, 30 + row * 110
            hot = name in ('Due diligence', 'Integration')
            cls, tc = ('sv-warn', 'sv-t') if hot else ('sv-g1', 'sv-tw')
            o.append(bar(x, y, 135, 56, cls, f'Stage {i + 1}: {name}'))
            words = name.split(' ')
            if len(name) + 3 <= 16 or len(words) == 1:
                l1, l2 = name, ''
            elif len(words) == 2:
                l1, l2 = words
            else:
                l1, l2 = ' '.join(words[:2]), ' '.join(words[2:])
            o.append(T(x + 67.5, y + (24 if l2 else 33), f'{i + 1}. {l1}', tc, 'middle', bold=True, size=13))
            if l2:
                o.append(T(x + 67.5, y + 42, l2, tc, 'middle', bold=True, size=13))
            if col < 3:
                o.append(arrow(x + 137, y + 28, x + 153, y + 28, mid))
        o.append(f"<path d='M 562 88 L 562 104 L 87 104 L 87 136' class='sv-arrow' marker-end='url(#{mid})'/>")
        o.append(bar(20, 214, 14, 14, 'sv-warn', 'Highlighted stages'))
        o.append(T(42, 226, 'Where many deals are won or lost: risks found before closing, and integration after it', 'sv-tm', 'start', size=12))
        o.append("</g></svg>")
        return ''.join(o)

    def hub():
        """Day 30: one downtime event seen through four lenses, from the lesson."""
        o = ["<svg viewBox='0 0 640 270'><title>One event, four lenses</title>",
             "<g role='img' aria-label='A downtime event in the middle, connected to four questions: operations, was it the bottleneck; finance, fixed cost spread over fewer tons; "
             "data, random variation or a real signal; law, a reportable safety or environmental event.'>"]
        boxes = ((20, 24, 'Operations', 'Was it the bottleneck?'), (400, 24, 'Finance', 'Fixed cost over fewer tons'),
                 (20, 186, 'Data', 'Random noise or a real signal?'), (400, 186, 'Law', 'Reportable safety or permit event?'))
        for x, y, h, sub in boxes:
            o.append(f"<line x1='{x + 110}' y1='{y + 30}' x2='320' y2='135' class='sv-line'/>")
        for x, y, h, sub in boxes:
            o.append(bar(x, y, 220, 60, 'sv-box', f'{h}: {sub}'))
            o.append(T(x + 110, y + 25, h, 'sv-t', 'middle', bold=True, size=14))
            o.append(T(x + 110, y + 45, sub, 'sv-tm', 'middle', size=12))
        o.append(bar(235, 110, 170, 50, 'sv-g1', 'A downtime event'))
        o.append(T(320, 140, 'A downtime event', 'sv-tw', 'middle', bold=True, size=14))
        o.append("</g></svg>")
        return ''.join(o)

    return {
        'axis': (axis, 'Same data, two y-axes: the Day 5 scenario', 'Drawn for this course from the scenario’s numbers.'),
        'line': (line, 'Only the bottleneck sets the pace: the Day 10 scenario', 'Drawn for this course from the scenario’s numbers.'),
        'ccc': (ccc, 'The cash conversion cycle as a timeline', 'Drawn for this course from the targets in the lesson.'),
        'spread': (spread, 'Same average, different spread: the Day 14 scenario', 'Illustrative days, made up to match the scenario’s ranges and its 850-ton average.'),
        'confound': (confound, 'A confounder drives both variables', 'Drawn for this course: the lesson’s example on the left, a mill example on the right.'),
        'evtree': (evtree, 'The Day 17 choice as a decision tree', 'Drawn for this course from the scenario’s numbers.'),
        'dealtypes': (dealtypes, 'Deal types around a steel mill', 'Drawn for this course from the lesson’s definitions.'),
        'football': (football, 'Three methods, three ranges', 'Illustrative: comparable and precedent ranges use the scenario’s multiples ±0.5×; the DCF range is made up.'),
        'process': (process, 'The stages of an M&A deal', 'Drawn for this course from the stages in the lesson.'),
        'hub': (hub, 'One downtime event, four lenses', 'Drawn for this course from the lesson’s example.'),
    }
