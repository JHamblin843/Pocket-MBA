// Runs the page's own capstone code (from index.html) on every possible plan and prints the results as JSON.
// Used by capstone_check.py, which compares them with an independent reference model.
const fs = require('fs'), path = require('path'), SITE = path.dirname(__dirname);
global.window = global; eval(fs.readFileSync(path.join(SITE, 'data', 'capstone.js'), 'utf8'));
const html = fs.readFileSync(path.join(SITE, 'index.html'), 'utf8');
const a = html.indexOf('/* ---------- capstone ---------- */'), b = html.indexOf('/* ---------- review plan & final assessment ---------- */');
if (a < 0 || b < a) throw new Error('capstone code block not found in index.html');
const stub = { S: {}, esc: s => String(s), $: () => null, save: () => {}, CH: {}, secHash: () => '#' };
const api = new Function('MBA', 'S', 'esc', '$', 'save', 'CH', 'secHash', html.slice(a, b) +
  ';return {capPlan,capOk,capSummary,capVerdict,capDrivers,capTiles,capBuild,capModel,CAP};')(MBA, stub.S, stub.esc, stub.$, stub.save, stub.CH, stub.secHash);
const K = Object.keys(MBA.capstone.params.orders), out = [], mr = api.capPlan(api.CAP.model.d);
for (let m = 0; m < (1 << K.length); m++) {
  const orders = K.filter((k, i) => m & (1 << i));
  for (const terms of orders.includes('F') ? ['normal', 'cia'] : [null]) for (const scrap of Object.keys(MBA.capstone.params.scrap.opts))
    for (const delay of ['wait', 'crew', 'bypass']) for (const spare of [0, 1, 2]) for (const cap of ['galv', 'caster', 'none']) {
      const d = { orders, terms, scrap, delay, spare, cap }, ok = api.capOk(d), r = api.capPlan(d);
      if (ok) { api.capSummary(d); api.capVerdict(r, mr); api.capDrivers(r); api.capTiles(r, mr); api.capBuild(r); api.capModel(r, mr); } // every renderer must run
      out.push({ orders: orders.join(''), terms, scrap, delay, spare, cap, ok, dc: r.dc, roa: r.roa, dso: r.dso, lost: r.lost, ca: r.ca, ar: r.ar, rev: r.rev, capnpv: r.capnpv, safe: r.safe });
    }
}
process.stdout.write(JSON.stringify(out));
