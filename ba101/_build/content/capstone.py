# BA101 capstone: "Run the mill for a month".
# Riverbend Steel and every number here are made up for teaching. The page's engine
# (index.html, "capstone") reads PARAMS for its math; the tables below are built from the
# same PARAMS, so the text and the math can't drift apart. The derived numbers quoted in the
# answers were checked against an independent reference model (README, "Capstone check").

PARAMS = {
    'rate': 250,            # hot-end tons an hour
    'hours': 700,           # hot-end running hours this month
    'capTons': 175000,
    'bookedTons': 138000,
    'openTons': 37000,
    'galvHours': 600,
    'galvBooked': 400,
    'openGalv': 200,
    # booked before the month; cut last if hours are lost
    'contracts': [
        {'id': 'kHB', 'name': 'Hot band contracts', 'tons': 114000, 'price': 820, 'var': 650, 'pay': 31},
        {'id': 'kGV', 'name': 'Galvanized contracts', 'tons': 24000, 'price': 1010, 'var': 820, 'pay': 31},
    ],
    'fixed': 16000000,
    'dep': 4000000,
    'orders': {
        'A': {'tons': 20000, 'price': 700, 'var': 630, 'galv': None, 'pay': 31, 'product': 'hot band', 'who': 'A service center · hot band'},
        'B': {'tons': 10000, 'price': 610, 'var': 630, 'galv': None, 'pay': 31, 'product': 'hot band', 'who': 'A pipe maker · hot band'},
        'C': {'tons': 5000, 'price': 1050, 'var': 880, 'galv': 25, 'pay': 31, 'product': 'thin galvanized', 'who': 'An appliance maker · thin galvanized'},
        'D': {'tons': 6000, 'price': 930, 'var': 810, 'galv': 50, 'pay': 31, 'product': 'heavy galvanized', 'who': 'A metal building maker · heavy galvanized'},
        'E': {'tons': 3000, 'price': 980, 'var': 840, 'galv': 40, 'pay': 31, 'product': 'mid-gauge galvanized', 'who': 'An HVAC equipment maker · mid-gauge galvanized'},
        'F': {'tons': 8000, 'price': 730, 'var': 630, 'galv': None, 'pay': 75, 'product': 'hot band', 'who': 'A long-time customer · hot band (see Credit’s note)'},
    },
    'F': {'ciaPrice': 720, 'default': 0.15, 'normalPay': 75},
    'scrap': {'tons': 60000, 'plan': 420, 'opts': {
        'shred': {'name': 'Shredded', 'price': 350, 'melt': 22, 'yield': 0.88},
        'bushel': {'name': 'Busheling', 'price': 385, 'melt': 15, 'yield': 0.96},
        'pig': {'name': 'Pig iron', 'price': 395, 'melt': 10, 'yield': 0.94},
    }},
    'delay': {'wait': 14, 'crew': 6, 'crewCost': 60000, 'breakP': 0.08, 'breakH': 36, 'breakCost': 400000},
    'motor': {'p': 0.05, 'noSpare': 60, 'spare': 6, 'price': 250000, 'carry': 0.24},
    'cap': {'life': 12, 'tax': 0.30, 'hurdle': 0.20,
            'galv': {'name': 'Galv line furnace upgrade', 'cost': 10000000, 'ben': 80 * 4250 * 12, 'hours': 80, 'movHr': 4250},
            'caster': {'name': 'Caster speed-up', 'cost': 10000000, 'ben': 2000 * 70 * 12, 'claim': 7500 * 155 * 12,
                       'realTons': 2000, 'realMov': 70, 'claimTons': 7500, 'claimMov': 155}},
    'bs': {'ca': 290000000, 'fa': 820000000},
    'target': {'roa': 0.25, 'dso': 30},
}

P = PARAMS
def usd(v, dp=0):
    s = f'{abs(v):,.{dp}f}'
    return ('−$' if v < 0 else '$') + s
def mov(k):
    o = P['orders'][k]
    return o['price'] - o['var']
def viu(k):
    o = P['scrap']['opts'][k]
    return (o['price'] + o['melt']) / o['yield']
def pct(x):
    return f'{x * 100:g}%'

