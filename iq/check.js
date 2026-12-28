// Checks every IQ puzzle (22 tests x 15) with geometry and logic written separately from puzzles.js.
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
const marks = F => [F.dot].concat(F.ring ? [F.ring] : []);
const sig = F => { const all = normSet(F.cells.concat(marks(F))), ms = all.splice(F.cells.length); return all.map(p => p.join(',')).sort().join(';') + '|' + ms.map(p => p.join(',')).join('|'); };
const mapF = (F, f) => { const o = { cells: F.cells.map(f), dot: f(F.dot) }; if (F.ring) o.ring = f(F.ring); return o; };
const turn = F => mapF(F, ([x, y]) => [-y, x]);   // a quarter turn clockwise on screen (y points down)
const flipX = F => mapF(F, ([x, y]) => [-x, y]);
const flipY = F => mapF(F, ([x, y]) => [x, -y]);
const turns = F => { const out = []; let x = F; for (let k = 0; k < 4; k++) { out.push(sig(x)); x = turn(x); } return out; };
function checkOdd(q) {
  const figs = q.meta.figs, groups = [];
  figs.forEach((f, i) => { const g = groups.find(gr => turns(figs[gr[0]]).includes(sig(f))); g ? g.push(i) : groups.push([i]); });
  const single = groups.filter(g => g.length === 1), triple = groups.filter(g => g.length === 3);
  if (triple.length !== 1 || single.length !== 1 || single[0][0] !== q.answer) bad(q.id, `rotation groups ${JSON.stringify(groups)} (answer ${q.answer})`);
  else if (!turns(flipX(figs[triple[0][0]])).includes(sig(figs[q.answer]))) bad(q.id, 'odd figure is not a mirror image of the others');
}
function checkMirror(q) {
  const want = q.meta.ext ? sig(turn(flipX(q.meta.base))) : sig(flipX(q.meta.base)), got = q.meta.figs.map(sig);
  if (got[q.answer] !== want) bad(q.id, 'answer is not the left-right mirror image');
  if (got.filter(g => g === want).length !== 1) bad(q.id, 'more than one option is the mirror image');
  if (new Set(got).size !== 4) bad(q.id, 'two options are the same figure');
  if (got.includes(sig(q.meta.base))) bad(q.id, 'an option is the unchanged example');
  const other = got.filter((g, i) => i !== q.answer);
  if (!q.meta.ext && !other.includes(sig(flipY(q.meta.base)))) bad(q.id, 'no upside-down decoy');
  if (q.meta.ext && !other.includes(sig(flipX(q.meta.base)))) bad(q.id, 'no reflect-only decoy');
}

