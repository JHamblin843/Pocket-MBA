/* IQ Brain Puzzles for the Nucor Team Academy: 22 tests of 15 original visual puzzles (20 graded tests and 2 extreme ones).
   Every puzzle is generated from a fixed seed, so a test always holds the same puzzles; the page shuffles
   the puzzle order and the option order on every attempt. Run `node iq/check.js` to verify every answer.

   IQPUZ.test(n) returns 15 puzzles for test n (1–22). Each puzzle:
     { id, type, title, prompt, stem (SVG string or null), options: [4 SVG strings], answer (0–3),
       hint, why(L) -> explanation, where L[i] is the letter now showing on option i, meta (for checking) } */
(function (root) {
  'use strict';
  const TESTS = 22, PER = 15, VERSION = 2;  // bump VERSION whenever any test's puzzles change

  // ---------------------------------------------------------------- seeded random numbers (mulberry32)
  function makeRng(seed) {
    let a = seed >>> 0;
    const f = () => {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    return {
      f,
      int: (lo, hi) => lo + Math.floor(f() * (hi - lo + 1)),
      pick: arr => arr[Math.floor(f() * arr.length)],
      shuffle: arr => { const x = arr.slice(); for (let i = x.length - 1; i > 0; i--) { const j = Math.floor(f() * (i + 1)); const t = x[i]; x[i] = x[j]; x[j] = t; } return x; },
    };
  }

  // ---------------------------------------------------------------- drawing: black ink on white, like a printed test
  const INK = '#151515', GRAY = '#9a9a9a', SW = 2.6;
  const n1 = v => Math.round(v * 10) / 10;
  const S = `fill="none" stroke="${INK}" stroke-width="${SW}" stroke-linejoin="round" stroke-linecap="round"`;
  const open = (w, h, label) => `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${label}">`;
  const panel = (w, h) => `<rect x="0" y="0" width="${w}" height="${h}" fill="#fff"/>`;
  const frame = (x, y, dashed) => `<rect x="${x + 1}" y="${y + 1}" width="118" height="118" rx="3" fill="#fff" stroke="${dashed ? '#8a8a8a' : '#c4c4c4'}" stroke-width="1.5"${dashed ? ' stroke-dasharray="5 4"' : ''}/>`;
  const tile = (body, label) => open(120, 120, label || 'Figure') + frame(0, 0) + body + '</svg>';
  const at = (x, y, body) => `<g transform="translate(${x} ${y})">${body}</g>`;
  const dot = (x, y, r) => `<circle cx="${n1(x)}" cy="${n1(y)}" r="${r || 5}" fill="${INK}"/>`;
  const label = (x, y, t, size) => `<text x="${x}" y="${y}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="${size || 13}" font-weight="700" fill="#444">${t}</text>`;
  const qTile = x => frame(x, 0, true) + `<text x="${x + 60}" y="76" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="46" font-weight="700" fill="#8a8a8a">?</text>`;
  const arrowGlyph = (x, y) => `<path d="M${x} ${y}h22" stroke="#777" stroke-width="2.6" fill="none"/><path d="M${x + 22} ${y - 6}l9 6-9 6z" fill="#777"/>`;
  const listWords = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1];
  const deg = k => ({ 1: '45°', 2: '90°', 3: '135°', 4: '180°' })[k];

  // ================================================================ 1. Dot in the shapes (the style of the brief's example)
  const ORDER = ['C', 'S', 'T'];
  const cross = (p, q, x, y) => (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]);
  function inside(s, x, y) {
    if (s.k === 'C') { const u = (x - s.cx) / s.rx, v = (y - s.cy) / s.ry; return u * u + v * v < 1; }
    if (s.k === 'S') return x > s.x && x < s.x + s.w && y > s.y && y < s.y + s.h;
    const d1 = cross(s.p[0], s.p[1], x, y), d2 = cross(s.p[1], s.p[2], x, y), d3 = cross(s.p[2], s.p[0], x, y);
    return (d1 > 0 && d2 > 0 && d3 > 0) || (d1 < 0 && d2 < 0 && d3 < 0);
  }
  function segDist(p, q, x, y) {
    const dx = q[0] - p[0], dy = q[1] - p[1], L = dx * dx + dy * dy;
    let t = ((x - p[0]) * dx + (y - p[1]) * dy) / L; t = Math.max(0, Math.min(1, t));
    const ex = p[0] + t * dx - x, ey = p[1] + t * dy - y; return Math.sqrt(ex * ex + ey * ey);
  }
  function edgeDist(s, x, y) {
    if (s.k === 'S') { const P = [[s.x, s.y], [s.x + s.w, s.y], [s.x + s.w, s.y + s.h], [s.x, s.y + s.h]]; return Math.min(...P.map((p, i) => segDist(p, P[(i + 1) % 4], x, y))); }
    if (s.k === 'T') return Math.min(segDist(s.p[0], s.p[1], x, y), segDist(s.p[1], s.p[2], x, y), segDist(s.p[2], s.p[0], x, y));
    let m = 1e9;
    for (let i = 0; i < 144; i++) { const t = i * Math.PI / 72, ex = s.cx + s.rx * Math.cos(t) - x, ey = s.cy + s.ry * Math.sin(t) - y; m = Math.min(m, ex * ex + ey * ey); }
    return Math.sqrt(m);
  }
  const memb = (shapes, x, y) => ORDER.filter(k => inside(shapes.find(s => s.k === k), x, y)).join('');
  function shapeSvg(s) {
    if (s.k === 'C') return `<ellipse cx="${s.cx}" cy="${s.cy}" rx="${s.rx}" ry="${s.ry}" ${S}/>`;
    if (s.k === 'S') return `<rect x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" ${S}/>`;
    return `<polygon points="${s.p.map(q => q[0] + ',' + q[1]).join(' ')}" ${S}/>`;
  }
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  function randomShapes(r, kind) {
    const cx0 = r.int(54, 66), cy0 = r.int(54, 66), turn = r.f() * Math.PI * 2, slot = r.shuffle([0, 1, 2]);
    const spot = i => { const a = turn + slot[i] * 2 * Math.PI / 3, d = kind.big ? r.int(9, 17) : r.int(13, 24); return [cx0 + d * Math.cos(a), cy0 + d * Math.sin(a)]; };
    // the round shape
    let [x, y] = spot(0);
    const rx = kind.big ? r.int(28, 35) : r.int(23, 31), ry = kind.round === 'oval' ? Math.round(rx * (r.f() < 0.5 ? r.int(66, 78) : r.int(125, 138)) / 100) : rx;
    const C = { k: 'C', rx, ry, cx: Math.round(clamp(x, 6 + rx, 114 - rx)), cy: Math.round(clamp(y, 6 + ry, 114 - ry)) };
    // the box
    [x, y] = spot(1);
    const w = kind.big ? r.int(46, 60) : r.int(38, 54), h = kind.box === 'rect' ? Math.round(w * (r.f() < 0.5 ? r.int(56, 70) : r.int(138, 158)) / 100) : w;
    const hh = Math.min(h, 100), ww = Math.min(w, 100);
    const B = { k: 'S', w: ww, h: hh, x: Math.round(clamp(x - ww / 2, 6, 114 - ww)), y: Math.round(clamp(y - hh / 2, 6, 114 - hh)) };
    // the triangle, point up (or down in harder tests)
    [x, y] = spot(2);
    const s = kind.big ? r.int(62, 76) : r.int(48, 62), ht = s * 0.87, up = kind.flip ? r.f() < 0.6 : true, sg = up ? 1 : -1;
    let p = [[x, y - sg * 0.58 * ht], [x - s / 2, y + sg * 0.42 * ht], [x + s / 2, y + sg * 0.42 * ht]];
    const minx = Math.min(...p.map(q => q[0])), maxx = Math.max(...p.map(q => q[0])), miny = Math.min(...p.map(q => q[1])), maxy = Math.max(...p.map(q => q[1]));
    const dx = minx < 6 ? 6 - minx : maxx > 114 ? 114 - maxx : 0, dy = miny < 6 ? 6 - miny : maxy > 114 ? 114 - maxy : 0;
    p = p.map(q => [Math.round(q[0] + dx), Math.round(q[1] + dy)]);
    return [C, B, { k: 'T', p }];
  }
  // a figure whose dot sits in region `target`, clear of every outline
  function dotTile(r, target, kind) {
    for (let tries = 0; tries < 800; tries++) {
      const shapes = randomShapes(r, kind), kinds = new Set();
      for (let x = 12; x <= 108; x += 6) for (let y = 12; y <= 108; y += 6) kinds.add(memb(shapes, x, y));
      kinds.delete('');
      if (kinds.size < 4 || !kinds.has(target)) continue;  // the shapes must really overlap
      const pts = [];
      for (let i = 0; i < 500 && pts.length < 60; i++) {
        const x = r.int(10, 110), y = r.int(10, 110);
        if (memb(shapes, x, y) !== target) continue;
        const d = Math.min(...shapes.map(s => edgeDist(s, x, y)));
        if (d >= 8.5) pts.push({ x, y, d });
      }
      if (!pts.length) continue;
      pts.sort((a, b) => b.d - a.d);
      const p = r.pick(pts.slice(0, Math.max(1, Math.ceil(pts.length * 0.4))));
      return { shapes, dot: { x: p.x, y: p.y }, memb: target };
    }
    throw new Error('no layout for ' + target);
  }
  const SETS = ['C', 'S', 'T', 'CS', 'CT', 'ST', 'CST'];
  function nearMisses(target, r) {
    const diff = (a, b) => ORDER.filter(k => a.includes(k) !== b.includes(k)).length;
    const pool = SETS.filter(k => k !== target);
    return r.shuffle(pool.filter(k => diff(k, target) === 1)).concat(r.shuffle(pool.filter(k => diff(k, target) > 1))).slice(0, 3);
  }
  function describe(key, N) {
    const ins = ORDER.filter(k => key.includes(k)).map(k => N[k]), out = ORDER.filter(k => !key.includes(k)).map(k => N[k]);
    if (!out.length) return 'inside all three shapes';
    return 'inside ' + listWords(ins) + ', but outside ' + listWords(out);
  }
  function dotPuzzle(r, level, target) {
    const kind = { round: level >= 2 && r.f() < 0.5 ? 'oval' : 'circle', box: level >= 2 && r.f() < 0.5 ? 'rect' : 'square', flip: level >= 2 };
    const N = { C: 'the ' + kind.round, S: kind.box === 'rect' ? 'the rectangle' : 'the square', T: 'the triangle' };
    const ex = dotTile(r, target, kind);
    const tiles = [dotTile(r, target, kind)].concat(nearMisses(target, r).map(k => dotTile(r, k, kind)));
    const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => tiles[i]), answer = order.indexOf(0);
    const draw = t => t.shapes.map(shapeSvg).join('') + dot(t.dot.x, t.dot.y);
    return {
      type: 'dot', title: 'Dot in the shapes',
      prompt: 'The dot in the example is inside some shapes and outside others. In which figure is the dot inside exactly the same shapes?',
      stem: open(120, 140, 'Example') + panel(120, 140) + frame(0, 0) + draw(ex) + label(60, 134, 'Example') + '</svg>',
      options: opts.map(t => tile(draw(t))), answer,
      hint: `In the example, the dot is ${describe(target, N)}. Check each figure against all three shapes, not just one.`,
      why: L => `${L[answer]}: its dot is ${describe(target, N)}, just like the example. ` +
        opts.map((t, i) => i === answer ? '' : `${L[i]}'s dot is ${describe(t.memb, N)}.`).filter(Boolean).join(' '),
      meta: { target, example: ex, tiles: opts },
    };
  }

  // ================================================================ 2 and 6. Grid figures: odd one out, and mirror images
  const rot = ([c, q]) => [2 - q, c];   // a quarter turn clockwise, inside a 3 x 3 box
  const mirX = ([c, q]) => [2 - c, q];  // flip left to right
  const mirY = ([c, q]) => [c, 2 - q];  // flip top to bottom
  function norm(F) {
    const mc = Math.min(...F.cells.map(p => p[0])), mq = Math.min(...F.cells.map(p => p[1])), f = p => [p[0] - mc, p[1] - mq];
    const out = { cells: F.cells.map(f).sort((a, b) => a[1] - b[1] || a[0] - b[0]), dot: f(F.dot) };
    if (F.ring) out.ring = f(F.ring);
    return out;
  }
  const apply = (F, op) => norm(F.ring ? { cells: F.cells.map(op), dot: op(F.dot), ring: op(F.ring) } : { cells: F.cells.map(op), dot: op(F.dot) });
  const fkey = F => F.cells.map(p => p.join(',')).join(';') + '|' + F.dot.join(',') + (F.ring ? '|' + F.ring.join(',') : '');
  function rotK(F, k) { let x = F; for (let i = 0; i < k; i++) x = apply(x, rot); return x; }
  function polyomino(r, n, ring) {
    for (;;) {
      const cells = [[r.int(0, 2), r.int(0, 2)]];
      while (cells.length < n) {
        const [c, q] = r.pick(cells), [dc, dq] = r.pick([[1, 0], [-1, 0], [0, 1], [0, -1]]), nc = c + dc, nq = q + dq;
        if (nc < 0 || nc > 2 || nq < 0 || nq > 2 || cells.some(p => p[0] === nc && p[1] === nq)) continue;
        cells.push([nc, nq]);
      }
      const d = r.pick(cells), F = norm(ring ? { cells, dot: d, ring: r.pick(cells.filter(c => c !== d)) } : { cells, dot: d });
      const rots = [0, 1, 2, 3].map(k => fkey(rotK(F, k))), mirs = [0, 1, 2, 3].map(k => fkey(rotK(apply(F, mirX), k)));
      if (new Set(rots).size === 4 && !mirs.some(m => rots.includes(m))) return F;  // no symmetry at all
    }
  }
  function gridSvg(F, cell) {
    const w = 1 + Math.max(...F.cells.map(c => c[0])), h = 1 + Math.max(...F.cells.map(c => c[1]));
    const ox = (120 - w * cell) / 2, oy = (120 - h * cell) / 2;
    return F.cells.map(([c, q]) => `<rect x="${n1(ox + c * cell)}" y="${n1(oy + q * cell)}" width="${cell}" height="${cell}" ${S}/>`).join('') +
      dot(ox + (F.dot[0] + 0.5) * cell, oy + (F.dot[1] + 0.5) * cell, 5.5) +
      (F.ring ? `<circle cx="${n1(ox + (F.ring[0] + 0.5) * cell)}" cy="${n1(oy + (F.ring[1] + 0.5) * cell)}" r="6" fill="#fff" stroke="${INK}" stroke-width="2.4"/>` : '');
  }
  function oddPuzzle(r, level) {
    const F = level >= 4 ? polyomino(r, 6, true) : polyomino(r, level >= 2 ? 5 : 4), ks = r.shuffle([0, 1, 2, 3]).slice(0, 3);
    const figs = ks.map(k => rotK(F, k)).concat([rotK(apply(F, mirX), r.int(0, 3))]);
    const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => figs[i]), answer = order.indexOf(3);
    return {
      type: 'odd', title: 'Odd one out',
      prompt: 'Three of these figures are the same shape, just turned around. Which one is different?',
      stem: null, options: opts.map(f => tile(gridSvg(f, 26))), answer,
      hint: 'Pick one figure and turn it in your head a quarter turn at a time. Three figures can be turned to match each other; the odd one would have to be flipped over.',
      why: L => `${L[answer]} is a mirror image of the others, so no amount of turning makes it match. ${listWords(opts.map((f, i) => i === answer ? null : L[i]).filter(Boolean))} are the same figure turned around.`,
      meta: { figs: opts },
    };
  }
  function mirPuzzle(r, level) {
    const F = polyomino(r, level >= 3 ? 5 : r.pick([4, 5]));
    const figs = [apply(F, mirX), apply(F, mirY), rotK(F, 2), rotK(F, r.pick([1, 3]))];
    const names = ['', 'is flipped upside down', 'is turned halfway around', 'is turned a quarter turn'];
    const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => figs[i]), answer = order.indexOf(0);
    return {
      type: 'mirror', title: 'Mirror image',
      prompt: 'Which figure shows the example as it would look in a mirror placed to its right?',
      stem: open(176, 140, 'Example with a mirror to its right') + panel(176, 140) + frame(0, 0) + gridSvg(F, 26) +
        `<line x1="150" y1="8" x2="150" y2="112" stroke="#777" stroke-width="2.4" stroke-dasharray="6 5"/>` + label(60, 134, 'Example') + label(150, 134, 'Mirror') + '</svg>',
      options: opts.map(f => tile(gridSvg(f, 26))), answer,
      hint: 'A mirror on the right swaps left and right. Whatever is at the top stays at the top.',
      why: L => `${L[answer]}: left and right are swapped, and top and bottom stay where they were. ` +
        opts.map((f, i) => i === answer ? '' : `${L[i]} ${names[order[i]]}.`).filter(Boolean).join(' '),
      meta: { base: F, figs: opts },
    };
  }

  // ================================================================ 3. What comes next
  const P8 = (k, rad) => { const a = (k % 8 + 8) % 8 * Math.PI / 4; return [60 + rad * Math.sin(a), 60 - rad * Math.cos(a)]; };  // 8 directions, clockwise from the top
  const m8 = k => (k % 8 + 8) % 8, m4 = k => (k % 4 + 4) % 4;
  function arrowSvg(k, len) {
    const a = m8(k) * Math.PI / 4, dx = Math.sin(a), dy = -Math.cos(a), tx = 60 + len * dx, ty = 60 + len * dy;
    const bx = tx - 13 * dx, by = ty - 13 * dy, px = -dy * 7.5, py = dx * 7.5;
    return `<line x1="${n1(60 - 16 * dx)}" y1="${n1(60 - 16 * dy)}" x2="${n1(bx)}" y2="${n1(by)}" ${S}/>` +
      `<polygon points="${n1(tx)},${n1(ty)} ${n1(bx + px)},${n1(by + py)} ${n1(bx - px)},${n1(by - py)}" fill="${INK}"/>`;
  }
  const CORNER = [[13, 13], [95, 13], [95, 95], [13, 95]];  // clockwise from top left
  const SEQ = {
    arrow: {
      make(r, level) { const da = level === 1 ? 2 : r.pick([1, 3]), ds = r.pick([1, -1]); return { a0: r.int(0, 7), s0: r.int(0, 3), da, ds }; },
      at: (P, t) => ({ a: m8(P.a0 + t * P.da), s: m4(P.s0 + t * P.ds) }),
      wrong: (P, A) => [{ a: A.a, s: m4(A.s - P.ds) }, { a: m8(A.a - P.da), s: A.s }, { a: m8(A.a - P.da), s: m4(A.s - P.ds) }],
      draw: st => arrowSvg(st.a, 36) + `<rect x="${CORNER[st.s][0]}" y="${CORNER[st.s][1]}" width="12" height="12" fill="${INK}"/>`,
      rule: P => `The arrow turns ${deg(P.da)} clockwise each step, and the small square moves one corner ${P.ds > 0 ? 'clockwise' : 'counter-clockwise'}.`,
      hint: 'Follow the arrow and the small square separately. How far does each one move from one figure to the next?',
    },
    pie: {
      make(r, level) { return { p0: r.int(0, 7), q0: r.int(0, 7), dp: level === 1 ? 1 : r.pick([2, 3]), dq: -1 }; },
      at: (P, t) => ({ p: m8(P.p0 + t * P.dp), q: m8(P.q0 + t * P.dq) }),
      wrong: (P, A) => [{ p: A.p, q: m8(A.q - P.dq) }, { p: m8(A.p - P.dp), q: A.q }, { p: m8(A.p - P.dp), q: m8(A.q - P.dq) }],
      draw: st => {
        const [x1, y1] = P8(st.p, 38), [x2, y2] = P8(st.p + 1, 38), [qx, qy] = P8(st.q + 0.5, 49);
        let h = `<path d="M60 60L${n1(x1)} ${n1(y1)}A38 38 0 0 1 ${n1(x2)} ${n1(y2)}Z" fill="${INK}"/><circle cx="60" cy="60" r="38" ${S}/>`;
        for (let k = 0; k < 4; k++) { const [ax, ay] = P8(k, 38), [bx, by] = P8(k + 4, 38); h += `<line x1="${n1(ax)}" y1="${n1(ay)}" x2="${n1(bx)}" y2="${n1(by)}" stroke="${INK}" stroke-width="1.6"/>`; }
        return h + dot(qx, qy, 5);
      },
      rule: P => `The black slice moves ${P.dp} slice${P.dp > 1 ? 's' : ''} clockwise each step, and the dot outside moves one place counter-clockwise.`,
      hint: 'Watch the black slice and the outside dot separately. Count how many places each one moves per step, and in which direction.',
    },
    poly: {
      make(r, level) { return { n0: level === 1 ? 3 : r.pick([3, 4]) }; },
      at: (P, t) => ({ n: P.n0 + t, mid: t % 2 === 0 }),
      wrong: (P, A) => [{ n: A.n - 1, mid: A.mid }, { n: A.n + 1 <= 8 ? A.n + 1 : A.n - 2, mid: A.mid }, { n: A.n, mid: !A.mid }],
      draw: st => {
        const pts = []; for (let i = 0; i < st.n; i++) { const a = -Math.PI / 2 + i * 2 * Math.PI / st.n; pts.push(n1(60 + 36 * Math.cos(a)) + ',' + n1(62 + 36 * Math.sin(a))); }
        return `<polygon points="${pts.join(' ')}" ${S}/>` + (st.mid ? dot(60, 62, 6) : dot(103, 17, 6));
      },
      rule: () => 'Each shape has one more side than the one before, and the dot switches between the middle and the corner.',
      hint: 'Count the sides of each shape, and watch where the dot is each time.',
    },
    dots: {
      // three circles are already filled in the first figure, so the path is clear before the answer is needed
      make(r) { return { path: r.pick([[0, 1, 2, 5, 4, 3, 6, 7, 8], [0, 1, 2, 5, 8, 7, 6, 3, 4], [6, 3, 0, 1, 4, 7, 8, 5, 2]]), c0: 3 }; },
      at: (P, t) => ({ on: P.path.slice(0, P.c0 + t).slice().sort((a, b) => a - b) }),
      wrong(P, A) {
        const next = P.path[A.on.length - 1], spare = P.path.filter(k => !A.on.includes(k) && k !== P.path[A.on.length])[0];
        return [{ on: A.on.filter(k => k !== next).concat([spare]).sort((a, b) => a - b) }, { on: A.on.slice(0, 0).concat(P.path.slice(0, A.on.length - 1)).sort((a, b) => a - b) },
          { on: P.path.slice(0, A.on.length + 1).sort((a, b) => a - b) }];
      },
      draw: st => { let h = ''; for (let k = 0; k < 9; k++) { const x = 30 + (k % 3) * 30, y = 30 + Math.floor(k / 3) * 30; h += st.on.includes(k) ? `<circle cx="${x}" cy="${y}" r="10" fill="${INK}"/>` : `<circle cx="${x}" cy="${y}" r="10" ${S}/>`; } return h; },
      rule: P => `One more circle fills in at each step, always the next one along the same path (${P.path[0] === 6 ? 'up, across and down the columns' : P.path[4] === 4 ? 'along the rows, snaking back and forth' : 'around the outside, clockwise'}).`,
      hint: 'Notice the order in which the circles fill in. Where would the next one go if the pattern continues?',
    },
    clock: {
      make(r, level) { const dl = level === 1 ? 2 : r.pick([1, 3]); let ds = r.pick([1, 2, 3].filter(d => d !== dl)); if (r.f() < 0.5) ds = -ds; return { l0: r.int(0, 7), s0: r.int(0, 7), dl, ds }; },
      at: (P, t) => ({ l: m8(P.l0 + t * P.dl), s: m8(P.s0 + t * P.ds) }),
      wrong(P, A) { const w = [{ l: A.l, s: m8(A.s - P.ds) }, { l: m8(A.l - P.dl), s: A.s }]; w.push(A.l !== A.s ? { l: A.s, s: A.l } : { l: m8(A.l - P.dl), s: m8(A.s - P.ds) }); return w; },
      draw: st => {
        const [lx, ly] = P8(st.l, 37), [sx, sy] = P8(st.s, 22);
        return `<circle cx="60" cy="60" r="45" ${S}/><line x1="60" y1="60" x2="${n1(lx)}" y2="${n1(ly)}" stroke="${INK}" stroke-width="2.6" stroke-linecap="round"/>` +
          `<line x1="60" y1="60" x2="${n1(sx)}" y2="${n1(sy)}" stroke="${INK}" stroke-width="5.5" stroke-linecap="round"/>` + dot(60, 60, 3.5);
      },
      rule: P => `The long hand moves ${deg(P.dl)} clockwise each step, and the short hand moves ${deg(Math.abs(P.ds))} ${P.ds > 0 ? 'clockwise' : 'counter-clockwise'}.`,
      hint: 'Follow one hand at a time. How far does the long hand move each step? And the short hand?',
    },
    // extreme: the black dot's step grows by one each time
    accel: {
      make(r) { return { p0: r.int(0, 7), q0: r.int(0, 7), d0: r.int(1, 2) }; },
      at: (P, t) => ({ p: m8(P.p0 + P.d0 * t + t * (t - 1) / 2), q: m8(P.q0 - t) }),
      wrong: (P, A) => [{ p: m8(A.p - 1), q: A.q }, { p: A.p, q: m8(A.q + 1) }, { p: m8(A.p - 1), q: m8(A.q + 1) }],
      valid: st => st.p !== st.q,
      draw: st => {
        let h = `<circle cx="60" cy="60" r="40" ${S}/>`;
        for (let k = 0; k < 8; k++) { const [ax, ay] = P8(k, 34), [bx, by] = P8(k, 46); h += `<line x1="${n1(ax)}" y1="${n1(ay)}" x2="${n1(bx)}" y2="${n1(by)}" stroke="${INK}" stroke-width="1.8"/>`; }
        const [px, py] = P8(st.p, 40), [qx, qy] = P8(st.q, 40);
        return h + dot(px, py, 7) + `<circle cx="${n1(qx)}" cy="${n1(qy)}" r="7" fill="#fff" stroke="${INK}" stroke-width="2.6"/>`;
      },
      rule: P => `The black dot moves ${P.d0}, then ${P.d0 + 1}, then ${P.d0 + 2} places clockwise: one more each time, so next it moves ${P.d0 + 3}. The white ring moves one place counter-clockwise each step.`,
      hint: 'Count how many places the black dot moves each time. Does the step stay the same, or does it change in a pattern? Then check the white ring.',
    },
    // extreme: the arrow turns forward, then back, over and over
    zigzag: {
      make(r) { const up = r.pick([2, 3]); return { a0: r.int(0, 7), s0: r.int(0, 3), up, back: 1 }; },
      at: (P, t) => ({ a: m8(P.a0 + Math.ceil(t / 2) * P.up - Math.floor(t / 2) * P.back), s: m4(P.s0 + t) }),
      wrong: (P, A) => { const a3 = m8(A.a + P.back); return [{ a: m8(a3 + P.up), s: A.s }, { a: A.a, s: m4(A.s - 1) }, { a: a3, s: A.s }]; },
      draw: st => arrowSvg(st.a, 36) + `<rect x="${CORNER[st.s][0]}" y="${CORNER[st.s][1]}" width="12" height="12" fill="${INK}"/>`,
      rule: P => `The arrow turns ${deg(P.up)} clockwise, then ${deg(P.back)} back, again and again, so the next turn is ${deg(P.back)} back. The small square moves one corner clockwise each step.`,
      hint: 'Compare each arrow with the one just before it. The turns are not all the same size or direction, but they repeat. The small square is simpler.',
    },
    // extreme: two slices moving opposite ways at different speeds
    pie2: {
      make(r) { const db = r.pick([2, 3]); return { b0: r.int(0, 7), g0: r.int(0, 7), db, dg: -(5 - db) }; },
      at: (P, t) => ({ b: m8(P.b0 + t * P.db), g: m8(P.g0 + t * P.dg) }),
      wrong: (P, A) => [{ b: A.b, g: m8(A.g - P.dg) }, { b: m8(A.b - P.db), g: A.g }, { b: A.g, g: A.b }],
      valid: st => st.b !== st.g,
      draw: st => {
        const slice = (k, fill) => { const [x1, y1] = P8(k, 40), [x2, y2] = P8(k + 1, 40); return `<path d="M60 60L${n1(x1)} ${n1(y1)}A40 40 0 0 1 ${n1(x2)} ${n1(y2)}Z" fill="${fill}"/>`; };
        let h = slice(st.b, INK) + slice(st.g, GRAY) + `<circle cx="60" cy="60" r="40" ${S}/>`;
        for (let k = 0; k < 4; k++) { const [ax, ay] = P8(k, 40), [bx, by] = P8(k + 4, 40); h += `<line x1="${n1(ax)}" y1="${n1(ay)}" x2="${n1(bx)}" y2="${n1(by)}" stroke="${INK}" stroke-width="1.6"/>`; }
        return h;
      },
      rule: P => `The black slice moves ${P.db} slices clockwise each step, and the gray slice moves ${-P.dg} slices counter-clockwise.`,
      hint: 'Follow the black slice and the gray slice separately. Count how far each one moves per step, and which way.',
    },
  };
  const skey = st => JSON.stringify(st);
  function seqPuzzle(r, level, kind) {
    const T = SEQ[kind];
    for (let tries = 0; tries < 50; tries++) {
      const P = T.make(r, level), frames = [0, 1, 2, 3].map(t => T.at(P, t)), A = T.at(P, 4), W = T.wrong(P, A);
      const all = [A].concat(W);
      if (new Set(all.map(skey)).size !== 4) continue;
      if (T.valid && !frames.concat(all).every(T.valid)) continue;
      const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      const stem = open(640, 120, 'Sequence of four figures and a question mark') + panel(640, 120) +
        frames.map((st, i) => frame(i * 130, 0) + at(i * 130, 0, T.draw(st))).join('') + qTile(520) + '</svg>';
      return {
        type: 'sequence', title: 'What comes next?', prompt: 'Which figure comes next in the sequence?', stem,
        options: opts.map(st => tile(T.draw(st))), answer, hint: T.hint,
        why: L => `${T.rule(P)} So the next figure is ${L[answer]}.`,
        meta: { kind, P, frames, opts, A },
      };
    }
    throw new Error('sequence ' + kind);
  }

  // ================================================================ 4. Complete the grid (3 x 3)
  const SHAPES = ['circle', 'square', 'triangle'], FILLS = ['white', 'black', 'gray'];
  function latin(r) {  // a random 3 x 3 Latin square of 0..2
    const rows = r.shuffle([0, 1, 2]), cols = r.shuffle([0, 1, 2]), sym = r.shuffle([0, 1, 2]);
    return rows.map(i => cols.map(j => sym[(i + j) % 3]));
  }
  function smallShape(kind, fill, x, y, s) {
    const fa = fill === 'black' ? `fill="${INK}" stroke="${INK}"` : `fill="${fill === 'gray' ? GRAY : '#fff'}" stroke="${INK}"`, sw = `stroke-width="2.2" stroke-linejoin="round"`;
    if (kind === 'circle') return `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(s / 2)}" ${fa} ${sw}/>`;
    if (kind === 'square') return `<rect x="${n1(x - s / 2)}" y="${n1(y - s / 2)}" width="${n1(s)}" height="${n1(s)}" ${fa} ${sw}/>`;
    const h = s * 0.9; return `<polygon points="${n1(x)},${n1(y - h / 2)} ${n1(x - s / 2)},${n1(y + h / 2)} ${n1(x + s / 2)},${n1(y + h / 2)}" ${fa} ${sw}/>`;
  }
  function cellSvg(c, box, s) {  // c: {shape, count, fill}; draws `count` shapes centred in a box of width `box`
    const gap = s * 0.35, w = c.count * s + (c.count - 1) * gap, x0 = (box - w) / 2 + s / 2;
    let h = ''; for (let i = 0; i < c.count; i++) h += smallShape(SHAPES[c.shape], FILLS[c.fill], x0 + i * (s + gap), box / 2, s);
    return h;
  }
  const MAT_RULES = {  // what each attribute does along rows and down columns
    A: { shape: 'latin', count: 'col', fill: 'row' },
    B: { shape: 'latin', count: 'latin', fill: 'col' },
    C: { shape: 'row', count: 'latin', fill: 'latin' },
  };
  function matPuzzle(r, level, _a, slot) {
    const variant = level === 1 ? 'A' : (slot % 2 === 0 ? 'B' : (level === 3 ? 'C' : 'A'));
    const rule = MAT_RULES[variant];
    for (let tries = 0; tries < 40; tries++) {
      const val = {};
      for (const at of ['shape', 'count', 'fill']) {
        if (rule[at] === 'latin') { const L = latin(r); val[at] = (i, j) => L[i][j]; }
        else if (rule[at] === 'row') { const p = r.shuffle([0, 1, 2]); val[at] = i => p[i]; }
        else { const p = r.shuffle([0, 1, 2]); val[at] = (i, j) => p[j]; }
      }
      // if two attributes vary in exactly the same pattern the grid is ambiguous to read; try again
      const sig = at => [0, 1, 2].map(i => [0, 1, 2].map(j => val[at](i, j))).flat();
      const same = (a, b) => { const m = {}; return sig(a).every((v, k) => (m[v] === undefined ? (m[v] = sig(b)[k], true) : m[v] === sig(b)[k])); };
      if (same('shape', 'count') || same('shape', 'fill') || same('count', 'fill')) continue;
      const cell = (i, j) => ({ shape: val.shape(i, j), count: val.count(i, j) + 1, fill: val.fill(i, j) });
      const A = cell(2, 2), others = (v, n) => r.pick([0, 1, 2].filter(x => x !== v)) + n;
      const W = [{ ...A, shape: others(A.shape, 0) }, { ...A, count: others(A.count - 1, 1) }, { ...A, fill: others(A.fill, 0) }];
      const all = [A].concat(W), order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      let g = open(204, 204, 'A 3 by 3 grid with the bottom-right figure missing') + panel(204, 204);
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
        const x = 3 + j * 67, y = 3 + i * 67;
        g += `<rect x="${x}" y="${y}" width="64" height="64" rx="2" fill="#fff" stroke="#c4c4c4" stroke-width="1.4"${i === 2 && j === 2 ? ' stroke-dasharray="5 4"' : ''}/>`;
        g += i === 2 && j === 2 ? `<text x="${x + 32}" y="${y + 44}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="34" font-weight="700" fill="#8a8a8a">?</text>` : at(x, y, cellSvg(cell(i, j), 64, 15));
      }
      g += '</svg>';
      const say = c => `${['one', 'two', 'three'][c.count - 1]} ${FILLS[c.fill]} ${SHAPES[c.shape]}${c.count > 1 ? 's' : ''}`;
      const reason = at => {
        const what = { shape: 'shape', count: 'number of shapes', fill: 'shading' }[at];
        const val = at === 'shape' ? 'a ' + SHAPES[A.shape] : at === 'count' ? ['one', 'two', 'three'][A.count - 1] : FILLS[A.fill];
        if (rule[at] === 'latin') return `${{ shape: 'Each row has a circle, a square and a triangle', count: 'Each row has one, two and three shapes', fill: 'Each row has one white, one black and one gray figure' }[at]}, so the missing ${what} is ${val}`;
        if (rule[at] === 'row') return `The ${what} stays the same along each row, so the missing ${what} is ${val}, like the rest of the bottom row`;
        return `The ${what} stays the same down each column, so the missing ${what} is ${val}, like the rest of the last column`;
      };
      return {
        type: 'grid', title: 'Complete the grid', prompt: 'Which figure completes the grid?', stem: g,
        options: opts.map(c => tile(cellSvg(c, 120, 26))), answer,
        hint: 'Check the shape, the number of shapes and the shading one at a time. For each, look along the rows and down the columns for the pattern.',
        why: L => `${reason('shape')}. ${reason('count')}. ${reason('fill')}. So the answer is ${say(A)}: ${L[answer]}.`,
        meta: { variant, rule, grid: [0, 1, 2].map(i => [0, 1, 2].map(j => cell(i, j))), opts, A },
      };
    }
    throw new Error('grid');
  }

  // ================================================================ 5. Analogies: A is to B as C is to ?
  // a figure: a big outline shape, a black dot and an open ring near its edge, and a line from the centre
  const BIG = { circle: 'circle', square: 'square', octagon: 'octagon' };
  const TR = {
    r90: { f: s => ({ ...s, d: m8(s.d + 2), o: m8(s.o + 2), h: m8(s.h + 2) }), say: 'everything turns a quarter turn clockwise', ok: () => true },
    r270: { f: s => ({ ...s, d: m8(s.d - 2), o: m8(s.o - 2), h: m8(s.h - 2) }), say: 'everything turns a quarter turn counter-clockwise', ok: () => true },
    r180: { f: s => ({ ...s, d: m8(s.d + 4), o: m8(s.o + 4), h: m8(s.h + 4) }), say: 'everything turns halfway around', ok: () => true },
    r45: { f: s => ({ ...s, d: m8(s.d + 1), o: m8(s.o + 1), h: m8(s.h + 1) }), say: 'everything turns an eighth of a turn clockwise', ok: s => s.big !== 'square' },
    mx: { f: s => ({ ...s, d: m8(8 - s.d), o: m8(8 - s.o), h: m8(8 - s.h) }), say: 'everything flips left to right, as in a mirror', ok: () => true },
    my: { f: s => ({ ...s, d: m8(4 - s.d), o: m8(4 - s.o), h: m8(4 - s.h) }), say: 'everything flips top to bottom', ok: () => true },
    sw: { f: s => ({ ...s, d: s.o, o: s.d }), say: 'the black dot and the open ring swap places', ok: () => true },
  };
  const anaKey = s => `${s.big}|${s.d}|${s.o}|${s.h}`;
  function anaSvg(s) {
    let h;
    if (s.big === 'circle') h = `<circle cx="60" cy="60" r="44" ${S}/>`;
    else if (s.big === 'square') h = `<rect x="18" y="18" width="84" height="84" ${S}/>`;
    else { const p = []; for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; p.push(n1(60 + 46 * Math.cos(a)) + ',' + n1(60 + 46 * Math.sin(a))); } h = `<polygon points="${p.join(' ')}" ${S}/>`; }
    const [hx, hy] = P8(s.h, 30), [dx, dy] = P8(s.d, 29), [ox, oy] = P8(s.o, 29);
    return h + `<line x1="60" y1="60" x2="${n1(hx)}" y2="${n1(hy)}" ${S}/>` + dot(dx, dy, 6) + `<circle cx="${n1(ox)}" cy="${n1(oy)}" r="6" fill="#fff" stroke="${INK}" stroke-width="2.4"/>`;
  }
  function randomFig(r, big) {
    for (;;) { const s = { big, d: r.int(0, 7), o: r.int(0, 7), h: r.int(0, 7) }; if (s.d !== s.o && s.h !== s.d && s.h !== s.o) return s; }
  }
  function anaPuzzle(r, level, _a, slot) {
    const pool = level === 1 ? ['r90', 'mx', 'r180'] : level === 2 ? ['r90', 'r270', 'mx', 'my', 'r180', 'r45'] : ['r90', 'r270', 'mx', 'my', 'r45', 'sw'];
    for (let tries = 0; tries < 400; tries++) {
      const t = pool[(slot + tries) % pool.length], T = TR[t];
      const bigA = r.pick(Object.keys(BIG)), bigC = r.pick(Object.keys(BIG).filter(b => b !== bigA));
      if (!T.ok({ big: bigA }) || !T.ok({ big: bigC })) continue;
      const A = randomFig(r, bigA), B = T.f(A), C = randomFig(r, bigC), D = T.f(C);
      if (anaKey(A) === anaKey(B) || anaKey(C) === anaKey(D)) continue;
      // B must not also come from another simple change, or the rule would be ambiguous
      if (Object.keys(TR).some(u => u !== t && TR[u].ok(A) && anaKey(TR[u].f(A)) === anaKey(B))) continue;
      const decoys = r.shuffle(Object.keys(TR).filter(u => u !== t && TR[u].ok(C)).map(u => TR[u].f(C)).concat([C]));
      const all = [D]; for (const x of decoys) if (all.length < 4 && !all.some(y => anaKey(y) === anaKey(x))) all.push(x);
      if (all.length < 4) continue;
      const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      const stem = open(640, 120, 'The first figure changes into the second; the third figure and a question mark') + panel(640, 120) +
        frame(0, 0) + at(0, 0, anaSvg(A)) + arrowGlyph(128, 60) + frame(166, 0) + at(166, 0, anaSvg(B)) +
        `<line x1="320" y1="18" x2="320" y2="102" stroke="#bbb" stroke-width="2" stroke-dasharray="4 5"/>` +
        frame(348, 0) + at(348, 0, anaSvg(C)) + arrowGlyph(476, 60) + qTile(514) + '</svg>';
      return {
        type: 'analogy', title: 'Analogy', prompt: 'The first figure changes into the second. Which figure shows the third changing in the same way?', stem,
        options: opts.map(s => tile(anaSvg(s))), answer,
        hint: 'Put the change into words first, like "turns a quarter turn clockwise" or "flips left to right". Then do exactly that to the third figure.',
        why: L => `From the first figure to the second, ${T.say}. Doing the same to the third figure gives ${L[answer]}.`,
        meta: { t, A, B, C, D, opts },
      };
    }
    throw new Error('analogy');
  }


  // ================================================================ Extreme 1. Two dots: both must match
  const ringDot = (x, y) => `<circle cx="${n1(x)}" cy="${n1(y)}" r="5.5" fill="#fff" stroke="${INK}" stroke-width="2.4"/>`;
  function tile2(r, mb, mw, kind) {
    for (let tries = 0; tries < 400; tries++) {
      const shapes = randomShapes(r, kind), kinds = new Set();
      for (let x = 12; x <= 108; x += 6) for (let y = 12; y <= 108; y += 6) kinds.add(memb(shapes, x, y));
      kinds.delete('');
      if (kinds.size < 4 || !kinds.has(mb) || !kinds.has(mw)) continue;
      const find = (target, avoid) => {
        const pts = [];
        for (let i = 0; i < 700 && pts.length < 40; i++) {
          const x = r.int(10, 110), y = r.int(10, 110);
          if (memb(shapes, x, y) !== target || (avoid && Math.hypot(x - avoid.x, y - avoid.y) < 18)) continue;
          const d = Math.min(...shapes.map(s => edgeDist(s, x, y)));
          if (d >= 8.5) pts.push({ x, y, d });
        }
        if (!pts.length) return null;
        pts.sort((a, b) => b.d - a.d);
        return r.pick(pts.slice(0, Math.max(1, Math.ceil(pts.length * 0.4))));
      };
      const b = find(mb); if (!b) continue;
      const w = find(mw, b); if (!w) continue;
      return { shapes, b: { x: b.x, y: b.y }, w: { x: w.x, y: w.y }, mb, mw };
    }
    return null;
  }
  function dot2Puzzle(r, level, pair) {
    const kind = { round: r.f() < 0.5 ? 'oval' : 'circle', box: r.f() < 0.5 ? 'rect' : 'square', flip: true, big: true };
    const N = { C: 'the ' + kind.round, S: kind.box === 'rect' ? 'the rectangle' : 'the square', T: 'the triangle' };
    const near = (m, not) => nearMisses(m, r).find(k => k !== not);
    // the suggested pair of regions first; if the shapes can't fit both dots cleanly, try another pair
    const pairs = [pair].concat(r.shuffle(SETS.flatMap(a => SETS.filter(b => b !== a).map(b => [a, b]))));
    let M1, M2, ex, tiles;
    for (const pr of pairs) {
      [M1, M2] = pr;
      ex = tile2(r, M1, M2, kind); if (!ex) continue;
      tiles = [tile2(r, M1, M2, kind), tile2(r, M1, near(M2, M1), kind), tile2(r, near(M1, M2), M2, kind), tile2(r, M2, M1, kind)];
      if (tiles.every(Boolean)) break;
    }
    if (!tiles || !tiles.every(Boolean)) throw new Error('two dots');
    const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => tiles[i]), answer = order.indexOf(0);
    const draw = t => t.shapes.map(shapeSvg).join('') + dot(t.b.x, t.b.y) + ringDot(t.w.x, t.w.y);
    return {
      type: 'dot2', title: 'Two dots in the shapes',
      prompt: 'In the example, the black dot and the white dot each sit inside certain shapes. In which figure are both dots inside exactly the same shapes as in the example?',
      stem: open(120, 140, 'Example') + panel(120, 140) + frame(0, 0) + draw(ex) + label(60, 134, 'Example') + '</svg>',
      options: opts.map(t => tile(draw(t))), answer,
      hint: 'Check one dot at a time. Note which shapes the black dot is inside in the example, then the white dot. The right figure matches both, and one figure has them the other way round.',
      why: L => `${L[answer]}: the black dot is ${describe(M1, N)}, and the white dot is ${describe(M2, N)}, just like the example. ` +
        opts.map((t, i) => i === answer ? '' : t.mb === M2 && t.mw === M1 ? `${L[i]} has the two dots the other way round.` :
          t.mb !== M1 ? `${L[i]}'s black dot is ${describe(t.mb, N)}.` : `${L[i]}'s white dot is ${describe(t.mw, N)}.`).filter(Boolean).join(' '),
      meta: { ext: true, M1, M2, example: ex, tiles: opts },
    };
  }

  // ================================================================ Extreme 2. Lines that cancel out (a 3 x 3 grid)
  const pop = m => { let c = 0; for (; m; m &= m - 1) c++; return c; };
  function xorCell(m, cx, cy, s) {  // bits: 1 across, 2 up and down, 4 diagonal \, 8 diagonal /, 16 circle
    const d = s * 0.72; let h = '';
    if (m & 1) h += `<line x1="${n1(cx - s)}" y1="${cy}" x2="${n1(cx + s)}" y2="${cy}" ${S}/>`;
    if (m & 2) h += `<line x1="${cx}" y1="${n1(cy - s)}" x2="${cx}" y2="${n1(cy + s)}" ${S}/>`;
    if (m & 4) h += `<line x1="${n1(cx - d)}" y1="${n1(cy - d)}" x2="${n1(cx + d)}" y2="${n1(cy + d)}" ${S}/>`;
    if (m & 8) h += `<line x1="${n1(cx - d)}" y1="${n1(cy + d)}" x2="${n1(cx + d)}" y2="${n1(cy - d)}" ${S}/>`;
    if (m & 16) h += `<circle cx="${cx}" cy="${cy}" r="${n1(s)}" ${S}/>`;
    return h;
  }
  const XOPS = { xor: (a, b) => a ^ b, or: (a, b) => a | b, and: (a, b) => a & b, aNotB: (a, b) => a & ~b & 31, bNotA: (a, b) => b & ~a & 31 };
  function xorPuzzle(r) {
    for (let tries = 0; tries < 800; tries++) {
      const g = [0, 1, 2].map(() => { const a = r.int(1, 31), b = r.int(1, 31); return [a, b, a ^ b]; });
      if (!g.every(([a, b, c]) => (a & b) && c && pop(a) >= 2 && pop(b) >= 2 && a !== b)) continue;
      // every simple rule that fits the complete rows or columns must point to the same missing figure
      const preds = new Set();
      for (const f of Object.values(XOPS)) {
        if ([0, 1].every(i => g[i][2] === f(g[i][0], g[i][1]))) preds.add(f(g[2][0], g[2][1]));
        if ([0, 1].every(j => g[2][j] === f(g[0][j], g[1][j]))) preds.add(f(g[0][2], g[1][2]));
      }
      const A = g[2][2];
      if (preds.size !== 1 || !preds.has(A)) continue;
      const cand = [A, g[2][0] | g[2][1], g[2][0] & g[2][1], A ^ (1 << r.int(0, 4)), A ^ (1 << r.int(0, 4)), A ^ 31];
      const all = []; for (const c of cand) if (c && !all.includes(c) && all.length < 4) all.push(c);
      if (all.length < 4) continue;
      const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      let st = open(204, 204, 'A 3 by 3 grid with the bottom-right figure missing') + panel(204, 204);
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
        const x = 3 + j * 67, y = 3 + i * 67;
        st += `<rect x="${x}" y="${y}" width="64" height="64" rx="2" fill="#fff" stroke="#c4c4c4" stroke-width="1.4"${i === 2 && j === 2 ? ' stroke-dasharray="5 4"' : ''}/>`;
        st += i === 2 && j === 2 ? `<text x="${x + 32}" y="${y + 44}" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="34" font-weight="700" fill="#8a8a8a">?</text>` : xorCell(g[i][j], x + 32, y + 32, 21);
      }
      st += '</svg>';
      return {
        type: 'xor', title: 'Complete the grid', prompt: 'Which figure completes the grid?', stem: st,
        options: opts.map(m => tile(xorCell(m, 60, 60, 38))), answer,
        hint: 'In each row, compare the first two figures with the third. What happens to a line that appears in both of the first two? And to one that appears in only one of them?',
        why: L => `In each row, anything that appears in both of the first two figures disappears from the third, and anything that appears in only one of them carries over. Doing that with the bottom row gives ${L[answer]}.`,
        meta: { grid: g, opts, A },
      };
    }
    throw new Error('xor grid');
  }

  // ================================================================ Extreme 3. Analogies with two changes at once
  const D4 = { id: k => k, r90: k => k + 2, r180: k => k + 4, r270: k => k - 2, mx: k => -k, my: k => 4 - k, dA: k => 6 - k, dB: k => 2 - k };
  const D4SAY = { r90: 'everything turns a quarter turn clockwise', r180: 'everything turns halfway around', r270: 'everything turns a quarter turn counter-clockwise',
    mx: 'everything flips left to right', my: 'everything flips top to bottom', dA: 'everything flips over the diagonal from top left to bottom right',
    dB: 'everything flips over the diagonal from top right to bottom left' };
  const T4 = []; for (const g of Object.keys(D4)) for (const sw of [false, true]) if (g !== 'id' || sw) T4.push({ g, sw });
  const do4 = (st, T) => { const f = D4[T.g]; let d = m8(f(st.d)), o = m8(f(st.o)); if (T.sw) { const x = d; d = o; o = x; } return { big: st.big, d, o, h: m8(f(st.h)) }; };
  const say4 = T => T.g === 'id' ? 'the black dot and the open ring swap places' : D4SAY[T.g] + (T.sw ? ', and the black dot and the open ring swap places' : '');
  const HARD4 = T4.filter(T => (T.g !== 'id' && T.sw) || T.g === 'dA' || T.g === 'dB');
  function anaStem(A, B, C) {
    return open(640, 120, 'The first figure changes into the second; the third figure and a question mark') + panel(640, 120) +
      frame(0, 0) + at(0, 0, anaSvg(A)) + arrowGlyph(128, 60) + frame(166, 0) + at(166, 0, anaSvg(B)) +
      `<line x1="320" y1="18" x2="320" y2="102" stroke="#bbb" stroke-width="2" stroke-dasharray="4 5"/>` +
      frame(348, 0) + at(348, 0, anaSvg(C)) + arrowGlyph(476, 60) + qTile(514) + '</svg>';
  }
  function ana4Puzzle(r, level, _a, slot) {
    for (let tries = 0; tries < 800; tries++) {
      const T = HARD4[(slot * 5 + tries) % HARD4.length];
      const bigA = r.pick(Object.keys(BIG)), bigC = r.pick(Object.keys(BIG).filter(b => b !== bigA));
      const A = randomFig(r, bigA), B = do4(A, T), C = randomFig(r, bigC), D = do4(C, T);
      if (anaKey(A) === anaKey(B) || anaKey(C) === anaKey(D)) continue;
      if (T4.filter(U => anaKey(do4(A, U)) === anaKey(B)).length !== 1) continue;  // exactly one change explains the first pair
      const decoys = r.shuffle(T4.filter(U => U !== T).map(U => do4(C, U)).concat([C]));
      const all = [D]; for (const x of decoys) if (all.length < 4 && !all.some(y => anaKey(y) === anaKey(x))) all.push(x);
      if (all.length < 4) continue;
      const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      return {
        type: 'analogy', title: 'Analogy', prompt: 'The first figure changes into the second. Which figure shows the third changing in the same way?', stem: anaStem(A, B, C),
        options: opts.map(s => tile(anaSvg(s))), answer,
        hint: 'Two things may change at once. Work out how the line moved first; then check whether the black dot and the open ring moved the same way, or traded places.',
        why: L => `From the first figure to the second, ${say4(T)}. Doing the same to the third figure gives ${L[answer]}.`,
        meta: { ext: true, T, A, B, C, D, opts },
      };
    }
    throw new Error('extreme analogy');
  }

  // ================================================================ Extreme 4. Reflect, then turn
  function turnGlyph(cx, cy) {
    return `<path d="M${cx - 14} ${cy}A14 14 0 1 1 ${cx} ${cy + 14}" fill="none" stroke="#777" stroke-width="2.6"/><path d="M${cx - 7} ${cy + 14}l9 -6v12z" fill="#777"/>`;
  }
  function mir4Puzzle(r) {
    const F = polyomino(r, 6, true), MX = apply(F, mirX);
    const figs = [rotK(MX, 1), MX, rotK(F, 1), rotK(MX, 3)];
    const names = ['', 'is only reflected, not turned', 'is only turned, not reflected', 'is reflected and then turned the wrong way'];
    const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => figs[i]), answer = order.indexOf(0);
    return {
      type: 'mirror', title: 'Reflect, then turn',
      prompt: 'Imagine the example reflected in a mirror on its right, and then turned a quarter turn clockwise. Which figure would you get?',
      stem: open(250, 140, 'Example, a mirror to its right, then a quarter turn clockwise') + panel(250, 140) + frame(0, 0) + gridSvg(F, 26) +
        `<line x1="148" y1="8" x2="148" y2="112" stroke="#777" stroke-width="2.4" stroke-dasharray="6 5"/>` + turnGlyph(212, 56) +
        label(60, 134, 'Example') + label(148, 134, 'Mirror') + label(212, 134, 'then ¼ turn') + '</svg>',
      options: opts.map(f => tile(gridSvg(f, 26))), answer,
      hint: 'Take it in two steps. First swap left and right, as in the mirror. Then turn that result a quarter turn clockwise: whatever was at the top ends up on the right.',
      why: L => `${L[answer]}: reflected left to right, then turned a quarter turn clockwise. ` +
        opts.map((f, i) => i === answer ? '' : `${L[i]} ${names[order[i]]}.`).filter(Boolean).join(' '),
      meta: { ext: true, base: F, figs: opts },
    };
  }

  // ================================================================ Extreme 5. Count the triangles
  function triPuzzle(r) {
    for (;;) {
      const n = r.int(2, 3), m = r.int(1, 2);
      const xs = [12].concat(r.shuffle([30, 44, 58, 72, 86]).slice(0, n).sort((a, b) => a - b)).concat([108]);
      if (xs.some((x, i) => i && x - xs[i - 1] < 13)) continue;
      const ys = r.shuffle([42, 58, 74, 88]).slice(0, m).sort((a, b) => a - b);
      if (ys.some((y, i) => i && y - ys[i - 1] < 15)) continue;
      const C2 = (n + 2) * (n + 1) / 2, T = C2 * (m + 1);
      const cand = [T, T - (m + 1), C2 * m, T + n + 1, T - n, T + 2];
      const all = []; for (const c of cand) if (c > 0 && !all.includes(c) && all.length < 4) all.push(c);
      if (all.length < 4) continue;
      const ax = 60, ay = 10, by = 108, xL = y => ax - 48 * (y - ay) / (by - ay), xR = y => ax + 48 * (y - ay) / (by - ay);
      const fig = xs.map(x => `<line x1="${ax}" y1="${ay}" x2="${x}" y2="${by}" ${S}/>`).join('') +
        ys.concat([by]).map(y => `<line x1="${n1(xL(y))}" y1="${y}" x2="${n1(xR(y))}" y2="${y}" ${S}/>`).join('');
      const order = r.shuffle([0, 1, 2, 3]), opts = order.map(i => all[i]), answer = order.indexOf(0);
      return {
        type: 'count', title: 'Count the triangles', prompt: 'How many triangles of any size are in this figure?',
        stem: open(120, 120, 'A triangle divided by lines') + frame(0, 0) + fig + '</svg>',
        options: opts.map(v => tile(`<text x="60" y="76" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="44" font-weight="700" fill="${INK}">${v}</text>`, String(v))), answer,
        hint: 'Every triangle here has its top corner at the very top point. For each horizontal line (the bottom edge counts), count the triangles it closes off, then add them up.',
        why: L => `Every triangle uses two of the ${n + 2} lines from the top point (${C2} possible pairs) and one of the ${m + 1} horizontal lines, counting the bottom edge, to close it off: ${C2} × ${m + 1} = ${T}. So the answer is ${L[answer]}.`,
        meta: { ext: true, apex: [ax, ay], base: by, xs, ys, T, opts },
      };
    }
  }


  // ================================================================ 7. Which one doesn't belong? Five figures; four follow a rule, one breaks it
  // Each family returns figure specs (drawn by drawSpec), the odd one's position, and per-figure attributes.
  // A puzzle is kept only if the rule splits 4-1 and no other attribute singles out a different figure.
  const NAME = { 3: 'triangle', 4: 'square', 5: 'pentagon', 6: 'hexagon', 7: 'heptagon', 8: 'octagon' };
  const FILLC = { none: 'none', black: INK, gray: GRAY, white: '#fff' };
  function polyVerts(p) {
    const out = [];
    for (let i = 0; i < p.n; i++) {
      const a = (p.rot - 90 + i * 360 / p.n + (p.jit ? p.jit[i] : 0)) * Math.PI / 180, rr = p.r * (p.irr ? p.irr[i] : 1);
      out.push([n1(p.cx + rr * Math.cos(a)), n1(p.cy + rr * Math.sin(a))]);
    }
    return out;
  }
  function inV(V, x, y) {
    let c = false;
    for (let i = 0, j = V.length - 1; i < V.length; j = i++) {
      const [xi, yi] = V[i], [xj, yj] = V[j];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
    }
    return c;
  }
  const edgeV = (V, x, y) => Math.min(...V.map((p, i) => segDist(p, V[(i + 1) % V.length], x, y)));
  const maxAngle = V => Math.max(...V.map((p, i) => {  // the widest interior angle, in degrees: near 180 means a corner is hard to see
    const a = V[(i + V.length - 1) % V.length], b = V[(i + 1) % V.length], u = [a[0] - p[0], a[1] - p[1]], w = [b[0] - p[0], b[1] - p[1]];
    return Math.acos((u[0] * w[0] + u[1] * w[1]) / (Math.hypot(...u) * Math.hypot(...w))) * 180 / Math.PI;
  }));
  function arcSvg(cx, cy, R, a0, len, dir, w) {
    const P = a => [cx + R * Math.sin(a * Math.PI / 180), cy - R * Math.cos(a * Math.PI / 180)], a1 = a0 + dir * len, [x0, y0] = P(a0), [x1, y1] = P(a1);
    const rad = a1 * Math.PI / 180, tx = dir * Math.cos(rad), ty = dir * Math.sin(rad), nx = -ty, ny = tx;
    return `<path d="M${n1(x0)} ${n1(y0)}A${R} ${R} 0 ${len > 180 ? 1 : 0} ${dir > 0 ? 1 : 0} ${n1(x1)} ${n1(y1)}" fill="none" stroke="${INK}" stroke-width="${w || 3}"/>` +
      `<polygon points="${n1(x1 + 7 * tx)},${n1(y1 + 7 * ty)} ${n1(x1 - 7 * tx + 7 * nx)},${n1(y1 - 7 * ty + 7 * ny)} ${n1(x1 - 7 * tx - 7 * nx)},${n1(y1 - 7 * ty - 7 * ny)}" fill="${INK}"/>` + dot(x0, y0, 3.5);
  }
  function smallSvg(k, x, y) {
    return k === 'C' ? `<circle cx="${x}" cy="${y}" r="12" ${S}/>` : k === 'T' ? `<polygon points="${pts(3, x, y + 2, 15, 0)}" ${S}/>` :
      `<polygon points="${pts({ S: 4, P: 5, H: 6 }[k], x, y, 15, { S: 45, P: 0, H: 30 }[k])}" ${S}/>`;
  }
  const pts = (n, cx, cy, r, rot) => Array.from({ length: n }, (_, i) => { const a = (rot - 90 + i * 360 / n) * Math.PI / 180; return n1(cx + r * Math.cos(a)) + ',' + n1(cy + r * Math.sin(a)); }).join(' ');
  function drawSpec(f) {
    switch (f.k) {
      case 'poly': return `<polygon points="${polyVerts(f).map(p => p.join(',')).join(' ')}" fill="${FILLC[f.fill || 'none']}" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>`;
      case 'dot': return dot(f.cx, f.cy, f.r || 5);
      case 'ball': return `<circle cx="${f.cx}" cy="${f.cy}" r="8.5" fill="${f.black ? INK : '#fff'}" stroke="${INK}" stroke-width="2.4"/>`;
      case 'arc': return (f.track ? `<circle cx="${f.cx}" cy="${f.cy}" r="${f.R}" fill="none" stroke="#d6d6d6" stroke-width="2"/>` : '') + arcSvg(f.cx, f.cy, f.R, f.a0, f.len, f.dir, f.w);
      case 'grid': { const cs = f.n === 3 ? 26 : 21, o = 60 - f.n * cs / 2; let h = ''; for (let i = 0; i < f.n * f.n; i++) h += `<rect x="${o + (i % f.n) * cs}" y="${o + Math.floor(i / f.n) * cs}" width="${cs}" height="${cs}" fill="${f.cells.includes(i) ? INK : '#fff'}" stroke="${INK}" stroke-width="2.2"/>`; return h; }
      case 'arrow': { const dx = f.x2 - f.x1, dy = f.y2 - f.y1, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, bx = f.x2 - 12 * ux, by = f.y2 - 12 * uy;
        return `<line x1="${n1(f.x1)}" y1="${n1(f.y1)}" x2="${n1(bx)}" y2="${n1(by)}" ${S}/><polygon points="${n1(f.x2)},${n1(f.y2)} ${n1(bx - 7 * uy)},${n1(by + 7 * ux)} ${n1(bx + 7 * uy)},${n1(by - 7 * ux)}" fill="${INK}"/>`; }
      case 'sq': return `<rect x="${n1(f.cx - 6)}" y="${n1(f.cy - 6)}" width="12" height="12" fill="${INK}"/>`;
      case 'polyo': return gridSvg(f.F, f.F.cells.length >= 6 ? 24 : 26);
      case 'small': return smallSvg(f.kind, f.cx, f.cy);
    }
    return '';
  }
  const othersOf = (L, odd) => listWords([0, 1, 2, 3, 4].filter(i => i !== odd).map(i => L[i]));
  function standsOutOnlyOdd(attrs, odd) {
    for (const k of Object.keys(attrs[0])) {
      const vals = attrs.map(a => JSON.stringify(a[k])), cnt = {};
      vals.forEach(v => { cnt[v] = (cnt[v] || 0) + 1; });
      const singles = vals.map((v, i) => (cnt[v] === 1 ? i : -1)).filter(i => i >= 0);
      if (k === 'rule') { if (Object.keys(cnt).length !== 2 || singles.length !== 1 || singles[0] !== odd) return false; }
      else if (singles.length === 1 && singles[0] !== odd) return false;
    }
    return true;
  }
  function spotIn(r, V, inside, clearance, tries) {
    for (let t = 0; t < (tries || 400); t++) {
      const x = r.int(10, 110), y = r.int(10, 110);
      if (inV(V, x, y) === inside && edgeV(V, x, y) >= clearance) return [x, y];
    }
    return null;
  }
  function clusterDots(k, cx, cy) {
    const per = k > 4 ? 3 : 2, rows = Math.ceil(k / per), out = [];
    for (let i = 0; i < k; i++) { const row = Math.floor(i / per), inRow = Math.min(per, k - row * per), col = i - row * per; out.push({ k: 'dot', cx: n1(cx + (col - (inRow - 1) / 2) * 14), cy: n1(cy + (row - (rows - 1) / 2) * 14), r: 4.5 }); }
    return out;
  }
  const FAM = {
    inside(r) {  // the dot is inside the shape, except in one figure
      const ns = r.shuffle([3, 4, 5, 6, 8]), odd = r.int(0, 4), figs = [];
      for (let i = 0; i < 5; i++) {
        const P = { k: 'poly', n: ns[i], cx: r.int(56, 64), cy: r.int(56, 64), r: r.int(34, 39), rot: r.int(0, 359) }, p = spotIn(r, polyVerts(P), i !== odd, 9);
        if (!p) return null;
        figs.push([P, { k: 'dot', cx: p[0], cy: p[1] }]);
      }
      return { figs, odd, attrs: ns.map((n, i) => ({ rule: i !== odd, parity: n % 2 })),
        hint: 'Look at where the dot is in each figure, compared with its shape.',
        why: L => `In every figure except ${L[odd]}, the dot is inside the shape. ${L[odd]}'s dot sits outside its ${NAME[ns[odd]]}.` };
    },
    sides(r, level) {  // all the same number of sides but one
      const N = level === 1 ? r.pick([3, 4, 5]) : level === 2 ? r.pick([4, 5, 6]) : r.pick([5, 6, 7]);
      const N2 = N === 3 ? 4 : r.pick([N - 1, N + 1].filter(v => v >= 3 && v <= 8)), odd = r.int(0, 4);
      const fills = r.shuffle(level === 1 && r.f() < 0.4 ? ['none', 'none', 'none', 'none', 'none'] : ['gray', 'gray', 'none', 'none', 'none']), figs = [];
      for (let i = 0; i < 5; i++) {
        const n = i === odd ? N2 : N;
        const P = { k: 'poly', n, cx: 60, cy: 60, r: r.int(34, 40), rot: r.int(0, 359), fill: fills[i] };
        if (level >= 2) { P.irr = Array.from({ length: n }, () => r.int(74, 100) / 100); P.jit = Array.from({ length: n }, () => r.int(-9, 9)); }
        if (maxAngle(polyVerts(P)) > 158) return null;  // every corner must be easy to see
        figs.push([P]);
      }
      return { figs, odd, attrs: figs.map((f, i) => ({ rule: f[0].n === N, fill: f[0].fill })),
        hint: 'Count the corners of every shape. Shading, size and tilt don\u2019t matter here.',
        why: L => `${othersOf(L, odd)} each have ${N} sides. ${L[odd]} has ${N2}.` };
    },
    balance(r, level) {  // as many black circles as white, except one
      const odd = r.int(0, 4), totals = level === 1 ? r.shuffle([2, 4, 6, 8]) : [0, 0, 0, 0].map(() => r.pick([4, 6, 8]));
      const ot = r.pick(level === 1 ? [3, 5] : [5, 7]), figs = [], bw = [];
      let k = 0;
      for (let i = 0; i < 5; i++) {
        const t = i === odd ? ot : totals[k++], b = i === odd ? (r.f() < 0.5 ? (t + 1) / 2 : (t - 1) / 2) : t / 2;
        const seq = r.shuffle(Array.from({ length: t }, (_, j) => j < b)), rows = Math.ceil(t / 4);
        figs.push(seq.map((black, j) => { const row = Math.floor(j / 4), inRow = Math.min(4, t - row * 4), col = j - row * 4; return { k: 'ball', black, cx: n1(60 + (col - (inRow - 1) / 2) * 22), cy: n1(60 + (row - (rows - 1) / 2) * 24) }; }));
        bw.push([b, t - b]);
      }
      return { figs, odd, attrs: bw.map(([b, w]) => ({ rule: b === w, total: b + w })),
        hint: 'Count the black circles and the white circles separately in each figure.',
        why: L => `${othersOf(L, odd)} each have as many black circles as white ones. ${L[odd]} has ${bw[odd][0]} black and ${bw[odd][1]} white.` };
    },
    inner(r, level) {  // the small black shape is a smaller copy of the big one, except in one figure
      const big = r.shuffle([3, 4, 5, 6, 8]), odd = r.int(0, 4), figs = [], inner = [];
      for (let i = 0; i < 5; i++) {
        const far = b => b !== big[i] && !(b + big[i] === 14 && b * big[i] === 48) && (level >= 3 || Math.abs(b - big[i]) >= 2);  // never a hexagon/octagon mix-up; easier tiers need 2+ sides' difference
        const n = i === odd ? r.pick(big.filter(far)) : big[i], rot = level >= 3 ? r.int(0, 359) : (big[i] === 4 ? 45 : big[i] === 6 ? 30 : big[i] === 8 ? 22.5 : 0);
        const B = { k: 'poly', n: big[i], cx: 60, cy: big[i] === 3 ? 66 : 60, r: big[i] === 3 ? 44 : 40, rot };
        const V = polyVerts(B); let ok = null;
        for (let t = 0; t < 300 && !ok; t++) {
          const I = { k: 'poly', n, cx: r.int(38, 82), cy: r.int(38, 86), r: r.int(12, 15), rot: level >= 2 ? r.int(0, 359) : (n === 4 ? 45 : n === 6 ? 30 : n === 8 ? 22.5 : 0), fill: 'black' };
          if (polyVerts(I).every(([x, y]) => inV(V, x, y) && edgeV(V, x, y) >= 3)) ok = I;
        }
        if (!ok) return null;
        figs.push([B, ok]); inner.push(n);
      }
      return { figs, odd, attrs: big.map((b, i) => ({ rule: b === inner[i] })),
        hint: 'Compare the small black shape in each figure with the big shape around it.',
        why: L => `In ${othersOf(L, odd)}, the small black shape is a smaller copy of the big one. In ${L[odd]}, a ${NAME[inner[odd]]} sits inside a ${NAME[big[odd]]}.` };
    },
    dotsides(r, level) {  // as many dots as sides, except one
      const pool = level === 1 ? [3, 4, 5, 6] : [3, 4, 5, 6, 7], ns = [0, 1, 2, 3, 4].map(() => r.pick(pool)), odd = r.int(0, 4), figs = [], ks = [];
      if (new Set(ns).size < 3) return null;
      for (let i = 0; i < 5; i++) {
        const n = ns[i], k = i === odd ? r.pick([n - 1, n + 1].filter(v => v >= 2 && v <= 8)) : n;
        const P = { k: 'poly', n, cx: 60, cy: n === 3 ? 66 : 60, r: n === 3 ? 46 : 44, rot: level >= 2 ? r.int(0, 359) : (n === 4 ? 45 : 0) };
        const dots = clusterDots(k, 60, n === 3 ? 74 : 60), V = polyVerts(P);
        if (!dots.every(d => inV(V, d.cx, d.cy) && edgeV(V, d.cx, d.cy) >= 7)) return null;
        figs.push([P].concat(dots)); ks.push(k);
      }
      return { figs, odd, attrs: ns.map((n, i) => ({ rule: ks[i] === n, sides: n, dots: ks[i] })),
        hint: 'Count two different things in each figure, then compare the two numbers.',
        why: L => `In ${othersOf(L, odd)}, the number of dots matches the number of sides. ${L[odd]} is a ${NAME[ns[odd]]} with ${ks[odd]} dots.` };
    },
    count(r, level) {  // the same number of dots in each, except one
      const K = level === 1 ? r.int(4, 6) : level === 2 ? r.int(6, 8) : r.int(8, 10), K2 = r.pick([K - 1, K + 1]), odd = r.int(0, 4), mixed = level >= 2, figs = [], blacks = [];
      for (let i = 0; i < 5; i++) {
        const k = i === odd ? K2 : K, ps = [];
        for (let t = 0; t < 2000 && ps.length < k; t++) { const x = r.int(16, 104), y = r.int(16, 104); if (ps.every(p => Math.hypot(p[0] - x, p[1] - y) >= 19)) ps.push([x, y]); }
        if (ps.length < k) return null;
        const nb = mixed ? r.int(1, k - 1) : k;
        figs.push(ps.map((p, j) => (mixed ? { k: 'ball', black: j < nb, cx: p[0], cy: p[1] } : { k: 'dot', cx: p[0], cy: p[1], r: 6 }))); blacks.push(nb);
      }
      return { figs, odd, attrs: figs.map((f, i) => ({ rule: f.length === K, black: blacks[i], white: f.length - blacks[i] })),
        hint: mixed ? 'Count everything in each figure. The colours are a distraction.' : 'Count the dots in each figure.',
        why: L => `${othersOf(L, odd)} each have ${K} ${mixed ? 'circles' : 'dots'}. ${L[odd]} has ${K2}.` };
    },
    mirror5(r, level) {  // four are the same figure turned; one is a mirror image
      const F = level >= 3 ? polyomino(r, 6, true) : polyomino(r, 5), odd = r.int(0, 4), turns = r.shuffle([0, 1, 2, 3]), figs = [];
      let t = 0;
      for (let i = 0; i < 5; i++) figs.push([{ k: 'polyo', F: i === odd ? rotK(apply(F, mirX), r.int(0, 3)) : rotK(F, turns[t++]) }]);
      return { figs, odd, attrs: figs.map((f, i) => ({ rule: i !== odd })),
        hint: 'Turn the figures around in your head. Four are the same shape, just turned; one would have to be flipped over to match.',
        why: L => `${L[odd]} is a mirror image of the others, so turning it can't make it match. ${othersOf(L, odd)} are the same figure turned around.` };
    },
    arc(r) {  // the arrows all go the same way round, except one
      const dir = r.pick([1, -1]), odd = r.int(0, 4), starts = r.shuffle([0, 72, 144, 216, 288]), lens = r.shuffle([200, 220, 240, 260, 280]), figs = [];
      for (let i = 0; i < 5; i++) figs.push([{ k: 'arc', cx: 60, cy: 60, R: 36, a0: starts[i] + r.int(-20, 20), len: lens[i], dir: i === odd ? -dir : dir, track: true }]);
      const word = d => (d > 0 ? 'clockwise' : 'counter-clockwise');
      return { figs, odd, attrs: figs.map(f => ({ rule: f[0].dir })),
        hint: 'Start at the small dot on each arrow and follow it to the arrowhead. Which way round does it go?',
        why: L => `${othersOf(L, odd)} run ${word(dir)} around their circles. ${L[odd]} runs ${word(-dir)}.` };
    },
    sym(r, level) {  // each grid has a line of symmetry, except one
      const n = level >= 4 ? 4 : 3, k = n === 3 ? 4 : 6, m = n - 1;
      const refl = [(a, b) => [a, m - b], (a, b) => [m - a, b], (a, b) => [b, a], (a, b) => [m - b, m - a]];
      const cellsOf = set => [...set].map(i => [Math.floor(i / n), i % n]);
      const symOf = set => refl.map(f => cellsOf(set).every(([a, b]) => { const [x, y] = f(a, b); return set.has(x * n + y); }));
      const rot2 = set => cellsOf(set).every(([a, b]) => set.has((m - a) * n + (m - b)));
      const rand = () => new Set(r.shuffle([...Array(n * n).keys()]).slice(0, k));
      const odd = r.int(0, 4), figs = [], seen = new Set(), info = [];
      for (let i = 0; i < 5; i++) {
        let set = null;
        for (let t = 0; t < 4000 && !set; t++) {
          const s = rand(), sy = symOf(s), key = [...s].sort((a, b) => a - b).join(',');
          if (seen.has(key)) continue;
          if (i === odd ? (!sy.some(Boolean) && !rot2(s)) : sy.some(Boolean)) { set = s; seen.add(key); info.push({ sy, rot: rot2(s) }); }
        }
        if (!set) return null;
        figs.push([{ k: 'grid', n, cells: [...set].sort((a, b) => a - b) }]);
      }
      return { figs, odd,
        attrs: figs.map((f, i) => ({ rule: i !== odd, centre: n === 3 ? f[0].cells.includes(4) : null, corners: f[0].cells.filter(c => [0, m, n * m, n * n - 1].includes(c)).length, rot: info[i].rot })),
        hint: 'Imagine folding each grid along a straight line: down the middle, across the middle, or corner to corner. Which one can\u2019t be folded so the black squares meet?',
        why: L => `${othersOf(L, odd)} each have a line of symmetry. ${L[odd]} has none: no fold makes its black squares meet.` };
    },
    pointer(r) {  // the arrow points at the dot, except in one figure where it points at the square
      const odd = r.int(0, 4), figs = [], near = [];
      for (let i = 0; i < 5; i++) {
        let fig = null;
        for (let t = 0; t < 600 && !fig; t++) {
          const a = r.f() * Math.PI * 2, ux = Math.cos(a), uy = Math.sin(a), len = r.int(30, 40);
          const x1 = r.int(22, 98), y1 = r.int(22, 98), x2 = x1 + len * ux, y2 = y1 + len * uy;
          const dt = r.int(20, 32), tx = x2 + dt * ux, ty = y2 + dt * uy;  // the thing it points at
          const b = a + (r.f() < 0.5 ? 1 : -1) * (r.int(45, 110) * Math.PI / 180), dd = r.int(26, 44), ox = x2 + dd * Math.cos(b), oy = y2 + dd * Math.sin(b);  // the other thing
          const inside = (x, y, m) => x > m && x < 120 - m && y > m && y < 120 - m;
          if (![[x1, y1], [x2, y2]].every(([x, y]) => inside(x, y, 10)) || !inside(tx, ty, 12) || !inside(ox, oy, 12) || Math.hypot(tx - ox, ty - oy) < 22) continue;
          if (Math.min(segDist([x1, y1], [x2, y2], ox, oy), segDist([x1, y1], [x2, y2], tx, ty)) < 12) continue;
          const atDot = i !== odd, D = atDot ? [tx, ty] : [ox, oy], Q = atDot ? [ox, oy] : [tx, ty];
          fig = [{ k: 'arrow', x1, y1, x2: n1(x2), y2: n1(y2) }, { k: 'dot', cx: n1(D[0]), cy: n1(D[1]), r: 6 }, { k: 'sq', cx: n1(Q[0]), cy: n1(Q[1]) }];
          near.push(Math.hypot(D[0] - x2, D[1] - y2) < Math.hypot(Q[0] - x2, Q[1] - y2));
        }
        if (!fig) return null;
        figs.push(fig);
      }
      return { figs, odd, attrs: figs.map((f, i) => ({ rule: i !== odd, dotNearer: near[i] })),
        hint: 'Follow the direction of each arrow. What does it point at?',
        why: L => `In ${othersOf(L, odd)}, the arrow points at the dot. In ${L[odd]}, it points at the square.` };
    },
    corners(r, level) {  // the corners of all the shapes add up to the same total, except in one figure
      const K = { C: 0, T: 3, S: 4, P: 5, H: 6 }, X = level >= 4 ? r.pick([12, 14]) : r.pick([10, 12]), diff = level >= 4 ? r.pick([1, -1, 2]) : r.pick([1, -1]);
      const sum = c => c.split('').reduce((a, k) => a + K[k], 0);
      const good = COMBOS.filter(c => sum(c) === X), bad = COMBOS.filter(c => sum(c) === X + diff);
      if (good.length < 4 || !bad.length) return null;
      const four = r.shuffle(good).slice(0, 4), oddC = r.pick(bad), odd = r.int(0, 4), sets = four.slice(0, odd).concat([oddC]).concat(four.slice(odd));
      const attr = c => { const a = { n: c.length, kinds: new Set(c).size }; for (const k of 'CTSPH') a[k] = c.split(k).length - 1; return a; };
      const figs = sets.map(c => { const ks = r.shuffle(c.split('')), slots = ks.length === 3 ? [[34, 36], [86, 36], [60, 88]] : ks.length === 4 ? [[34, 36], [86, 36], [34, 88], [86, 88]] : [[32, 32], [88, 32], [60, 62], [32, 92], [88, 92]];
        return ks.map((k, j) => ({ k: 'small', kind: k, cx: slots[j][0], cy: slots[j][1] })); });
      const parts = oddC.split('').filter(k => K[k]).map(k => K[k]);
      return { figs, odd, attrs: sets.map(c => Object.assign({ rule: sum(c) === X }, attr(c))),
        hint: 'Counting the shapes won\u2019t help. Try adding something up across all the shapes in each figure. A circle counts as zero.',
        why: L => `${othersOf(L, odd)} each have ${X} corners in total, counting every shape (circles have none). ${L[odd]} has ${parts.join(' + ')} = ${X + diff}.` };
    },
    arc2(r) {  // the two arrows go opposite ways round, except in one figure
      const odd = r.int(0, 4), outer = r.shuffle([1, 1, 1, -1, -1]), figs = [], same = [];
      for (let i = 0; i < 5; i++) {
        const o = outer[i], inn = i === odd ? o : -o;
        figs.push([{ k: 'arc', cx: 60, cy: 60, R: 42, a0: r.int(0, 359), len: r.int(200, 260), dir: o }, { k: 'arc', cx: 60, cy: 60, R: 22, a0: r.int(0, 359), len: r.int(200, 250), dir: inn }]);
        same.push(o === inn);
      }
      const word = d => (d > 0 ? 'clockwise' : 'counter-clockwise');
      return { figs, odd, attrs: figs.map((f, i) => ({ rule: same[i], outer: f[0].dir, inner: f[1].dir })),
        hint: 'Look at the two arrows in each figure together. Do they go the same way round, or opposite ways?',
        why: L => `In ${othersOf(L, odd)}, the two arrows go opposite ways round. In ${L[odd]}, both go ${word(figs[odd][0].dir)}.` };
    },
  };
  const COMBOS = (() => { const out = []; const rec = (pre, from, n) => { if (pre.length === n) { out.push(pre); return; } for (let i = from; i < 5; i++) rec(pre + 'CTSPH'[i], i, n); }; for (const n of [3, 4, 5]) rec('', 0, n); return out; })();
  function oddxPuzzle(r, level, fam) {
    for (let tries = 0; tries < 400; tries++) {
      const g = FAM[fam](r, level);
      if (!g || !standsOutOnlyOdd(g.attrs, g.odd)) continue;
      const opts = g.figs.map(f => tile(f.map(drawSpec).join('')));
      if (new Set(opts).size !== 5) continue;
      return { type: 'oddx', title: 'Which one doesn\u2019t belong?', prompt: 'Four of these figures follow the same rule. Which one doesn\u2019t belong?', stem: null,
        options: opts, answer: g.odd, hint: g.hint, why: g.why, meta: { fam, figs: g.figs, odd: g.odd } };
    }
    throw new Error('odd-one-out ' + fam);
  }

  // ================================================================ tests
  const SEQ_KINDS = ['arrow', 'pie', 'poly', 'dots', 'clock'];
  const MAKERS = { oddx: oddxPuzzle, dot: dotPuzzle, odd: oddPuzzle, seq: seqPuzzle, mat: matPuzzle, ana: anaPuzzle, mir: mirPuzzle, dot2: dot2Puzzle, xor: xorPuzzle, ana4: ana4Puzzle, mir4: mir4Puzzle, tri: triPuzzle };
  const levelOf = n => (n <= 7 ? 1 : n <= 14 ? 2 : n <= 20 ? 3 : 4);
  function test(n) {
    if (!(n >= 1 && n <= TESTS)) throw new Error('no test ' + n);
    const level = levelOf(n), r0 = makeRng(7919 * n + 13);
    const targets = r0.shuffle(level === 1 ? ['C', 'S', 'T', 'CS', 'CT', 'ST'] : SETS).slice(0, 4);
    const seqs = [0, 1, 2].map(i => SEQ_KINDS[(n + i * 2) % 5]);
    // 11 of the 15 puzzles are 'which one doesn't belong?'; the other four keep a mix of the other kinds
    const ODDX = {
      1: ['inside', 'inside', 'sides', 'sides', 'balance', 'balance', 'inner', 'dotsides', 'count', 'mirror5', 'sym'],
      2: ['sides', 'inner', 'inner', 'dotsides', 'dotsides', 'count', 'mirror5', 'mirror5', 'arc', 'sym', 'balance'],
      3: ['arc', 'arc', 'sym', 'sym', 'pointer', 'pointer', 'mirror5', 'mirror5', 'dotsides', 'inner', 'corners'],
      4: ['corners', 'corners', 'corners', 'arc2', 'arc2', 'sym', 'sym', 'mirror5', 'mirror5', 'pointer', 'count'],
    }[level];
    const rest = level === 4
      ? [['dot2', r0.shuffle(SETS.flatMap(a => SETS.filter(b => b !== a).map(b => [a, b])))[0]], ['seq', ['accel', 'zigzag', 'pie2'][n % 3]], ['xor'], [n % 2 ? 'tri' : 'ana4']]
      : [['dot', targets[0]], ['seq', seqs[0]], ['mat'], [n % 2 ? 'ana' : 'mir']];
    const plan = ODDX.map(f => ['oddx', f]).concat(rest);
    return plan.map(([type, arg], i) => {
      const p = MAKERS[type](makeRng(n * 1000 + i * 101 + 17), level, arg, i);
      p.id = `t${n}-${i + 1}`; p.level = level; return p;
    });
  }
  const LEVELS = ['', 'Warm-up', 'Moderate', 'Hard', 'Extreme'];
  const api = { TESTS, PER, VERSION, LEVELS, test, levelOf, _internal: { inside, memb, edgeDist, rotK, apply, mirX, mirY, fkey, TR, anaKey, SEQ, D4, T4, do4 } };
  root.IQPUZ = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
