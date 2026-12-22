// Pre-render LaTeX with the pinned local KaTeX so the site needs no math CDN.
// usage: node render_tex.js in.json out.json   (in: {key: tex}, out: {key: html} ; errors -> {key: {error}})
const katex = require(require('path').join(__dirname, 'vendor', 'katex.min.js'));  // KaTeX 0.16.9, MIT (see assets/katex/LICENSE)
const fs = require('fs');
const [inp, outp] = process.argv.slice(2);
const src = JSON.parse(fs.readFileSync(inp, 'utf8'));
const out = {};
let bad = 0;
for (const [k, tex] of Object.entries(src)) {
  try {
    out[k] = katex.renderToString(tex, { displayMode: true, throwOnError: true, strict: 'ignore', output: 'htmlAndMathml' });
  } catch (e) {
    out[k] = { error: String(e.message || e) };
    bad++;
  }
}
fs.writeFileSync(outp, JSON.stringify(out));
console.log(`katex ${katex.version}: rendered ${Object.keys(src).length - bad}, errors ${bad}`);
