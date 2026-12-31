#!/usr/bin/env python3
"""Build the Nucor Team Academy page (index.html at the repository root): BA101 and BA201 on one page.

The page reuses the BA101 engine (ba101/index.html), which already handles everything BA201's content needs,
and teaches it to hold two courses:
  * both courses' data load side by side (window.MBA101, window.MBA201); courses.js lists the courses
    and the few words that differ between them;
  * the engine switches between the courses' content and saved progress (each course keeps the browser key
    it always used, so nobody loses progress);
  * addresses carry the course (#101/chapter-3/3.2, #201/glossary); links without one stay in the course on
    screen, and older Pocket MBA links open BA201;
  * the left ribbon shows each course as a group that folds open and shut;
  * an academy home shows both courses; search covers both;
  * each course keeps its own capstone (BA201's engine is in ba201_capstone.js).

Every edit below must match the engine exactly once, so a change to ba101/index.html that breaks an edit
stops the build instead of producing a broken page.   Run:  python3 _academy/make_academy.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, '_academy')
src = open(os.path.join(ROOT, 'ba101', 'index.html'), encoding='utf-8').read()
read = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()


def rep(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, f'expected {count} match(es), found {n}: {old[:90]!r}'
    src = src.replace(old, new)


def rep_re(pat, new, flags=0):
    global src
    m = list(re.finditer(pat, src, flags))
    assert len(m) == 1, f'expected 1 match, found {len(m)}: {pat[:90]!r}'
    src = src[:m[0].start()] + (new(m[0]) if callable(new) else new) + src[m[0].end():]


def between(a, b):
    i, j = src.index(a), src.index(b)
    assert src.count(a) == 1 and src.count(b) == 1 and i < j, (a, b)
    return i, j


# ------------------------------------------------------------------ page head and header
# BA101's standalone page sends live visitors here; the academy page itself doesn't need that
rep_re(r'<script id="ba101-redirect">.*?</script>\n', '', re.S)
rep('<title>BA101 · Business Acumen · Nucor Leader Study Guide</title>',
    '<title>Nucor Team Academy · BA101, BA201 and BA-TAG study guides</title>')
rep_re(r'<meta name="claude:search" content="[^"]*">',
       '<meta name="claude:search" content="Nucor Team Academy: three interactive study guides on one page. BA101 Business Acumen '
       'teaches supervisors and managers how a Nucor division makes money; BA201 Pocket MBA covers strategy, management, '
       'marketing, law, economics, finance and IT; BA-TAG is The Aldridge Group\'s 30-day business acumen program. Each has lessons, '
       'vocabulary, quick checks, videos, a review plan and a final assessment. A fourth tab holds IQ Brain Puzzles: 20 tests of 15 visual puzzles with hints and answers.">')
rep('<a class="brand" href="#home" aria-label="Home">', '<a class="brand" href="#academy" aria-label="Academy home">')
rep('<span><b>BA101 · BUSINESS ACUMEN</b><small>Supervisor &amp; manager study guide</small></span>',
    '<span><b>NUCOR TEAM ACADEMY</b><small>BA101 · BA201 · BA-TAG · IQ puzzles</small></span>')
rep('placeholder="Search terms, topics, text…"', 'placeholder="Search all courses…"')

# ------------------------------------------------------------------ data: both courses, side by side
tags = list(re.finditer(r'<script src="data/([^"]+\.js)"></script>', src))
assert len(tags) >= 12, len(tags)
gap = src[tags[0].start():tags[-1].end()]
assert re.fullmatch(r'(?:<script src="data/[^"]+\.js"></script>\s*)+', gap), 'unexpected markup between the data scripts'
ba101_files = [m.group(1) for m in tags]
TAGD = os.path.join(ROOT, 'batag', 'data')
tag_ch = sorted((f for f in os.listdir(TAGD) if re.fullmatch(r'ch\d+\.js', f)), key=lambda f: int(f[2:-3]))
tag_files = [f for f in ['course.js', 'glossary.js'] + tag_ch + ['videos.js'] if os.path.exists(os.path.join(TAGD, f))]
assert tag_ch and 'course.js' in tag_files, 'BA-TAG data missing: run batag/_build/build.py first'
BARD = os.path.join(ROOT, 'ba101bar', 'data')
bar_files = []
if os.path.isdir(BARD):
    bar_ch = sorted((f for f in os.listdir(BARD) if re.fullmatch(r'ch\d+\.js', f)), key=lambda f: int(f[2:-3]))
    bar_files = [f for f in ['course.js', 'glossary.js'] + bar_ch + ['videos.js', 'capstone.js'] if os.path.exists(os.path.join(BARD, f))]
block = ('<!-- BA201 Pocket MBA content (data/) -->\n'
         '<script src="data/glossary.js"></script>\n'
         + ''.join(f'<script src="data/ch{n}.js"></script>' for n in range(1, 8)) + '\n'
         '<script src="data/videos.js"></script>\n<script src="data/capstone.js"></script>\n'
         '<script>window.MBA201=window.MBA;window.MBA={};</script>\n'
         '<!-- BA101 Business Acumen content (ba101/data/) -->\n'
         + ''.join(f'<script src="ba101/data/{f}"></script>' for f in ba101_files) + '\n'
         '<script>window.MBA101=window.MBA;window.MBA={};</script>\n'
         + (('<!-- BA101 Bar Mill edition, Nucor Steel–Texas (ba101bar/data/) -->\n'
             + ''.join(f'<script src="ba101bar/data/{f}"></script>' for f in bar_files) + '\n'
             '<script>window.MBABAR=window.MBA;window.MBA={};</script>\n') if bar_files else '')
         + '<!-- BA-TAG, The Aldridge Group 30-day program (batag/data/) -->\n'
         + ''.join(f'<script src="batag/data/{f}"></script>' for f in tag_files) + '\n'
         '<script>window.MBATAG=window.MBA;window.MBA={};</script>\n'
         '<!-- IQ Brain Puzzles (iq/puzzles.js): original puzzles, generated from fixed seeds -->\n'
         '<script src="iq/puzzles.js"></script>\n'
         '<script>\n' + read('courses.js') + '</script>')
src = src[:tags[0].start()] + '@@ACADEMY-DATA@@' + src[tags[-1].end():]  # filled in last, so no edit below can touch it

# ------------------------------------------------------------------ styles
rep('</style>', '@@ACADEMY-CSS@@</style>')

# ------------------------------------------------------------------ engine: course contexts
rep("const M=window.MBA||{};const CH=M.ch||{};const GL=M.glossary||[];const VIDS=M.videos||{};\n"
    "const COURSE=M.course||{chapters:[]};const CMETA={};COURSE.chapters.forEach(c=>{CMETA[c.n]=c});\n"
    "const CHN=COURSE.chapters.map(c=>c.n).filter(n=>CH[n]);\n",
    "/* ---------- courses: one page holds both; the engine switches between their content and saved progress ---------- */\n"
    "const COURSES=window.ACADEMY_COURSES||{},CIDS=(window.ACADEMY_ORDER||Object.keys(COURSES)).filter(id=>COURSES[id]);\n"
    "let CUR=null,CFG=null,M,CH,GL,VIDS,COURSE,CMETA,CHN,LASTN,S,KEY,idxCache,POP,QB,QI,flashPool,flashI=0,sidx=null;\n")
rep("const LASTN=Math.max(...COURSE.chapters.map(c=>c.n));\n", "")
rep("let S={theme:null,done:{},ans:{},last:null,allOcc:false,hl:true,deep:false};\n"
    "const KEY='nucor-ba101-v1';\n"
    "try{const r=localStorage.getItem(KEY);if(r)S=Object.assign(S,JSON.parse(r))}catch(e){}\n"
    "const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}};\n",
    "// each course saves its own progress under the key it always used (see courses.js)\n"
    "const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}};\n"
    "// academy-wide settings: the theme, and which course groups are open in the left ribbon\n"
    "const AKEY='nucor-academy-v1';let A={theme:null,open:{}};\n"
    "try{const r=localStorage.getItem(AKEY);if(r)A=Object.assign(A,JSON.parse(r))}catch(e){}\n"
    "if(!A.theme)for(const k of ['nucor-pocket-mba-v1','nucor-ba101-v1','nucor-ba-tag-v1']){try{const t=JSON.parse(localStorage.getItem(k)||'{}').theme;if(t){A.theme=t;break}}catch(e){}}\n"
    "const saveA=()=>{try{localStorage.setItem(AKEY,JSON.stringify(A))}catch(e){}};\n")
rep("let t=S.theme||(", "let t=A.theme||(")
rep("S.theme=cur==='dark'?'light':'dark';save();applyTheme()", "A.theme=cur==='dark'?'light':'dark';saveA();applyTheme()")
rep("const idxCache={};\n", "")
rep("const POP={};\n", "")
rep("const QB=[],QI={};\n"
    "CHN.forEach(n=>CH[n].sections.forEach(s=>{\n"
    "  s.check.forEach((q,i)=>QB.push(ckItem(n,s,q,i)));\n"
    "  s.quizzes.forEach(qq=>qq.questions.forEach(q=>QB.push(bqItem(n,s,qq,q))));\n"
    "}));\n"
    "QB.forEach(it=>{QI[it.key]=it});\n",
    "const CTX={};\n"
    "function initCourse(id){\n"
    "  const cfg=COURSES[id],m=cfg.data||{},c={id,cfg,M:m,CH:m.ch||{},GL:m.glossary||[],VIDS:m.videos||{}};\n"
    "  c.COURSE=m.course||cfg.course||{chapters:[]};c.CMETA={};c.COURSE.chapters.forEach(x=>{c.CMETA[x.n]=x});\n"
    "  c.CHN=c.COURSE.chapters.map(x=>x.n).filter(n=>c.CH[n]);c.LASTN=Math.max(...c.COURSE.chapters.map(x=>x.n));\n"
    "  c.KEY=cfg.store;c.S={theme:null,done:{},ans:{},last:null,allOcc:false,hl:true,deep:false};\n"
    "  try{const r=localStorage.getItem(c.KEY);if(r)c.S=Object.assign(c.S,JSON.parse(r))}catch(e){}\n"
    "  c.idxCache={};c.POP={};c.QB=[];c.QI={};\n"
    "  c.CHN.forEach(n=>c.CH[n].sections.forEach(s=>{\n"
    "    (s.check||[]).forEach((q,i)=>c.QB.push(ckItem(n,s,q,i)));\n"
    "    (s.quizzes||[]).forEach(qq=>qq.questions.forEach(q=>c.QB.push(bqItem(n,s,qq,q))));\n"
    "  }));\n"
    "  c.QB.forEach(it=>{c.QI[it.key]=it});\n"
    "  c.flashPool=c.GL.filter(g=>g.def.length<260);c.flashI=Math.floor(Math.random()*c.flashPool.length);c.sidx=null;c.glFilter='';\n"
    "  return c;\n"
    "}\n"
    "function useCourse(id){\n"
    "  if(CUR===id||!COURSES[id])return;\n"
    "  if(CUR){const o=CTX[CUR];o.flashI=flashI;o.sidx=sidx;o.glFilter=glFilter}\n"
    "  const c=CTX[id]||(CTX[id]=initCourse(id));\n"
    "  CUR=id;CFG=c.cfg;M=c.M;CH=c.CH;GL=c.GL;VIDS=c.VIDS;COURSE=c.COURSE;CMETA=c.CMETA;CHN=c.CHN;LASTN=c.LASTN;\n"
    "  S=c.S;KEY=c.KEY;idxCache=c.idxCache;POP=c.POP;QB=c.QB;QI=c.QI;flashPool=c.flashPool;flashI=c.flashI;sidx=c.sidx;glFilter=c.glFilter;\n"
    "}\n"
    "// leave every course (the academy home): keep the course's place, select none\n"
    "function leaveCourse(){if(CUR){const o=CTX[CUR];o.flashI=flashI;o.sidx=sidx;o.glFilter=glFilter;CUR=null;CFG=null}}\n"
    "// run something against another course's content, then switch back (to no course, on the academy home)\n"
    "function withCourse(id,fn){const prev=CUR;useCourse(id);try{return fn()}finally{if(prev!==id){if(prev)useCourse(prev);else leaveCourse()}}}\n")

# ------------------------------------------------------------------ left ribbon: one folding group per course
m = re.search(r"function renderSide\(\)\{\n.*?\n\}\n", src, re.S)
assert m and src.count('function renderSide(){') == 1
side = m.group(0)
nav = side.replace('function renderSide(){\n', "function courseNav(here){ // one course's ribbon group: highlights only for the course on screen\n"
                                                  "  const rt=here?route:'',cc=here?curCh:null;\n", 1)
for page in ('home', 'review', 'final', 'capstone', 'glossary', 'videos'):
    assert nav.count(f"route==='{page}'") == 1, page
    nav = nav.replace(f"route==='{page}'", f"rt==='{page}'")
assert nav.count('open=curCh===n') == 1
nav = nav.replace('open=curCh===n', 'open=cc===n')
cap_nav = re.search(r"  h\+='<h5>Apply it</h5>'\+\(CAP\?.*?\);\n", nav)
assert cap_nav, 'capstone nav line'
nav = nav.replace(cap_nav.group(0), "  if(CAPM())h+='<h5>Apply it</h5><a class=\"nav-a'+(rt==='capstone'?' on':'')+'\" href=\"#capstone\"><span class=\"n\">🏁</span>'+esc(CAPM().nav)+'</a>';\n")
assert nav.count("  $('#side').innerHTML=h;\n") == 1
nav = nav.replace("  $('#side').innerHTML=h;\n", "  return h;\n")
side_new = nav + (
    "function coursePct(){const t=CHN.reduce((a,n)=>a+lessons(n).length,0),d=CHN.reduce((a,n)=>a+chProgress(n).d,0);return t?Math.round(100*d/t):0}\n"
    "// links inside a course group carry that course\n"
    "const hrefIn=(html,id)=>html.replace(/href=\"#(?![a-z0-9]{3}\\/)([^\"]+)\"/g,(m,p)=>'href=\"#'+id+'/'+p+'\"');\n"
    "function renderSide(){\n"
    "  let h='<a class=\"nav-a'+(route==='academy'?' on':'')+'\" href=\"#academy\"><span class=\"n\" style=\"background:var(--accent);color:var(--accent-ink)\">⌂</span>Academy home</a>';\n"
    "  CIDS.forEach(id=>{\n"
    "    const cfg=COURSES[id],open=!!A.open[id],here=CUR===id&&route!=='academy';\n"
    "    const r=withCourse(id,()=>({p:coursePct(),nav:open?courseNav(here):''}));\n"
    "    const head='<span class=\"code\">'+esc(cfg.code)+'</span><span class=\"nm\">'+esc(cfg.short||cfg.name)+'</span><span class=\"pg\">'+r.p+'%</span><span class=\"chev\" aria-hidden=\"true\">▾</span>';\n"
    "    // the course you're in: its heading minimizes or shows its list. Any other course: its heading takes you there\n"
    "    h+='<div class=\"crs'+(here?' here':'')+'\">'+(here\n"
    "      ?'<button type=\"button\" class=\"crs-h'+(open?'':' shut')+'\" data-crs=\"'+id+'\" aria-expanded=\"'+open+'\" aria-controls=\"crs-'+id+'\" title=\"'+(open?'Minimize ':'Show ')+esc(cfg.code)+'\">'+head+'</button>'\n"
    "      :'<a class=\"crs-h'+(open?'':' shut')+'\" href=\"#'+id+'/home\" title=\"Go to '+esc(cfg.code+' · '+cfg.name)+'\">'+head+'</a>')\n"
    "      +'<div class=\"crs-b\" id=\"crs-'+id+'\"'+(open?'':' hidden')+'>'+hrefIn(r.nav,id)+'</div></div>';\n"
    "  });\n"
    "  $('#side').innerHTML=h;\n"
    "  // keep where you are in view in the ribbon\n"
    "  const sd=$('#side'),el=sd.querySelector('.crs.here .nav-a.on')||sd.querySelector('.crs.here');\n"
    "  if(el){const r=el.getBoundingClientRect(),b=sd.getBoundingClientRect();if(r.top<b.top||r.bottom>b.bottom)sd.scrollTop+=r.top-b.top-80}\n"
    "}\n")
src = src.replace(side, side_new)
rep("$('#side').addEventListener('click',e=>{\n  const tg=e.target.closest('[data-tog]');",
    "$('#side').addEventListener('click',e=>{\n"
    "  const cb=e.target.closest('[data-crs]');\n"
    "  if(cb){const id=cb.dataset.crs;A.open[id]=!A.open[id];saveA();renderSide();const nb=$('#side [data-crs=\"'+id+'\"]');if(nb)nb.focus();return}\n"
    "  const tg=e.target.closest('[data-tog]');")
rep("history.replaceState(null,'','#chapter-'+top.dataset.top)", "history.replaceState(null,'',secHash(+top.dataset.top))")

# ------------------------------------------------------------------ addresses carry the course
rep("const secHash=(n,id)=>'#chapter-'+n+(id&&!String(id).endsWith('.0')?'/'+id:'');",
    "const secHash=(n,id)=>'#'+CUR+'/chapter-'+n+(id&&!String(id).endsWith('.0')?'/'+id:'');\n"
    "const H=p=>'#'+CUR+'/'+p; // a page of the course on screen")
rep("let route='home',glFilter='';\nfunction go(){\n  const h=(location.hash||'#home').slice(1);\n  hidePop(true);\n",
    "let route='home',glFilter='';\n"
    "// #101/chapter-3/3.2 or #201/glossary. A link without a course belongs to the course on screen,\n"
    "// and older Pocket MBA links (from before BA101 joined the page) open BA201.\n"
    "function parseHash(){\n"
    "  const h=(location.hash||'').replace(/^#/,''),m=h.match(/^([a-z0-9]{3})(?:\\/(.*))?$/);\n"
    "  if(m&&COURSES[m[1]])return {c:m[1],r:m[2]||'home'};\n"
    "  if(!h||h==='academy')return {c:null,r:'academy'};\n"
    "  return {c:CUR||'201',r:h};\n"
    "}\n"
    "function go(){\n"
    "  const p=parseHash();\n"
    "  hidePop(true);\n"
    "  if(!p.c){leaveCourse();route='academy';curCh=null;document.title='Nucor Team Academy · BA101, BA201 and BA-TAG study guides';renderAcademy();renderSide();\n"
    "    document.body.classList.remove('nav-open');window.scrollTo(0,0);return}\n"
    "  const want='#'+p.c+'/'+p.r;\n"
    "  if(location.hash!==want&&history.replaceState)history.replaceState(null,'',want);\n"
    "  // entering a course shows its list in the ribbon and folds the other; inside a course, a minimized list stays minimized\n"
    "  if(p.c!==CUR){useCourse(p.c);curCh=null;CIDS.forEach(id=>{A.open[id]=id===p.c});saveA()}\n"
    "  document.title=CFG.code+' · '+CFG.name+' · Nucor Team Academy';\n"
    "  const h=p.r;\n")
rep("  else{route='home';curCh=null;renderHome()}\n  renderSide();document.body.classList.remove('nav-open');",
    "  else{route='home';curCh=null;renderHome()}\n  edBar(p.r);\n  renderSide();document.body.classList.remove('nav-open');")
rep("else if(h==='capstone'&&CAP){route='capstone';curCh=null;renderCapstone()}",
    "else if(h==='capstone'&&CAPM()){route='capstone';curCh=null;CAPM().render()}")
rep("if(location.hash!=='#final'&&history.replaceState)history.replaceState(null,'','#final');",
    "if(location.hash!==H('final')&&history.replaceState)history.replaceState(null,'',H('final'));")
rep("if(location.hash==='#final/last')go();else location.hash='#final/last';",
    "if(location.hash===H('final/last'))go();else location.hash=H('final/last');")

# ------------------------------------------------------------------ course home
rep("const flashPool=GL.filter(g=>g.def.length<260);\nlet flashI=Math.floor(Math.random()*flashPool.length);\n", "")
rep("(last?'▶ Continue: '+esc(last.id)+' '+esc(last.title):'▶ Start here')",
    "(last?'▶ Continue: '+esc(last.id)+' '+esc(last.title):'▶ '+esc(CFG.text.start||'Start here'))")
rep_re(r"  h\+='<h2 style=\"margin-top:32px\">Capstone</h2><div class=\"grid g2\">'\+\(CAP\?capCard\(\):.*?\n",
       "  if(CAPM())h+='<h2 style=\"margin-top:32px\">Capstone</h2><div class=\"grid g2\">'+CAPM().card()+'</div>';\n")
rep_re(r"  if\(COURSE\.next\)\{.*?\n",
       "  {const oth=CIDS.filter(id=>id!==CUR);if(oth.length)h+='<h2 style=\"margin-top:32px\">Also in the academy</h2><div class=\"grid g2\">'+oth.map(id=>{const o=COURSES[id];return "
       "'<a class=\"card capcard\" href=\"#'+id+'/home\"><div class=\"eyebrow\">'+esc(o.code+' · '+o.tag)+'</div><h3>'+o.icon+' '+esc(o.name)+'</h3>"
       "<div class=\"muted\">'+esc(o.blurb)+'</div><span class=\"btn sm\">Open '+esc(o.code)+' →</span></a>'}).join('')+'</div>'}\n")
rep_re(r"  (h\+='<h2 style=\"margin-top:32px\">Go deeper mode</h2>.*?)\n",
       lambda mm: "  if(CHN.some(n=>deepLessons(n).length))" + mm.group(1) + "\n")
rep("  $('#deephome').onclick=()=>{S.deep=!S.deep;save();renderHome();renderSide()};",
    "  const dh=$('#deephome');if(dh)dh.onclick=()=>{S.deep=!S.deep;save();renderHome();renderSide()};")
rep_re(r"\[\['1 · Set the stage'.*?'\]\]\.map\(x=>", "CFG.text.howto.map(x=>")

# ------------------------------------------------------------------ words that differ by course
rep("'<span class=\"beyond\">goes beyond our training</span>'", "'<span class=\"beyond\">'+esc(CFG.text.beyond)+'</span>'")
rep("(v.beyond?' · goes beyond our training':'')", "(v.beyond?' · '+esc(CFG.text.beyond):'')")
rep("'Answer the quick checks as you read. Anything you miss lands here with the right answer and the lesson to re-read.'",
    "esc(CFG.text.reviewHint)")
rep("'<a class=\"btn\" href=\"#chapter-'+CHN[0]+'\">Start here →</a>'",
    "'<a class=\"btn\" href=\"#chapter-'+CHN[0]+'\">'+esc(CFG.text.start||'Start here')+' →</a>'")
rep("<li>Questions come from the lessons’ quick checks, mixed across every chapter. Go deeper questions are included only while go deeper mode is on.</li>",
    "<li>'+esc(CFG.text.finSrc)+'</li>")

# ------------------------------------------------------------------ BA101 Bar Mill edition: its try-it tools and the edition switch
EDBAR_JS = (
    "/* BA101 comes in two editions. Show which one you're studying, with a switch to the same page in the other. */\n"
    "const EDS={'101':{lab:'Sheet Mill',sub:'Decatur'},'bar':{lab:'Bar Mill',sub:'Nucor Steel–Texas'}};\n"
    "function edBar(r){\n"
    "  if(!EDS[CUR]||!COURSES['101']||!COURSES['bar'])return;\n"
    "  const other=CUR==='101'?'bar':'101';let tr=r||'home';\n"
    "  const m=tr.match(/^chapter-(\\d)(?:\\/(\\d+\\.\\d+))?$/);\n"
    "  if(m){const och=((COURSES[other].data||{}).ch||{})[m[1]];if(!och)tr='home';else if(m[2]&&!och.sections.some(x=>x.id===m[2]))tr='chapter-'+m[1]}\n"
    "  if(tr==='capstone'&&!(COURSES[other].data||{}).capstone)tr='home';\n"
    "  const b=id=>{const e=EDS[id];return id===CUR?'<span class=\"edbtn on\" aria-current=\"true\">'+e.lab+' <small>'+e.sub+'</small></span>':'<a class=\"edbtn\" href=\"#'+id+'/'+tr+'\">'+e.lab+' <small>'+e.sub+'</small></a>'};\n"
    "  $('#main').insertAdjacentHTML('afterbegin','<div class=\"edbar\" role=\"navigation\" aria-label=\"BA101 edition\"><span class=\"edlbl\">You’re studying BA101:</span>'+b('101')+b('bar')+'</div>');\n"
    "}\n")
rep('function mountTools(root){', read('bartools.js') + '\n' + EDBAR_JS + 'function mountTools(root){')

# ------------------------------------------------------------------ academy home
rep("function renderHome(){",
    "/* ---------- academy home: both courses ---------- */\n"
    "function renderAcademy(){\n"
    "  let h='<div class=\"hero\"><div class=\"eyebrow\">Nucor team edition</div><h1>Nucor Team Academy</h1><p>Three study guides on one page. "
    "Start with BA101 to learn how a Nucor division makes money, in the Sheet Mill or the Bar Mill edition; go wider with BA201, the Pocket MBA; or take BA-TAG one day at a time. "
    "Each course has its own lessons, quick checks, review plan and final assessment.</p></div>';\n"
    "  h+='<div class=\"grid acgrid\">'+CIDS.map(id=>withCourse(id,()=>{\n"
    "    const q=qStats(),t=CHN.reduce((a,n)=>a+lessons(n).length,0),d=CHN.reduce((a,n)=>a+chProgress(n).d,0),pc=t?Math.round(100*d/t):0,last=S.last&&CH[S.last.n]?S.last:null;\n"
    "    return '<div class=\"card acard\"><div class=\"eyebrow\">'+esc(CFG.code+' · '+CFG.tag)+'</div><h2>'+CFG.icon+' '+esc(CFG.name)+'</h2><p class=\"muted\">'+esc(CFG.blurb)+'</p>'\n"
    "      +'<div class=\"bar\"><i style=\"width:'+pc+'%\"></i></div><div class=\"muted acstat\">'+pc+'% complete · '+d+' of '+t+' lessons · '+q.ans+' of '+q.tot+' checks answered</div>'\n"
    "      +'<div class=\"capactions\"><a class=\"btn\" href=\"'+(last?secHash(last.n,last.id):'#'+id+'/chapter-'+CHN[0])+'\">'+(last?'▶ Continue: '+esc(last.id)+' '+esc(last.title):'▶ '+esc(CFG.text.start||'Start here'))+'</a>'\n"
    "      +'<a class=\"btn ghost\" href=\"#'+id+'/home\">Course dashboard</a></div></div>';\n"
    "  })).join('')+'</div>';\n"
    "  h+='<h2 style=\"margin-top:32px\">How the academy works</h2><div class=\"grid g2\">'+[['1 · Pick a course','Click a course in the left ribbon to go to it. Click the course you’re in to minimize its list, or to show it again.'],"
    "['2 · The same tools in every course','Takeaways, highlighted vocabulary, quick checks and videos in every lesson, plus a review plan and a final assessment. BA101 and BA201 each end with a capstone.'],"
    "['3 · Progress is kept per course','Each course remembers your lessons and answers in this browser. Nothing is sent anywhere.'],"
    "['4 · Share a lesson','Use 🔗 Copy link at the top of any lesson. The link opens that lesson in the right course.']]"
    ".map(x=>'<div class=\"card\"><h3>'+x[0]+'</h3><div class=\"muted\">'+x[1]+'</div></div>').join('')+'</div>';\n"
    "  h+='<footer>BA101 is built from Nucor’s internal Business Acumen training: the Sheet Mill edition from Nucor Steel Decatur’s classes, the Bar Mill edition from Nucor Steel–Texas’s. BA201 is built from the Pocket MBA. BA-TAG is built from The Aldridge Group’s Business Acumen 30-Day Program. Your progress is saved in this browser only.</footer>';\n"
    "  $('#main').innerHTML=h;\n"
    "}\n"
    "function renderHome(){")

# ------------------------------------------------------------------ search: both courses
i, j = between('/* ---------- search ---------- */\n', '/* ---------- try-it tools ---------- */')
old_search = src[i:j]
assert "let sidx=null;\n" in old_search and "function buildSearch(){" in old_search
bs = re.search(r"function buildSearch\(\)\{\n.*?\n\}\n", old_search, re.S).group(0)
src = src[:i] + ("/* ---------- search: both courses ---------- */\n" + bs +
    "$('#q').addEventListener('input',e=>{\n"
    "  const q=e.target.value.trim().toLowerCase(),box=$('#sres');\n"
    "  if(q.length<2){box.classList.remove('on');return}\n"
    "  const first=route!=='academy'&&CUR?CUR:CIDS[0],order=[first].concat(CIDS.filter(id=>id!==first));\n"
    "  let h='';\n"
    "  order.forEach(id=>withCourse(id,()=>{\n"
    "    if(!sidx)buildSearch();\n"
    "    const gl=GL.filter(g=>g.term.toLowerCase().includes(q)).slice(0,4),ss=[];\n"
    "    sidx.forEach(s=>{const i=s.txt.toLowerCase().indexOf(q);const t=s.title.toLowerCase().includes(q);if(i>=0||t)ss.push({s,i,t})});\n"
    "    ss.sort((a,b)=>b.t-a.t);\n"
    "    if(!gl.length&&!ss.length)return;\n"
    "    h+='<h6>'+esc(CFG.code+' · '+CFG.name)+'</h6>';\n"
    "    h+=gl.map(g=>'<a href=\"#'+id+'/glossary\" data-gq=\"'+esc(g.term)+'\" data-gc=\"'+id+'\"><b>'+esc(g.term)+'</b><em>Glossary · '+esc(g.def.slice(0,100))+'…</em></a>').join('');\n"
    "    h+=ss.slice(0,6).map(o=>{const s=o.s;let sn='';if(o.i>=0){const a=Math.max(0,o.i-50);sn='…'+esc(s.txt.slice(a,o.i))+'<mark>'+esc(s.txt.slice(o.i,o.i+q.length))+'</mark>'+esc(s.txt.slice(o.i+q.length,o.i+q.length+70))+'…'}"
    "return '<a href=\"'+secHash(s.n,s.id)+'\" data-go=\"'+id+'|'+s.n+'|'+s.id+'\"><b>'+s.id+' '+esc(s.title)+'</b><em>'+sn+'</em></a>'}).join('');\n"
    "  }));\n"
    "  box.innerHTML=h||'<h6>No matches</h6>';box.classList.add('on');\n"
    "});\n"
    "$('#sres').addEventListener('click',e=>{\n"
    "  const a=e.target.closest('a');if(!a)return;\n"
    "  $('#sres').classList.remove('on');\n"
    "  if(a.dataset.gq){const id=a.dataset.gc;if(id===CUR)glFilter=a.dataset.gq;else (CTX[id]||(CTX[id]=initCourse(id))).glFilter=a.dataset.gq;\n"
    "    if(location.hash==='#'+id+'/glossary'){e.preventDefault();renderGlossary()}}\n"
    "  if(a.dataset.go){const [id,n,sid]=a.dataset.go.split('|');if(id===CUR&&onCh(n)){e.preventDefault();goSec(+n,sid)}}\n"
    "});\n") + src[j:]

# ------------------------------------------------------------------ capstones: one engine per course
i, j = between('/* ---------- capstone ---------- */\n', '/* ---------- review plan & final assessment ---------- */')
cap101 = src[i + len('/* ---------- capstone ---------- */\n'):j]
first = 'const CAP=MBA.capstone||null;\n'
assert cap101.startswith(first)
cap101 = cap101[len(first):]
cap201 = read('ba201_capstone.js')
src = src[:i] + ("/* ---------- capstones: each course has its own case and engine ---------- */\n"
    "const CAPMODS={};\n"
    "CAPMODS['101']=(function(){\n"
    "const CAP=(COURSES['101']&&COURSES['101'].data.capstone)||null;if(!CAP)return null;\n" + cap101 +
    "return {render:renderCapstone,card:capCard,nav:CAP.navTitle||'Capstone'};\n"
    "})();\n"
    "CAPMODS['201']=(function(){\n"
    "const CAP=(COURSES['201']&&COURSES['201'].data.capstone)||null;if(!CAP)return null;\n" + cap201 +
    "return {render:renderCapstone,card:capCard,nav:(COURSES['201'].text&&COURSES['201'].text.capNav)||'Capstone'};\n"
    "})();\n"
    "CAPMODS['bar']=(function(){\n"
    "const CAP=(COURSES['bar']&&COURSES['bar'].data.capstone)||null;if(!CAP)return null;\n" + read('capbar.js') +
    "return {render:renderCapstone,card:capCard,nav:CAP.navTitle||'Capstone'};\n"
    "})();\n"
    "const CAPM=()=>CAPMODS[CUR]||null;\n" + read('iq.js') + "let iqRoute='home';\n") + src[j:]

# ------------------------------------------------------------------ sanity: nothing outside the capstone wrappers still uses the old globals
outside = re.sub(r"CAPMODS\['[a-z0-9]{3}'\]=\(function\(\)\{.*?\n\}\)\(\);\n", '', src, flags=re.S)
for bad in (r'\bCAP\b', r'\bcapCard\(', r'\brenderCapstone\(', r'window\.MBA\b(?!\d)', r'COURSE\.next'):
    hits = [mm.start() for mm in re.finditer(bad, outside)]
    hits = [h for h in hits if 'window.MBA={}' not in outside[max(0, h - 30):h + 30]]  # the lines that hand each course its data
    assert not hits, f'{bad} still used outside the capstone wrappers: {outside[hits[0]-60:hits[0]+60]!r}'

# ------------------------------------------------------------------ IQ Brain Puzzles: a fourth tab in the ribbon (not a course)
rep("  if(!h||h==='academy')return {c:null,r:'academy'};\n",
    "  if(/^iq(\\/|$)/.test(h))return {c:'iq',r:h.slice(3)||'home'};\n  if(!h||h==='academy')return {c:null,r:'academy'};\n")
rep("return}\n  const want='#'+p.c+'/'+p.r;\n",
    "return}\n"
    "  if(p.c==='iq'){leaveCourse();route='iq';curCh=null;iqRoute=p.r;\n"
    "    if(!A.open.iq){CIDS.forEach(id=>{A.open[id]=false});A.open.iq=true;saveA()}\n"
    "    document.title='IQ Brain Puzzles · Nucor Team Academy';\n"
    "    if(IQ)IQ.render(p.r);else $('#main').innerHTML='<div class=\"card\"><h2>IQ Brain Puzzles</h2><p class=\"muted\">The puzzles didn\\'t load. Refresh the page to try again.</p></div>';\n"
    "    renderSide();document.body.classList.remove('nav-open');window.scrollTo(0,0);return}\n"
    "  const want='#'+p.c+'/'+p.r;\n")
rep("CIDS.forEach(id=>{A.open[id]=id===p.c});saveA()}", "CIDS.forEach(id=>{A.open[id]=id===p.c});A.open.iq=false;saveA()}")
rep("  });\n  $('#side').innerHTML=h;\n",
    "  });\n"
    "  // the fourth tab: IQ Brain Puzzles\n"
    "  if(IQ){const open=!!A.open.iq,here=route==='iq';\n"
    "    const head='<span class=\"code\">IQ</span><span class=\"nm\">Brain Puzzles</span><span class=\"pg\">'+IQ.pct()+'%</span><span class=\"chev\" aria-hidden=\"true\">▾</span>';\n"
    "    h+='<div class=\"crs'+(here?' here':'')+'\">'+(here\n"
    "      ?'<button type=\"button\" class=\"crs-h'+(open?'':' shut')+'\" data-crs=\"iq\" aria-expanded=\"'+open+'\" aria-controls=\"crs-iq\" title=\"'+(open?'Minimize':'Show')+' IQ Brain Puzzles\">'+head+'</button>'\n"
    "      :'<a class=\"crs-h'+(open?'':' shut')+'\" href=\"#iq/home\" title=\"Go to IQ Brain Puzzles\">'+head+'</a>')\n"
    "      +'<div class=\"crs-b\" id=\"crs-iq\"'+(open?'':' hidden')+'>'+IQ.nav(here?iqRoute:'')+'</div></div>'}\n"
    "  $('#side').innerHTML=h;\n")
rep("})).join('')+'</div>';", "})).join('')+(IQ?IQ.card():'')+'</div>';")
rep("Each course has its own lessons, quick checks, review plan and final assessment.</p></div>';",
    "Each course has its own lessons, quick checks, review plan and final assessment. For a break, try the IQ Brain Puzzles.</p></div>';")
rep("BA-TAG is built from The Aldridge Group’s Business Acumen 30-Day Program. Your progress is saved in this browser only.</footer>';",
    "BA-TAG is built from The Aldridge Group’s Business Acumen 30-Day Program. The IQ Brain Puzzles are original puzzles made for this page. Your progress is saved in this browser only.</footer>';")

rep('@@ACADEMY-DATA@@', block)
rep('@@ACADEMY-CSS@@', read('ba201_capstone.css') + read('academy.css') + read('iq.css'))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(src)
print(f'academy page written: index.html ({len(src) // 1024} KB, {src.count(chr(10))} lines); BA101 data files: {len(ba101_files)}')