KH, KG = P['contracts']
FIX_T = P['fixed'] / P['capTons']                       # $91.43 a ton
GALV_BEST = mov('D') * P['orders']['D']['tons'] + mov('E') * P['orders']['E']['tons']   # $1,140,000
GALV_C = mov('C') * P['orders']['C']['tons']            # $850,000
HOUR = P['rate'] * mov('A')                             # $17,500 when Order A is the cut
F_BAD = P['F']['default'] * P['orders']['F']['tons'] * P['orders']['F']['price']        # $876,000
F_MOV = P['orders']['F']['tons'] * mov('F')             # $800,000
F_CIA = P['orders']['F']['tons'] * (P['F']['ciaPrice'] - P['orders']['F']['var'])      # $720,000
F_AR = P['orders']['F']['tons'] * P['orders']['F']['price'] * P['F']['normalPay'] / 30  # $14.6M
SPARE_SAVE = P['motor']['p'] * (P['motor']['noSpare'] - P['motor']['spare']) * HOUR     # $47,250
SPARE_CARRY = P['motor']['price'] * P['motor']['carry'] / 12                            # $5,000
cp = P['cap']
def cash(ben): return ben * (1 - cp['tax']) + cp['galv']['cost'] / cp['life'] * cp['tax']
ANN = sum(1 / (1 + cp['hurdle']) ** t for t in range(1, cp['life'] + 1))                # 4.439
GALV_CASH = cash(cp['galv']['ben'])                                                      # $3.106M
GALV_NPV = GALV_CASH * ANN - cp['galv']['cost']                                          # +$3.79M

assert abs(viu('bushel') - 416.6667) < 1e-3 and abs(GALV_NPV - 3788207.15) < 1 and HOUR == 17500


def tbl(cap, headers, rows, note=''):
    return {'t': 'tbl', 'cap': cap, 'headers': headers, 'rows': rows, 'note': note}


