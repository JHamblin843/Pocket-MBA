#!/usr/bin/env python3
"""Independent check of the BA101 capstone. This file holds its own copy of the capstone's numbers and math,
written separately from the page. It runs the page's code on every possible plan (capstone_check.js, needs Node)
and confirms both agree, then confirms the model answer is the best safe plan.
If you change a number in content/capstone.py, change it here too, then run:  python3 _build/capstone_check.py"""
import itertools, json, sys

P = {
  'rate': 250, 'openTons': 37000, 'capTons': 175000, 'openGalv': 200,
  'contracts': [  # booked before the month; cut last if hours are lost
    {'id': 'kHB', 'tons': 114000, 'price': 820, 'var': 650, 'pay': 31},
    {'id': 'kGV', 'tons': 24000, 'price': 1010, 'var': 820, 'pay': 31},
  ],
  'fixed': 16_000_000, 'dep': 4_000_000,
  'orders': {
    'A': {'tons': 20000, 'price': 700, 'var': 630, 'galv': None, 'pay': 31},
    'B': {'tons': 10000, 'price': 610, 'var': 630, 'galv': None, 'pay': 31},
    'C': {'tons': 5000, 'price': 1050, 'var': 880, 'galv': 25, 'pay': 31},
    'D': {'tons': 6000, 'price': 930, 'var': 810, 'galv': 50, 'pay': 31},
    'E': {'tons': 3000, 'price': 980, 'var': 840, 'galv': 40, 'pay': 31},
    'F': {'tons': 8000, 'price': 730, 'var': 630, 'galv': None, 'pay': 75},
  },
  'F': {'cia_price': 720, 'default': 0.15, 'normal_pay': 75},
  'scrap': {'tons': 60000, 'plan': 420.0,
            'opts': {'shred': (350, 0.88, 22), 'bushel': (385, 0.96, 15), 'pig': (395, 0.94, 10)}},
  'delay': {'wait': 14, 'crew': 6, 'crewCost': 60000, 'breakP': 0.08, 'breakH': 36, 'breakCost': 400000},
  'motor': {'p': 0.05, 'noSpare': 60, 'spare': 6, 'price': 250000, 'carry': 0.24},
  'cap': {'life': 12, 'tax': 0.30, 'hurdle': 0.20,
          'galv': {'cost': 10e6, 'ben': 80 * 4250 * 12},
          'caster': {'cost': 10e6, 'ben': 2000 * 70 * 12, 'claim': 7500 * 155 * 12}},
  'bs': {'ca': 290e6, 'fa': 820e6},
}

def viu(o):
    price, y, extra = P['scrap']['opts'][o]
    return (price + extra) / y

def cashflows(c):
    cp = P['cap']
    return c['ben'] * (1 - cp['tax']) + c['cost'] / cp['life'] * cp['tax']

def npv(c, r=None, ben=None):
    cp = P['cap']; r = cp['hurdle'] if r is None else r
    cc = dict(c); 
    if ben is not None: cc['ben'] = ben
    cf = cashflows(cc)
    return sum(cf / (1 + r) ** t for t in range(1, cp['life'] + 1)) - cc['cost']