// ---------------------------------------------------------------- sequences: infer each step from the frames, then predict
const md = (a, n) => ((a % n) + n) % n;
function predict(kind, fr) {
  const step = (k, n) => { const d = md(fr[1][k] - fr[0][k], n); return [1, 2, 3].every(t => md(fr[t][k] - fr[t - 1][k], n) === d) ? d : null; };
  if (kind === 'arrow') { const da = step('a', 8), ds = step('s', 4); return da === null || ds === null ? null : { a: md(fr[3].a + da, 8), s: md(fr[3].s + ds, 4) }; }
  if (kind === 'pie') { const dp = step('p', 8), dq = step('q', 8); return dp === null || dq === null ? null : { p: md(fr[3].p + dp, 8), q: md(fr[3].q + dq, 8) }; }
  if (kind === 'clock') { const dl = step('l', 8), ds = step('s', 8); return dl === null || ds === null ? null : { l: md(fr[3].l + dl, 8), s: md(fr[3].s + ds, 8) }; }
  if (kind === 'pie2') { const db = step('b', 8), dg = step('g', 8); return db === null || dg === null ? null : { b: md(fr[3].b + db, 8), g: md(fr[3].g + dg, 8) }; }
  if (kind === 'accel') {
    const d = [1, 2, 3].map(t => md(fr[t].p - fr[t - 1].p, 8)), dq = step('q', 8);
    if (dq === null || md(d[1] - d[0], 8) !== 1 || md(d[2] - d[1], 8) !== 1) return null;
    return { p: md(fr[3].p + d[2] + 1, 8), q: md(fr[3].q + dq, 8) };
  }
  if (kind === 'zigzag') {
    const d = [1, 2, 3].map(t => md(fr[t].a - fr[t - 1].a, 8)), ds = step('s', 4);
    if (ds === null || d[0] !== d[2] || d[0] === d[1]) return null;   // forward, back, forward: next comes the back step
    return { a: md(fr[3].a + d[1], 8), s: md(fr[3].s + ds, 4) };
  }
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

// ---------------------------------------------------------------- extreme: two dots
function checkDot2(q) {
  const m = q.meta, regionOf = (t, pt) => ['C', 'S', 'T'].filter(k => inPoly(poly(t.shapes.find(s => s.k === k)), pt.x, pt.y)).join('');
  for (const t of [m.example].concat(m.tiles)) {
    for (const pt of [t.b, t.w]) {
      const clear = Math.min(...t.shapes.map(s => distPoly(poly(s), pt.x, pt.y)));
      if (clear < 8) bad(q.id, `a dot is only ${clear.toFixed(1)}px from an outline`);
    }
    if (Math.hypot(t.b.x - t.w.x, t.b.y - t.w.y) < 16) bad(q.id, 'the two dots are too close together');
  }
  if (regionOf(m.example, m.example.b) !== m.M1 || regionOf(m.example, m.example.w) !== m.M2) bad(q.id, 'example dots are not where intended');
  const hits = m.tiles.map((t, i) => (regionOf(t, t.b) === m.M1 && regionOf(t, t.w) === m.M2 ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `two-dot options matching the example: ${hits} (answer ${q.answer})`);
}

// ---------------------------------------------------------------- extreme: lines that cancel, checked with sets of named lines
function checkXor(q) {
  const toSet = m => new Set(['across', 'upright', 'diag1', 'diag2', 'circle'].filter((n, i) => m & (1 << i)));
  const ops = {
    onlyOne: (a, b) => new Set([...a, ...b].filter(x => a.has(x) !== b.has(x))),
    either: (a, b) => new Set([...a, ...b]),
    both: (a, b) => new Set([...a].filter(x => b.has(x))),
    firstOnly: (a, b) => new Set([...a].filter(x => !b.has(x))),
    secondOnly: (a, b) => new Set([...b].filter(x => !a.has(x))),
  };
  const g = q.meta.grid.map(row => row.map(toSet)), key = st => [...st].sort().join('+');
  const preds = new Set(); let xorFits = false;
  for (const [name, f] of Object.entries(ops)) {
    if ([0, 1].every(i => key(g[i][2]) === key(f(g[i][0], g[i][1])))) { preds.add(key(f(g[2][0], g[2][1]))); if (name === 'onlyOne') xorFits = true; }
    if ([0, 1].every(j => key(g[2][j]) === key(f(g[0][j], g[1][j])))) preds.add(key(f(g[0][2], g[1][2])));
  }
  if (!xorFits || preds.size !== 1) { bad(q.id, `cancel grid: ${preds.size} different answers fit`); return; }
  const want = [...preds][0], hits = q.meta.opts.map((m, i) => (key(toSet(m)) === want ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `cancel grid: options matching ${hits} (answer ${q.answer})`);
  if (q.meta.opts.some(m => !m)) bad(q.id, 'cancel grid: an empty option');
}

// ---------------------------------------------------------------- extreme: count the triangles by brute force
function checkCount(q) {
  const { apex: [ax, ay], base: by, xs, ys, T } = q.meta, xL = y => ax - 48 * (y - ay) / (by - ay), xR = y => ax + 48 * (y - ay) / (by - ay);
  const segs = xs.map(x => [[ax, ay], [x, by]]).concat(ys.concat([by]).map(y => [[xL(y), y], [xR(y), y]]));
  const onSeg = (s, p) => { const [[x1, y1], [x2, y2]] = s, cr = (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1); return Math.abs(cr) < 1e-6 * Math.hypot(x2 - x1, y2 - y1) * 100 && p[0] >= Math.min(x1, x2) - 1e-6 && p[0] <= Math.max(x1, x2) + 1e-6 && p[1] >= Math.min(y1, y2) - 1e-6 && p[1] <= Math.max(y1, y2) + 1e-6; };
  const pts = [];
  const addPt = p => { if (!pts.some(o => Math.hypot(o[0] - p[0], o[1] - p[1]) < 1e-6)) pts.push(p); };
  for (const s of segs) { addPt(s[0]); addPt(s[1]); }
  for (let i = 0; i < segs.length; i++) for (let j = i + 1; j < segs.length; j++) {
    const [[x1, y1], [x2, y2]] = segs[i], [[x3, y3], [x4, y4]] = segs[j], den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
    if (Math.abs(den) < 1e-9) continue;
    const t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den, p = [x1 + t * (x2 - x1), y1 + t * (y2 - y1)];
    if (onSeg(segs[i], p) && onSeg(segs[j], p)) addPt(p);
  }
  const joined = (a, b) => segs.some(s => onSeg(s, a) && onSeg(s, b));
  let count = 0;
  for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) for (let k = j + 1; k < pts.length; k++) {
    const [a, b, c] = [pts[i], pts[j], pts[k]], area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    if (Math.abs(area) > 1e-6 && joined(a, b) && joined(b, c) && joined(a, c)) count++;
  }
  if (count !== T) bad(q.id, `triangle count is ${count}, puzzle says ${T}`);
  if (q.meta.opts[q.answer] !== count) bad(q.id, `answer option shows ${q.meta.opts[q.answer]}, real count ${count}`);
  if (q.meta.opts.filter(v => v === count).length !== 1) bad(q.id, 'the real count appears more than once');
}

// ---------------------------------------------------------------- extreme: analogies with every turn, flip and swap combination
function checkAnalogy4(q) {
  const { A, B, C, opts } = q.meta, key = s => `${s.big}|${s.d}|${s.o}|${s.h}`;
  const maps = { id: d => d, r90: d => d + 90, r180: d => d + 180, r270: d => d + 270, flipLR: d => -d, flipTB: d => 180 - d, diagTLBR: d => 270 - d, diagTRBL: d => 90 - d };
  const go = (s, m, sw) => { const f = x => norm360(maps[m](x * 45)) / 45; const d = f(s.d), o = f(s.o); return { big: s.big, d: sw ? o : d, o: sw ? d : o, h: f(s.h) }; };
  const fitsAB = [];
  for (const m of Object.keys(maps)) for (const sw of [false, true]) if ((m !== 'id' || sw) && key(go(A, m, sw)) === key(B)) fitsAB.push([m, sw]);
  if (fitsAB.length !== 1) { bad(q.id, `extreme analogy: ${fitsAB.length} changes turn A into B`); return; }
  const want = key(go(C, fitsAB[0][0], fitsAB[0][1]));
  const hits = opts.map((o, i) => (key(o) === want ? i : -1)).filter(i => i >= 0);
  if (hits.length !== 1 || hits[0] !== q.answer) bad(q.id, `extreme analogy: options matching ${hits} (answer ${q.answer})`);
  if (new Set(opts.map(key)).size !== 4) bad(q.id, 'extreme analogy: duplicate options');
}

// ---------------------------------------------------------------- which one doesn't belong: every rule re-derived from the drawing specs
const vertsOf = p => Array.from({ length: p.n }, (_, i) => { const a = (p.rot - 90 + i * 360 / p.n + (p.jit ? p.jit[i] : 0)) * Math.PI / 180, rr = p.r * (p.irr ? p.irr[i] : 1); return [p.cx + rr * Math.cos(a), p.cy + rr * Math.sin(a)]; });
const widest = V => Math.max(...V.map((p, i) => { const a = V[(i + V.length - 1) % V.length], b = V[(i + 1) % V.length]; const u = [a[0] - p[0], a[1] - p[1]], w = [b[0] - p[0], b[1] - p[1]]; return Math.acos((u[0] * w[0] + u[1] * w[1]) / (Math.hypot(...u) * Math.hypot(...w))) * 180 / Math.PI; }));
function oneOut(q, rule, attrs) {  // the rule must split 4-1 with the answer alone; no other attribute may single out another figure
  const split = vals => { const c = {}; vals.forEach(v => { c[JSON.stringify(v)] = (c[JSON.stringify(v)] || 0) + 1; }); return vals.map((v, i) => (c[JSON.stringify(v)] === 1 ? i : -1)).filter(i => i >= 0); };
  const kinds = new Set(rule.map(v => JSON.stringify(v))).size, lone = split(rule);
  if (kinds !== 2 || lone.length !== 1 || lone[0] !== q.answer) bad(q.id, `${q.meta.fam}: rule values ${JSON.stringify(rule)} don't single out the answer (${q.answer})`);
  for (const [name, vals] of Object.entries(attrs)) { const l = split(vals); if (l.length === 1 && l[0] !== q.answer) bad(q.id, `${q.meta.fam}: '${name}' singles out figure ${l[0]}, not the answer`); }
}
function checkOddx(q) {
  const F = q.meta.figs, fam = q.meta.fam;
  if (q.options.length !== 5 || F.length !== 5) { bad(q.id, 'odd-one-out puzzles need five figures'); return; }
  const parts = (f, k) => f.filter(x => x.k === k);
  if (fam === 'inside') {
    oneOut(q, F.map(f => inPoly(vertsOf(f[0]), f[1].cx, f[1].cy)), { parity: F.map(f => f[0].n % 2) });
    F.forEach(f => { if (distPoly(vertsOf(f[0]), f[1].cx, f[1].cy) < 8) bad(q.id, 'inside: a dot is too close to its outline'); });
  } else if (fam === 'sides') {
    oneOut(q, F.map(f => f[0].n), { fill: F.map(f => f[0].fill) });
    F.forEach(f => { if (widest(vertsOf(f[0])) > 162) bad(q.id, 'sides: a corner is too flat to see'); });
  } else if (fam === 'balance') {
    const b = F.map(f => f.filter(x => x.black).length), w = F.map(f => f.filter(x => !x.black).length);
    oneOut(q, b.map((v, i) => v === w[i]), { total: b.map((v, i) => v + w[i]) });
  } else if (fam === 'inner') {
    oneOut(q, F.map(f => f[0].n === f[1].n), {});
    F.forEach(f => { const V = vertsOf(f[0]); if (!vertsOf(f[1]).every(([x, y]) => inPoly(V, x, y))) bad(q.id, 'inner: the small shape pokes out'); });
  } else if (fam === 'dotsides') {
    const d = F.map(f => parts(f, 'dot').length);
    oneOut(q, F.map((f, i) => d[i] === f[0].n), { sides: F.map(f => f[0].n), dots: d });
    F.forEach(f => { const V = vertsOf(f[0]); if (!parts(f, 'dot').every(x => inPoly(V, x.cx, x.cy))) bad(q.id, 'dotsides: a dot is outside its shape'); });
  } else if (fam === 'count') {
    const blk = F.map(f => f.filter(x => x.k === 'dot' || x.black).length);
    oneOut(q, F.map(f => f.length), { black: blk, white: F.map((f, i) => f.length - blk[i]) });
    F.forEach(f => f.forEach((a, i) => f.slice(i + 1).forEach(b => { if (Math.hypot(a.cx - b.cx, a.cy - b.cy) < 17) bad(q.id, 'count: two circles overlap'); })));
  } else if (fam === 'mirror5') {
    const figs = F.map(f => f[0].F), groups = [];
    figs.forEach((f, i) => { const g = groups.find(gr => turns(figs[gr[0]]).includes(sig(f))); g ? g.push(i) : groups.push([i]); });
    const four = groups.find(g => g.length === 4), one = groups.find(g => g.length === 1);
    if (!four || !one || one[0] !== q.answer) bad(q.id, `mirror5: rotation groups ${JSON.stringify(groups)} (answer ${q.answer})`);
    else if (!turns(flipX(figs[four[0]])).includes(sig(figs[q.answer]))) bad(q.id, 'mirror5: the odd one is not a mirror image');
    else if (new Set(four.map(i => sig(figs[i]))).size !== 4) bad(q.id, 'mirror5: two figures are turned the same way');
  } else if (fam === 'arc') {
    oneOut(q, F.map(f => f[0].dir), {});
  } else if (fam === 'sym') {
    const g = F.map(f => f[0]), n = g[0].n, m = n - 1, has = (G, r, c) => G.cells.includes(r * n + c);
    const lines = G => [[(r, c) => [r, m - c]], [(r, c) => [m - r, c]], [(r, c) => [c, r]], [(r, c) => [m - c, m - r]]].map(([f]) => G.cells.every(i => { const [a, b] = f(Math.floor(i / n), i % n); return has(G, a, b); }));
    const half = G => G.cells.every(i => has(G, m - Math.floor(i / n), m - (i % n)));
    oneOut(q, g.map(G => lines(G).some(Boolean)), { centre: g.map(G => (n === 3 ? G.cells.includes(4) : null)), corners: g.map(G => G.cells.filter(i => [0, m, n * m, n * n - 1].includes(i)).length), turned: g.map(half) });
    if (half(g[q.answer])) bad(q.id, 'sym: the odd grid looks the same turned halfway round');
  } else if (fam === 'pointer') {
    const target = F.map(f => {
      const A = f[0], ux = A.x2 - A.x1, uy = A.y2 - A.y1, ang = (x, y) => { const vx = x - A.x2, vy = y - A.y2; return Math.acos((ux * vx + uy * vy) / (Math.hypot(ux, uy) * Math.hypot(vx, vy))) * 180 / Math.PI; };
      const d = ang(f[1].cx, f[1].cy), s = ang(f[2].cx, f[2].cy);
      if (Math.min(d, s) > 4 || Math.max(d, s) < 30) bad(q.id, `pointer: arrow aims are unclear (${d.toFixed(1)}°, ${s.toFixed(1)}°)`);
      return d < s ? 'dot' : 'square';
    });
    const nearer = F.map(f => Math.hypot(f[1].cx - f[0].x2, f[1].cy - f[0].y2) < Math.hypot(f[2].cx - f[0].x2, f[2].cy - f[0].y2));
    oneOut(q, target, { dotNearer: nearer });
  } else if (fam === 'corners') {
    const K = { C: 0, T: 3, S: 4, P: 5, H: 6 }, kinds = F.map(f => f.map(x => x.kind));
    const at = {}; for (const k of 'CTSPH') at[k] = kinds.map(ks => ks.filter(x => x === k).length);
    oneOut(q, kinds.map(ks => ks.reduce((a, k) => a + K[k], 0)), Object.assign({ shapes: kinds.map(ks => ks.length), kinds: kinds.map(ks => new Set(ks).size) }, at));
  } else if (fam === 'arc2') {
    oneOut(q, F.map(f => f[0].dir === f[1].dir), { outer: F.map(f => f[0].dir), inner: F.map(f => f[1].dir) });
  } else bad(q.id, 'unknown odd-one-out family ' + fam);
}

// ---------------------------------------------------------------- run
const CHECK = { dot: checkDot, odd: checkOdd, mirror: checkMirror, sequence: checkSeq, grid: checkGrid, analogy: q => (q.meta.ext ? checkAnalogy4(q) : checkAnalogy(q)),
  dot2: checkDot2, xor: checkXor, count: checkCount, oddx: checkOddx };
const L = ['A', 'B', 'C', 'D', 'E'];
let total = 0;
for (let n = 1; n <= P.TESTS; n++) {
  const ps = P.test(n);
  if (ps.length !== P.PER) bad(`test ${n}`, `${ps.length} puzzles`);
  if (new Set(ps.map(q => q.id)).size !== ps.length) bad(`test ${n}`, 'duplicate ids');
  for (const q of ps) {
    total++; counts[q.type] = (counts[q.type] || 0) + 1;
    const want = q.type === 'oddx' ? 5 : 4;
    if (!(q.answer >= 0 && q.answer < want) || q.options.length !== want) bad(q.id, 'bad answer index or option count');
    if (new Set(q.options).size !== q.options.length) bad(q.id, 'two options draw the same picture');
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