CAP = {
    'title': 'Run the mill for a month',
    'navTitle': 'Capstone',
    'eyebrow': 'Capstone · uses Chapters 1–8',
    'lede': ('Riverbend Steel is a made-up sheet mill. For one month you chair its weekly business meeting '
             'and make the calls: which orders to book, what scrap to buy, how to handle two breakdown risks, '
             'and where to spend $10 million.'),
    'time': '30–40 minutes',
    'disclaimer': 'Illustrative numbers: not Nucor data, prices or policy.',
    'card': ('Chair a month at a made-up sheet mill: book orders, buy scrap, handle a caster alarm and a spare-parts '
             'call, manage a credit risk and pick a capital project. Then see your DC, ROA and DSO.'),
    'role': ('You’re a department manager at Riverbend Steel, a made-up sheet mill with an EAF melt shop, a thin-slab '
             'caster and hot mill, and a galvanizing line. The general manager is away for the month and has asked '
             'you to chair the weekly business meeting.'),
    'email': {
        'from': 'The general manager',
        'subject': 'Chairing the business meeting while I’m out',
        'body': [
            'Thanks for covering. Four calls will land on your desk this month, about one a week.',
            'Week 1: sales has more spot orders than we have open hours, and purchasing needs a scrap decision. '
            'Pick the orders that make us the most money, not the most tons.',
            'Weeks 2 and 3: something always breaks. Keep everyone safe first. After that, make the call an owner would make.',
            'Week 4: engineering wants $10 million for one of two projects. Tell me which one, if either, and why.',
            'And watch our cash. Credit has a note about Customer F.',
        ],
    },
    'stats': [
        [f"{P['openTons']:,} t", f"open on the hot end ({P['openTons'] // P['rate']} hours at {P['rate']} t an hour)"],
        [f"{P['openGalv']} h", 'open on the galv line'],
        [f"${P['fixed'] / 1e6:.1f}M", f"fixed costs this month, including ${P['dep'] / 1e6:.1f}M of depreciation"],
        ['31 days', f"DSO last month · goal: {P['target']['dso']} or less"],
    ],
    'mill': [
        tbl('Capacity this month',
            ['Line', 'Capacity this month', 'Already booked', 'Open'],
            [['Hot end: melt shop, caster and hot mill', f"{P['capTons']:,} t ({P['hours']} h × {P['rate']} t an hour)",
              f"{P['bookedTons']:,} t", f"{P['openTons']:,} t ({P['openTons'] // P['rate']} h)"],
             ['Galv line', f"{P['galvHours']} h", f"{P['galvBooked']} h", f"{P['openGalv']} h"]],
            'Every galvanized ton starts as a hot-end ton, so galv orders use time on both lines.'),
        tbl('Already booked before the month',
            ['Contracts', 'Tons', 'Average price a ton', 'Average variable cost a ton', 'MOV a ton'],
            [[c['name'], f"{c['tons']:,}", usd(c['price']), usd(c['var']), usd(c['price'] - c['var'])] for c in P['contracts']],
            'The contracts were priced when the market was stronger. Contract customers pay in about 31 days. '
            'If the hot end loses hours, the planners cut your lowest-MOV spot orders first; contracts are protected and cut last.'),
    ],
    'scoring': [
        (f"For ROA, current assets are ${P['bs']['ca'] / 1e6:.0f} million before this month’s new orders (we use this figure in place "
         f"of the 13-month average), and last year’s fixed assets are ${P['bs']['fa'] / 1e6:.0f} million. "
         'ROA = (DC + depreciation) ÷ (current assets + ½ × fixed assets). For one month, multiply by 12 to get a yearly rate. '
         'The participant’s guide sets a 25% ROA target.'),
        ('Results use expected values: a 1-in-20 risk counts as one-twentieth of its cost, which is how the lessons price risk. '
         'People are never just a number, though, so the safety call is scored on its own.'),
    ],
    'weeks': [
        {'tag': 'Week 1', 'h': 'Monday’s business meeting',
         'intro': [f"Sales brings six spot orders, {sum(o['tons'] for o in P['orders'].values()):,} tons in all, against "
                   f"{P['openTons']:,} open tons. The galv line has {P['openGalv']} open hours. Purchasing needs your scrap call by Tuesday."],
         'blocks': [
             {'t': 'orders'},
             {'t': 'p', 'x': 'Variable costs are this month’s scrap, alloys and power for each product. '
                             'Sales on Order B: “It’s 10,000 tons. It fills the mill and keeps the customer away from our competitors.”'},
             {'t': 'memo', 'from': 'Credit', 'subject': 'Customer F', 'body': [
                 'Customer F has bought from us for 20 years, but they’re 45 days past due on $1.2 million, and their bank just cut their credit line.',
                 f"Our estimate: a {pct(P['F']['default'])} chance we never collect on new shipments. If they do pay, expect about {P['F']['normalPay']} days.",
                 f"If we ship on open terms, accounting reserves {pct(P['F']['default'])} of the invoice this month as expected bad debt.",
                 f"They’ve offered to wire cash before each load ships if we take ${P['orders']['F']['price'] - P['F']['ciaPrice']} a ton off: "
                 f"{usd(P['F']['ciaPrice'])} instead of {usd(P['orders']['F']['price'])}.",
             ]},
             {'t': 'scrap'},
             {'t': 'p', 'x': f"The plan assumes {usd(P['scrap']['plan'])} a liquid ton for the last {P['scrap']['tons']:,} liquid tons "
                             'of metallics we still need this month. Value in use = (price + melting cost) ÷ metallic yield (lesson 5.2).'},
         ],
         'warm': [0, 1, 2, 3, 4]},
        {'tag': 'Week 2', 'h': 'Day 9, 10 p.m.: a caster alarm',
         'intro': ['A spray-cooling alarm trips on one of the caster’s segments. Too little cooling water can let the steel’s shell '
                   'bulge or tear below the mold, which is how breakouts happen. The shift lead calls you with three options.'],
         'blocks': [
             tbl('The shift lead’s options',
                 ['Option', 'Hot-end hours lost', 'Extra cost', 'What else'],
                 [['Wait for the day crew at 7 a.m., then repair it', f"{P['delay']['wait']}", '—', 'Fixed properly, on day shift'],
                  ['Call in the on-call maintenance crew now', f"{P['delay']['crew']}", f"{usd(P['delay']['crewCost'])} call-out and overtime", 'Fixed properly, tonight'],
                  ['Keep casting with the alarm bypassed until the next planned outage', '0 now', '—',
                   f"Engineering: a {pct(P['delay']['breakP'])} chance of a breakout this month, meaning {P['delay']['breakH']} hours down, "
                   f"{usd(P['delay']['breakCost'])} of damage, and molten steel where people work"]],
                 'Check your Week 1 meters: if the hot end is full, every lost hour comes off your lowest-MOV order. '
                 'If you left slack, the first hours lost cost nothing.'),
         ],
         'warm': [5]},
        {'tag': 'Week 3', 'h': 'The motor shop calls',
         'intro': ['The hot mill’s coiler drive motor is running hot. If it fails, the whole hot end stops until it’s replaced.'],
         'blocks': [
             tbl('If the motor fails',
                 ['', 'No spare on site', 'A spare on the shelf'],
                 [['Chance it fails before month-end', '1 in 20', '1 in 20'],
                  ['Hot-end hours lost if it fails', f"{P['motor']['noSpare']} (waiting on a rebuild)", f"{P['motor']['spare']} (swap it out)"],
                  ['Cost', '—', f"{usd(P['motor']['price'])} each, plus {pct(P['motor']['carry'])} a year to carry: {usd(SPARE_CARRY)} a month"]],
                 'A spare sits in the warehouse as inventory, so it also adds to current assets.'),
         ],
         'warm': []},
        {'tag': 'Week 4', 'h': 'The capital request',
         'intro': [f"Engineering has two ${cp['galv']['cost'] / 1e6:.0f} million requests. The GM wants your recommendation on one, or neither. "
                   f"Use the course’s capital rules: a {cp['life']}-year life, straight-line depreciation, {pct(cp['tax'])} tax and a "
                   f"{pct(cp['hurdle'])} hurdle rate (8% cost of funds plus 12% for risk)."],
         'blocks': [
             tbl('The two requests',
                 ['Project', 'What it adds', 'Engineering’s yearly benefit', 'Sales’ view'],
                 [[cp['galv']['name'], f"{cp['galv']['hours']} more galv hours a month",
                   f"{cp['galv']['hours']} h × {usd(cp['galv']['movHr'])} of MOV an hour × 12 = ${cp['galv']['ben'] / 1e6:.2f}M",
                   f"Agrees. Galv sells out every month, and the waiting list looks like Order C: about {usd(cp['galv']['movHr'])} of MOV a galv hour."],
                  [cp['caster']['name'], f"Up to {cp['caster']['claimTons']:,} more hot-end tons a month",
                   f"{cp['caster']['claimTons']:,} t × the mill’s average MOV of {usd(cp['caster']['claimMov'])} × 12 = "
                   f"${cp['caster']['claim'] / 1e6:.2f}M. “It pays back in under a year.”",
                   f"In a normal month we can sell about {cp['caster']['realTons']:,} more tons, at spot prices like Order A: "
                   f"{usd(cp['caster']['realMov'])} of MOV a ton."]],
                 'Both projects cost the same, and neither changes this month’s DC.'),
         ],
         'warm': [6]},
    ],
    'decisions': [
        {'id': 'orders', 'week': 0, 'type': 'check', 'q': 'Which spot orders do you book?',
         'hint': 'Book none, some or all. The meters show what fits; you can’t go over either line’s open capacity.'},
        {'id': 'terms', 'week': 0, 'type': 'radio', 'q': 'If you book Order F, on what terms?',
         'opts': [['normal', f"Open terms at {usd(P['orders']['F']['price'])} a ton", 'open terms'],
                  ['cia', f"Cash in advance at {usd(P['F']['ciaPrice'])} a ton", 'cash in advance']],
         'hint': 'Credit’s note is above.'},
        {'id': 'scrap', 'week': 0, 'type': 'radio', 'q': f"Which scrap do you buy for the last {P['scrap']['tons']:,} liquid tons?",
         'opts': [['shred', 'Shredded', 'shredded scrap'], ['bushel', 'Busheling', 'busheling'], ['pig', 'Pig iron', 'pig iron']],
         'hint': ''},
        {'id': 'delay', 'week': 1, 'type': 'radio', 'q': 'What do you tell the shift lead?',
         'opts': [['wait', f"Wait for the day crew ({P['delay']['wait']} hours down)", 'wait for the day crew'],
                  ['crew', f"Call in the crew now ({P['delay']['crew']} hours down, {usd(P['delay']['crewCost'])})", 'call in the crew'],
                  ['bypass', 'Keep casting with the alarm bypassed', 'alarm bypassed']],
         'hint': ''},
        {'id': 'spare', 'week': 2, 'type': 'radio', 'q': 'Do you buy a spare motor?',
         'opts': [[0, 'No spare', 'no spare'], [1, f"Buy one spare ({usd(P['motor']['price'])})", 'one spare'],
                  [2, f"Buy two spares, to be safe ({usd(2 * P['motor']['price'])})", 'two spares']],
         'hint': ''},
        {'id': 'cap', 'week': 3, 'type': 'radio', 'q': 'Which project do you recommend?',
         'opts': [['galv', cp['galv']['name'], 'galv upgrade'], ['caster', cp['caster']['name'], 'caster speed-up'],
                  ['none', 'Neither: hold the money', 'no project']],
         'hint': ''},
    ],
    'warmups': [
        {'q': 'What’s each order’s MOV a ton? Which one loses money on every ton?',
         'a': (f"MOV a ton = price − variable cost. A: {usd(mov('A'))}. B: {usd(mov('B'))}. C: {usd(mov('C'))}. D: {usd(mov('D'))}. "
               f"E: {usd(mov('E'))}. F: {usd(mov('F'))} on open terms, or {usd(P['F']['ciaPrice'] - P['orders']['F']['var'])} for cash in advance. "
               f"Order B loses {usd(-mov('B'))} on every ton, {usd(-mov('B') * P['orders']['B']['tons'])} in all."),
         'links': [[2, '2.3']]},
        {'q': (f"Fixed costs are ${P['fixed'] / 1e6:.0f} million for {P['capTons']:,} tons, or {usd(FIX_T, 2)} a ton. That makes Order A’s "
               f"“DC per ton” {usd(round(mov('A') - FIX_T))}. Should you turn it down?"),
         'a': (f"No. The ${P['fixed'] / 1e6:.0f} million is spent whether or not you book A. The hot end has open hours, so A’s "
               f"{usd(mov('A'))} a ton of MOV adds {usd(mov('A') * P['orders']['A']['tons'])} to DC. Fixed cost per ton helps you judge "
               'the whole mill’s profit; it doesn’t decide a single order when there’s open capacity.'),
         'links': [[3, '3.1'], [2, '2.5'], [2, '2.7']]},
        {'q': f"The galv line has {P['openGalv']} open hours. Rank Orders C, D and E by MOV per galv hour. Which mix earns the most?",
         'a': (f"MOV per galv hour = MOV a ton × tons an hour. D: {usd(mov('D'))} × {P['orders']['D']['galv']} = {usd(mov('D') * P['orders']['D']['galv'])}. "
               f"E: {usd(mov('E'))} × {P['orders']['E']['galv']} = {usd(mov('E') * P['orders']['E']['galv'])}. "
               f"C: {usd(mov('C'))} × {P['orders']['C']['galv']} = {usd(mov('C') * P['orders']['C']['galv'])}. "
               f"D and E fit in {P['orders']['D']['tons'] // P['orders']['D']['galv'] + P['orders']['E']['tons'] // P['orders']['E']['galv']} hours "
               f"and earn {usd(GALV_BEST)}; C alone takes all {P['orders']['C']['tons'] // P['orders']['C']['galv']} hours for {usd(GALV_C)}. "
               'C has the most MOV a ton but earns the least per hour of the line that limits you.'),
         'links': [[3, '3.2'], [3, '3.3']]},
        {'q': f"What does each scrap really cost per liquid ton? Which one beats the {usd(P['scrap']['plan'])} plan?",
         'a': ('Value in use = (price + melting cost) ÷ metallic yield. '
               + ' '.join(f"{o['name']}: ({usd(o['price'])} + {usd(o['melt'])}) ÷ {o['yield']:g} = {usd(viu(k), 2)}."
                          for k, o in P['scrap']['opts'].items())
               + f" Only busheling beats the plan: {usd(P['scrap']['plan'] - viu('bushel'), 2)} a liquid ton × {P['scrap']['tons']:,} tons = "
               f"{usd((P['scrap']['plan'] - viu('bushel')) * P['scrap']['tons'])}. The cheapest scrap to buy, shredded, would cost "
               f"{usd((viu('shred') - P['scrap']['plan']) * P['scrap']['tons'])} more than plan."),
         'links': [[5, '5.2'], [5, '5.6']]},
        {'q': 'Customer F on open terms: what’s the expected bad debt, and how does it compare with the order’s MOV?',
         'a': (f"Expected bad debt = {pct(P['F']['default'])} × {P['orders']['F']['tons']:,} t × {usd(P['orders']['F']['price'])} = {usd(F_BAD)}, "
               f"more than the order’s {usd(F_MOV)} of MOV ({P['orders']['F']['tons']:,} × {usd(mov('F'))}). On open terms, F is expected to lose "
               f"{usd(F_BAD - F_MOV)} and adds about ${F_AR / 1e6:.1f} million to receivables. For cash in advance, F earns {usd(F_CIA)} "
               'with no bad-debt risk, and the cash arrives before the steel leaves.'),
         'links': [[6, '6.4'], [6, '6.5'], [6, '6.6']]},
        {'q': 'Say the hot end is full and Order A is your lowest-MOV order. What does one hour of downtime cost? What if you left slack?',
         'a': (f"Value of an hour = tons an hour × MOV a ton of the tons you lose = {P['rate']} × {usd(mov('A'))} = {usd(HOUR)}. "
               'That’s the MOV of the order you’d cut, not the mill’s average MOV. If you left slack, the first hours lost come out of '
               'the slack and cost nothing; after that, each hour costs your lowest-MOV order.'),
         'links': [[3, '3.4'], [3, '3.1']]},
        {'q': f"Galv furnace upgrade: what’s the yearly cash after tax, and does it clear the {pct(cp['hurdle'])} hurdle?",
         'a': (f"Yearly benefit: {cp['galv']['hours']} hours × {usd(cp['galv']['movHr'])} × 12 = ${cp['galv']['ben'] / 1e6:.2f} million. "
               f"After {pct(cp['tax'])} tax: ${cp['galv']['ben'] * (1 - cp['tax']) / 1e6:.3f} million, plus the depreciation tax shield "
               f"(${cp['galv']['cost'] / 1e6:.0f} million ÷ {cp['life']} years × {pct(cp['tax'])} = {usd(cp['galv']['cost'] / cp['life'] * cp['tax'])}) "
               f"= ${GALV_CASH / 1e6:.3f} million a year. NPV at {pct(cp['hurdle'])} over {cp['life']} years: ${GALV_CASH / 1e6:.3f} million × "
               f"{ANN:.3f} − ${cp['galv']['cost'] / 1e6:.0f} million ≈ +${GALV_NPV / 1e6:.2f} million. Its IRR is about 29.7%, above the hurdle."),
         'links': [[8, '8.3']]},
    ],
    'model': {
        'd': {'orders': ['A', 'D', 'E', 'F'], 'terms': 'cia', 'scrap': 'bushel', 'delay': 'crew', 'spare': 1, 'cap': 'galv'},
        'oneliner': ('Fill the open hours with every order that adds MOV, and the galv line by MOV per hour. Ship Customer F for cash, '
                     'buy scrap on value in use, fix the caster properly tonight, keep one spare, and fund the project that clears '
                     '20% on volumes we can sell.'),
        'steps': [
            {'h': 'Book every order that adds MOV',
             't': (f"The hot end has {P['openTons']:,} open tons and the fixed costs are spent either way, so any order with positive MOV adds to DC. "
                   f"Order A adds {usd(mov('A') * P['orders']['A']['tons'])} even though its “DC per ton” looks like {usd(round(mov('A') - FIX_T))}. "
                   'A, D, E and F fill the open hot-end time exactly.'),
             'links': [[3, '3.1'], [2, '2.3'], [2, '2.7']]},
            {'h': 'Turn down Order B',
             't': f"It loses {usd(-mov('B'))} of MOV on every ton: {usd(-mov('B') * P['orders']['B']['tons'])} in all. A full mill isn’t the goal; DC is.",
             'links': [[2, '2.3'], [2, '2.7']]},
            {'h': 'Fill the galv line by MOV per hour',
             't': (f"The galv line is the constraint, so rank by MOV per galv hour, not per ton. D ({usd(mov('D') * P['orders']['D']['galv'])} an hour) "
                   f"and E ({usd(mov('E') * P['orders']['E']['galv'])}) fit in 195 hours for {usd(GALV_BEST)}. C has the highest MOV a ton "
                   f"but earns {usd(mov('C') * P['orders']['C']['galv'])} an hour: {usd(GALV_C)} for all 200 hours."),
             'links': [[3, '3.2'], [3, '3.3']]},
            {'h': 'Ship Customer F for cash in advance',
             't': (f"On open terms, the expected bad debt ({usd(F_BAD)}) is bigger than F’s MOV ({usd(F_MOV)}), and receivables grow by "
                   f"${F_AR / 1e6:.1f} million. Cash in advance gives up ${P['orders']['F']['price'] - P['F']['ciaPrice']} a ton but earns "
                   f"{usd(F_CIA)} with no risk, and the cash comes in before the steel ships, so DSO drops to 29.8 days."),
             'links': [[6, '6.4'], [6, '6.5'], [6, '6.6'], [7, '7.6']]},
            {'h': 'Buy busheling',
             't': (f"The cheapest scrap per ton isn’t the cheapest per liquid ton. Busheling’s value in use is {usd(viu('bushel'), 2)} against the "
                   f"{usd(P['scrap']['plan'])} plan: {usd((P['scrap']['plan'] - viu('bushel')) * P['scrap']['tons'])} saved on "
                   f"{P['scrap']['tons']:,} tons. Shredded would cost {usd((viu('shred') - P['scrap']['plan']) * P['scrap']['tons'])} more than plan."),
             'links': [[5, '5.2'], [5, '5.6']]},
            {'h': 'Never bypass the alarm. Then call in the crew',
             't': (f"Safety isn’t traded for money, so the bypass is off the table. Between the two safe options: the mill is full, so each lost hour "
                   f"costs {P['rate']} tons of Order A, {usd(HOUR)}. Waiting for the day crew loses "
                   f"{P['delay']['wait'] - P['delay']['crew']} more hours ({usd((P['delay']['wait'] - P['delay']['crew']) * HOUR)}) "
                   f"to save a {usd(P['delay']['crewCost'])} call-out."),
             'links': [[1, '1.5'], [3, '3.4'], [3, '3.6']]},
            {'h': 'Keep one spare motor',
             't': (f"A 1-in-20 chance of saving {P['motor']['noSpare'] - P['motor']['spare']} hours at {usd(HOUR)} an hour is worth "
                   f"{usd(SPARE_SAVE)} this month, and carrying the spare costs {usd(SPARE_CARRY)}. A second spare adds another "
                   f"{usd(SPARE_CARRY)} a month and {usd(P['motor']['price'])} of assets for no extra protection."),
             'links': [[5, '5.5'], [3, '3.4'], [8, '8.2']]},
            {'h': 'Fund the galv furnace upgrade',
             't': (f"It clears the {pct(cp['hurdle'])} hurdle on hours we know we can sell: NPV +${GALV_NPV / 1e6:.2f} million, IRR about 30%. "
                   'The caster case values every extra ton at the mill’s average MOV and assumes they all sell. At sales’ volumes and '
                   'spot MOV, its NPV is −$3.67 million.'),
             'links': [[8, '8.3'], [3, '3.1']]},
        ],
        'alts': [
            ('Decline Customer F altogether. It’s safe and simple, but the best month without F earns about $550,000 less DC than '
             'shipping it for cash in advance. It’s the right call only if F won’t agree to pay up front.'),
            ('Wait for the day crew. It costs about $80,000 more, but it’s the right call if the on-call crew is worn out: '
             'fatigue is a safety risk too.'),
            'Skip the spare if another division can lend a motor within hours. Then a failure costs little more than the swap.',
            ('Take Order C with A and F instead of D and E. The 4,000 tons of slack absorb the caster delay, but the month still '
             'earns about $123,000 less DC.'),
        ],
        'traps': [
            (f"Judging Order A by “DC per ton”. Spreading ${P['fixed'] / 1e6:.0f} million of fixed cost over {P['capTons']:,} tons makes A look like "
             f"{usd(round(mov('A') - FIX_T))} a ton, but the best month without it earns about $1.2 million less DC."),
            'Ranking galv orders by MOV a ton. C has the most, but the galv line is the constraint, so MOV per galv hour decides.',
            (f"Buying the cheapest scrap. Shredded costs ${P['scrap']['opts']['bushel']['price'] - P['scrap']['opts']['shred']['price']} less a ton "
             f"than busheling to buy, but {usd(viu('shred') - viu('bushel'), 2)} more per liquid ton to melt."),
            'Shipping Customer F on open terms to keep them happy. The expected bad debt outweighs the margin: DC falls $796,000 and DSO rises to 32.8 days.',
            'Bypassing the alarm. On paper it beats calling in the crew by about $82,600. That math leaves out the people standing next to the caster.',
            'Buying two spares “to be safe”. The second one adds carrying cost and assets, and no protection.',
            'Valuing extra capacity at average MOV. Extra tons are worth the next order’s MOV, and only if the market will buy them.',
        ],
    },
    'discuss': 'Which of these calls gets made in your area, and who makes it? What number would help them make it better?',
    'footer': ('Riverbend Steel, its customers and every number in this capstone are made up for teaching. '
               'They are not Nucor data, prices or policy.'),
    'params': PARAMS,
}