def irr(c, ben=None):
    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(c, mid, ben) > 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def plan_eval(d):
    """d: dict(orders=set, terms='normal'|'cia'|None, scrap, delay, spare(0/1/2), cap('galv'|'caster'|'none'))"""
    O = P['orders']; rate = P['rate']
    booked = []
    for k in sorted(d['orders']):
        o = dict(O[k]); o['id'] = k
        if k == 'F':
            if d['terms'] == 'cia': o['price'] = P['F']['cia_price']; o['pay'] = 0
            else: o['pay'] = P['F']['normal_pay']
        o['mov'] = o['price'] - o['var']
        booked.append(o)
    tons = sum(o['tons'] for o in booked)
    galvh = sum(o['tons'] / o['galv'] for o in booked if o['galv'])
    feasible = tons <= P['openTons'] + 1e-9 and galvh <= P['openGalv'] + 1e-9
    slack_h = (P['openTons'] - tons) / rate
    # cut order: spot orders by MOV/t ascending, then contracts
    cut = sorted(booked, key=lambda o: (o['mov'], o['id'])) + [dict(c, mov=c['price'] - c['var']) for c in P['contracts']]
    def L(h):
        lost_t = max(0.0, h - slack_h) * rate; v = 0.0
        for o in cut:
            if lost_t <= 0: break
            t = min(lost_t, o['tons']); v += t * o['mov']; lost_t -= t
        return v
    dl, mo = P['delay'], P['motor']
    M = mo['spare'] if d['spare'] >= 1 else mo['noSpare']
    p = mo['p']
    if d['delay'] in ('wait', 'crew'):
        D = dl[d['delay']]
        lost = (1 - p) * L(D) + p * L(D + M)
        damage = 0.0
    else:
        q = dl['breakP']; B = dl['breakH']
        lost = (1 - q) * (1 - p) * L(0) + (1 - q) * p * L(M) + q * (1 - p) * L(B) + q * p * L(B + M)
        damage = q * dl['breakCost']
    crew = dl['crewCost'] if d['delay'] == 'crew' else 0.0
    carry = d['spare'] * mo['price'] * mo['carry'] / 12
    scrap = (P['scrap']['plan'] - viu(d['scrap'])) * P['scrap']['tons']
    baddebt = P['F']['default'] * O['F']['tons'] * O['F']['price'] if ('F' in d['orders'] and d['terms'] == 'normal') else 0.0
    kmov = sum(c['tons'] * (c['price'] - c['var']) for c in P['contracts'])
    newmov = sum(o['tons'] * o['mov'] for o in booked)
    dc = kmov + newmov + scrap - lost - damage - crew - carry - baddebt - P['fixed']
    krev = sum(c['tons'] * c['price'] for c in P['contracts'])
    newrev = sum(o['tons'] * o['price'] for o in booked)
    kar = sum(c['tons'] * c['price'] * c['pay'] / 30 for c in P['contracts'])
    newar = sum(o['tons'] * o['price'] * o['pay'] / 30 for o in booked)
    rev = krev + newrev; ar = kar + newar
    dso = ar / (rev / 30)
    ca = P['bs']['ca'] + newar + d['spare'] * mo['price']
    roa = 12 * (dc + P['dep']) / (ca + P['bs']['fa'] / 2)
    cp = P['cap']
    capnpv = 0.0 if d['cap'] == 'none' else npv(cp[d['cap']])
    return dict(feasible=feasible, tons=tons, galvh=galvh, slack_h=slack_h, dc=dc, roa=roa, dso=dso, ca=ca,
                lost=lost, damage=damage, crew=crew, carry=carry, scrap=scrap, baddebt=baddebt, newmov=newmov,
                rev=rev, ar=ar, capnpv=capnpv, safe=d['delay'] != 'bypass')

def all_plans():
    keys = list(P['orders'])
    for r in range(len(keys) + 1):
        for sub in itertools.combinations(keys, r):
            for terms in (['normal', 'cia'] if 'F' in sub else [None]):
                for scrap in P['scrap']['opts']:
                    for delay in ('wait', 'crew', 'bypass'):
                        for spare in (0, 1, 2):
                            for cap in ('galv', 'caster', 'none'):
                                yield dict(orders=set(sub), terms=terms, scrap=scrap, delay=delay, spare=spare, cap=cap)

MODEL = dict(orders={'A', 'D', 'E', 'F'}, terms='cia', scrap='bushel', delay='crew', spare=1, cap='galv')

def compare():
    import os, subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    js = json.loads(subprocess.run(['node', os.path.join(here, 'capstone_check.js')], capture_output=True, text=True, check=True).stdout)
    bad = feas = 0
    for x in js:
        d = dict(orders=set(x['orders']), terms=x['terms'], scrap=x['scrap'], delay=x['delay'], spare=x['spare'], cap=x['cap'])
        r = plan_eval(d)
        if r['feasible'] != x['ok']:
            bad += 1; print('capacity check differs:', x); continue
        if not r['feasible']: continue
        feas += 1
        for k, tol in (('dc', 0.01), ('roa', 1e-10), ('dso', 1e-9), ('lost', 0.01), ('ca', 0.01), ('ar', 0.01), ('rev', 0.01), ('capnpv', 0.01)):
            if abs(r[k] - x[k]) > tol:
                bad += 1; print('differs:', k, x, r[k]); break
        if r['safe'] != x['safe']: bad += 1; print('safety differs:', x)
    safe = [x for x in js if x['ok'] and x['safe']]
    best = max(safe, key=lambda x: x['dc'])
    m = MODEL
    is_model = (set(best['orders']) == m['orders'] and best['terms'] == m['terms'] and best['scrap'] == m['scrap']
                and best['delay'] == m['delay'] and best['spare'] == m['spare'])
    print(f"{len(js)} plans, {feas} fit the open capacity, {bad} differences between the page and the reference model.")
    print('Best safe plan:', best['orders'], best['terms'], best['scrap'], best['delay'], best['spare'], f"DC ${best['dc']:,.0f}",
          '(the model answer)' if is_model else '(NOT the model answer: update the answer key)')
    return bad == 0 and is_model

if __name__ == '__main__':
    raise SystemExit(0 if compare() else 1)
