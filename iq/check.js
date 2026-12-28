// Checks all 300 IQ puzzles with geometry and logic written separately from puzzles.js.
// Run from the repository root: node iq/check.js   (exits 1 and lists problems if any check fails)
'use strict';
const P = require('./puzzles.js');
const errs = [];
const bad = (id, msg) => errs.push(`${id}: ${msg}`);
const counts = {};

// ---------------------------------------------------------------- dot puzzles: shapes as fine polygons, ray casting
function poly(s) {
  if (s.k === 'S') return [[s.x, s.y], [s.x + s.w, s.y], [s.x + s.w, s.y + s.h], [s.x, s.y + s.h]];
  if (s.k === 'T') return s.p.map(q => q.slice());
  const out = []; for (let i = 0; i < 720; i++) { const t = i * Math.PI / 360; out.push([s.cx + s.rx * Math.cos(t), s.cy + s.ry * Math.sin(t)]); } return out;
}
function inPoly(pg, x, y) {
  let c = false;
  for (let i = 0, j = pg.length - 1; i < pg.length; j = i++) {
    const [xi, yi] = pg[i], [xj, yj] = pg[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function distPoly(pg, x, y) {
  let m = 1e9;
  for (let i = 0, j = pg.length - 1; i < pg.length; j = i++) {
    const [ax, ay] = pg[j], [bx, by] = pg[i], dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy;
    let t = L ? ((x - ax) * dx + (y - ay) * dy) / L : 0; t = Math.max(0, Math.min(1, t));
    m = Math.min(m, Math.hypot(ax + t * dx - x, ay + t * dy - y));
  }
  return m;
}
const region = (tile) => ['C', 'S', 'T'].filter(k => inPoly(poly(tile.shapes.find(s => s.k === k)), tile.dot.x, tile.dot.y)).join('');
function checkDot(q) {
  const m = q.meta, tiles = [m.example].concat(m.tiles);
  for (const t of tiles) {
    const clear = Math.min(...t.shapes.map(s => distPoly(poly(s), t.dot.x, t.dot.y)));
    if (clear < 8) bad(q.id, `dot only ${clear.toFixed(1)}px from an outline`);
    for (const s of t.shapes) for (const [x, y] of poly(s)) if (x < 4 || x > 116 || y < 4 || y > 116) { bad(q.id, `shape ${s.k} leaves the tile`); break; }
  }
  if (region(m.example) !== m.target) bad(q.id, `example dot is in ${region(m.example)}, meant ${m.target}`);
  const hits = m.tiles.map((t, i) => (region(t) === m.target ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `options matching the example: ${hits} (answer ${q.answer})`);
}

// ---------------------------------------------------------------- grid figures: points under rotation and reflection
const normSet = pts => { const mx = Math.min(...pts.map(p => p[0])), my = Math.min(...pts.map(p => p[1])); return pts.map(p => [p[0] - mx, p[1] - my]); };
const sig = F => { const cells = normSet(F.cells.concat([F.dot])); const d = cells.pop(); return cells.map(p => p.join(',')).sort().join(';') + '|' + d.join(','); };
const turn = F => ({ cells: F.cells.map(([x, y]) => [-y, x]), dot: [-F.dot[1], F.dot[0]] });
const flipX = F => ({ cells: F.cells.map(([x, y]) => [-x, y]), dot: [-F.dot[0], F.dot[1]] });
const flipY = F => ({ cells: F.cells.map(([x, y]) => [x, -y]), dot: [F.dot[0], -F.dot[1]] });
const turns = F => { const out = []; let x = F; for (let k = 0; k < 4; k++) { out.push(sig(x)); x = turn(x); } return out; };
function checkOdd(q) {
  const figs = q.meta.figs, groups = [];
  figs.forEach((f, i) => { const g = groups.find(gr => turns(figs[gr[0]]).includes(sig(f))); g ? g.push(i) : groups.push([i]); });
  const single = groups.filter(g => g.length === 1), triple = groups.filter(g => g.length === 3);
  if (triple.length !== 1 || single.length !== 1 || single[0][0] !== q.answer) bad(q.id, `rotation groups ${JSON.stringify(groups)} (answer ${q.answer})`);
  else if (!turns(flipX(figs[triple[0][0]])).includes(sig(figs[q.answer]))) bad(q.id, 'odd figure is not a mirror image of the others');
}
function checkMirror(q) {
  const want = sig(flipX(q.meta.base)), got = q.meta.figs.map(sig);
  if (got[q.answer] !== want) bad(q.id, 'answer is not the left-right mirror image');
  if (got.filter(g => g === want).length !== 1) bad(q.id, 'more than one option is the mirror image');
  if (new Set(got).size !== 4) bad(q.id, 'two options are the same figure');
  if (got.includes(sig(q.meta.base))) bad(q.id, 'an option is the unchanged example');
  const other = got.filter((g, i) => i !== q.answer);
  if (!other.includes(sig(flipY(q.meta.base)))) bad(q.id, 'no upside-down decoy');
}

// ---------------------------------------------------------------- sequences: infer each step from the frames, then predict
const md = (a, n) => ((a % n) + n) % n;
function predict(kind, fr) {
  const step = (k, n) => { const d = md(fr[1][k] - fr[0][k], n); return [1, 2, 3].every(t => md(fr[t][k] - fr[t - 1][k], n) === d) ? d : null; };
  if (kind === 'arrow') { const da = step('a', 8), ds = step('s', 4); return da === null || ds === null ? null : { a: md(fr[3].a + da, 8), s: md(fr[3].s + ds, 4) }; }
  if (kind === 'pie') { const dp = step('p', 8), dq = step('q', 8); return dp === null || dq === null ? null : { p: md(fr[3].p + dp, 8), q: md(fr[3].q + dq, 8) }; }
  if (kind === 'clock') { const dl = step('l', 8), ds = step('s', 8); return dl === null || ds === null ? null : { l: md(fr[3].l + dl, 8), s: md(fr[3].s + ds, 8) }; }
  if (kind === 'poly') {
    const ok = [1, 2, 3].every(t => fr[t].n === fr[t - 1].n + 1 && fr[t].mid !== fr[t - 1].mid);
    return ok ? { n: fr[3].n + 1, mid: !fr[3].mid } : null;
  }
  if (kind === 'dots') {
    // each step fills one more circle; the filled order must follow one of the three simple paths
    const added = [1, 2, 3].map(t => fr[t].on.filter(k => !fr[t - 1].on.includes(k)));
    if (added.some(a => a.length !== 1)) return null;
    const seen = fr[0].on.slice(), order = added.map(a => a[0]);
    const paths = [[0, 1, 2, 5, 4, 3, 6, 7, 8], [0, 1, 2, 5, 8, 7, 6, 3, 4], [6, 3, 0, 1, 4, 7, 8, 5, 2]];
    const fits = paths.filter(pth => { const k = seen.length; return pth.slice(0, k).slice().sort().join() === seen.slice().sort().join() && pth.slice(k, k + 3).join() === order.join(); });
    const nexts = new Set(fits.map(pth => pth[seen.length + 3]));
    if (nexts.size !== 1) return null;
    return { on: fr[3].on.concat([[...nexts][0]]).sort((a, b) => a - b) };
  }
  return null;
}
function checkSeq(q) {
  const m = q.meta, want = predict(m.kind, m.frames), key = s => JSON.stringify(s);
  if (!want) { bad(q.id, `${m.kind}: no single rule fits the frames`); return; }
  const hits = m.opts.map((o, i) => (key(o) === key(want) ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `${m.kind}: options matching the rule ${hits} (answer ${q.answer})`);
  if (new Set(m.opts.map(key)).size !== 4) bad(q.id, `${m.kind}: duplicate options`);
  if (m.kind === 'poly' && m.opts.some(o => o.n < 3 || o.n > 8)) bad(q.id, 'polygon with too few or too many sides');
}

// ---------------------------------------------------------------- grids: every rule that fits the eight cells must give one answer
function checkGrid(q) {
  const g = q.meta.grid, pick = (i, j, a) => g[i][j][a];
  const want = {};
  for (const a of ['shape', 'count', 'fill']) {
    const vals = new Set();
    const rowConst = [0, 1].every(i => pick(i, 0, a) === pick(i, 1, a) && pick(i, 1, a) === pick(i, 2, a)) && pick(2, 0, a) === pick(2, 1, a);
    const colConst = [0, 1].every(j => pick(0, j, a) === pick(1, j, a) && pick(1, j, a) === pick(2, j, a)) && pick(0, 2, a) === pick(1, 2, a);
    const latinRow = [0, 1].every(i => new Set([0, 1, 2].map(j => pick(i, j, a))).size === 3) && pick(2, 0, a) !== pick(2, 1, a);
    if (rowConst) vals.add(pick(2, 0, a));
    if (colConst) vals.add(pick(0, 2, a));
    if (latinRow) { const all = new Set([pick(0, 0, a), pick(0, 1, a), pick(0, 2, a)]); [pick(2, 0, a), pick(2, 1, a)].forEach(v => all.delete(v)); vals.add([...all][0]); }
    if (vals.size !== 1) { bad(q.id, `grid ${a}: rules give ${[...vals]}`); return; }
    want[a] = [...vals][0];
  }
  const key = c => `${c.shape}|${c.count}|${c.fill}`;
  const hits = q.meta.opts.map((o, i) => (key(o) === key(want) ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `grid: options matching ${hits} (answer ${q.answer})`);
  if (new Set(q.meta.opts.map(key)).size !== 4) bad(q.id, 'grid: duplicate options');
}

// ---------------------------------------------------------------- analogies: angles in degrees, transforms rewritten here
const deg = k => k * 45;
const norm360 = d => md(d, 360);
const A2 = { // what each named change does to an angle, measured clockwise from the top
  r90: d => d + 90, r270: d => d - 90, r180: d => d + 180, r45: d => d + 45, mx: d => -d, my: d => 180 - d,
};
function changeOf(s, t) {
  if (t === 'sw') return { big: s.big, d: s.o, o: s.d, h: s.h };
  const f = A2[t]; return { big: s.big, d: norm360(f(deg(s.d))) / 45, o: norm360(f(deg(s.o))) / 45, h: norm360(f(deg(s.h))) / 45 };
}
const fits = (t, s) => !(t === 'r45' && s.big === 'square');
function checkAnalogy(q) {
  const { A, B, C, opts } = q.meta, key = s => `${s.big}|${s.d}|${s.o}|${s.h}`, names = Object.keys(A2).concat(['sw']);
  const rules = names.filter(t => fits(t, A) && key(changeOf(A, t)) === key(B));
  if (rules.length !== 1) { bad(q.id, `analogy: ${rules.length} changes turn A into B`); return; }
  if (!fits(rules[0], C)) bad(q.id, 'analogy: the change cannot apply to the third figure');
  const want = key(changeOf(C, rules[0]));
  const hits = opts.map((o, i) => (key(o) === want ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `analogy: options matching ${hits} (answer ${q.answer})`);
  if (new Set(opts.map(key)).size !== 4) bad(q.id, 'analogy: duplicate options');
}

// ---------------------------------------------------------------- run
const CHECK = { dot: checkDot, odd: checkOdd, mirror: checkMirror, sequence: checkSeq, grid: checkGrid, analogy: checkAnalogy };
const L = ['A', 'B', 'C', 'D'];
let total = 0;
for (let n = 1; n <= P.TESTS; n++) {
  const ps = P.test(n);
  if (ps.length !== P.PER) bad(`test ${n}`, `${ps.length} puzzles`);
  if (new Set(ps.map(q => q.id)).size !== ps.length) bad(`test ${n}`, 'duplicate ids');
  for (const q of ps) {
    total++; counts[q.type] = (counts[q.type] || 0) + 1;
    if (!(q.answer >= 0 && q.answer < 4) || q.options.length !== 4) bad(q.id, 'bad answer index or option count');
    if (new Set(q.options).size !== 4) bad(q.id, 'two options draw the same picture');
    if (!q.hint || q.hint.length < 30) bad(q.id, 'missing hint');
    const why = q.why(L);
    if (!why.includes(L[q.answer])) bad(q.id, 'explanation does not name the answer');
    if (/undefined|NaN/.test(why + q.hint + q.prompt + q.options.join('') + (q.stem || ''))) bad(q.id, 'undefined or NaN in the text or drawing');
    CHECK[q.type](q);
  }
}
// the same seed must always give the same test
if (JSON.stringify(P.test(7).map(q => q.options)) !== JSON.stringify(P.test(7).map(q => q.options))) bad('test 7', 'not reproducible');
console.log(`checked ${total} puzzles: ${Object.entries(counts).map(([k, v]) => `${v} ${k}`).join(', ')}`);
if (errs.length) { console.log(errs.length + ' problem(s):\n' + errs.join('\n')); process.exit(1); }
console.log('all checks passed');
