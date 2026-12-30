/* ---------- IQ Brain Puzzles: the academy's fourth tab (not a course). Puzzles come from iq/puzzles.js ---------- */
const IQ=(function(){
  const P=window.IQPUZ;if(!P)return null;
  const KEY='nucor-iq-v1',L='ABCDE',N=P.TESTS,PER=P.PER;
  let st={tests:{},cur:null};
  try{const r=localStorage.getItem(KEY);if(r)st=Object.assign(st,JSON.parse(r))}catch(e){}
  const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
  // when the puzzles change (P.VERSION), old answer keys no longer match: keep each old score, marked old, until the test is retaken
  if(st.v!==P.VERSION){Object.values(st.tests).forEach(t=>{delete t.review;t.old=true});st.cur=null;st.v=P.VERSION;save()}
  const rec=n=>{const t=st.tests[n];return t&&!t.old?t:null},oldRec=n=>{const t=st.tests[n];return t&&t.old?t:null};
  const cache={},test=n=>cache[n]||(cache[n]=P.test(n));
  const shuffle=a=>{const x=a.slice();for(let i=x.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[x[i],x[j]]=[x[j],x[i]]}return x};
  const levelName=n=>P.LEVELS[P.levelOf(n)];
  const TIERS=[1,2,3,4].map(l=>({l,name:P.LEVELS[l],tests:[...Array(N).keys()].map(i=>i+1).filter(n=>P.levelOf(n)===l)})).filter(t=>t.tests.length);
  const span=t=>t.tests[0]+(t.tests.length>1?'–'+t.tests[t.tests.length-1]:'');
  const TIER_NOTE={1:'Gentle puzzles to learn each kind.',2:'Tilted shapes, closer counts, arrows that turn and grids with two changing rules.',
    3:'Hidden symmetry, arrows aimed at the wrong target, corner totals and the trickiest grid rules.',
    4:'For puzzle lovers: corner totals, two arrows turning at once, 4×4 symmetry, two dots at once, lines that cancel out and triangle counting. Expect to use the hints.'};
  const taken=()=>Object.values(st.tests).filter(t=>!t.old).length;
  const pct=()=>Math.round(100*taken()/N);
  const mmss=s=>Math.floor(s/60)+':'+String(Math.round(s)%60).padStart(2,'0');
  const note=s=>s===PER?'Perfect score!':s>=12?'Excellent work.':s>=9?'Good work.':s>=6?'Solid start: try the hints on the ones you missed.':'Keep practicing: the hints and the answer key below will help.';
  function start(n){const order=shuffle([...Array(PER).keys()]),ps=test(n);st.cur={test:n,order,perms:order.map(o=>shuffle([...Array(ps[o].options.length).keys()])),ans:{},hints:{},i:0,start:Date.now()};save()}
  // true when a saved attempt's choice shuffles still fit the puzzles (a safety net if the puzzles change without a version bump)
  const fits=(n,a)=>!!a&&Array.isArray(a.perms)&&a.perms.length===PER&&a.perms.every((p,k)=>p.length===test(n)[a.order[k]].options.length);
  function pickRandom(){
    const open=[...Array(N).keys()].map(i=>i+1).filter(n=>!rec(n));
    const last=Object.entries(st.tests).sort((a,b)=>b[1].when-a[1].when).map(e=>+e[0])[0];
    const pool=open.length?open:[...Array(N).keys()].map(i=>i+1).filter(n=>n!==last);
    return pool[Math.floor(Math.random()*pool.length)];
  }
  // one option tile; `mark` adds the answer-key colours
  const opt=(svg,k,sel,mark,locked)=>'<button type="button" class="iqopt'+(sel?' sel':'')+(mark?' '+mark:'')+(locked?' locked':'')+'" data-k="'+k+'" aria-pressed="'+(!!sel)+'"'+(locked?' aria-disabled="true"':'')+' aria-label="Option '+L[k]+(mark==='right'?', the right answer':mark==='wrong'?', your answer, wrong':'')+'">'+svg+'<b>'+L[k]+(mark==='right'?' ✓':mark==='wrong'?' ✗':'')+'</b></button>';
  const stem=q=>q.stem?'<div class="iqstem iqstem-'+q.type+'">'+q.stem+'</div>':'';

  /* ---------- the ribbon list, the home card ---------- */
  function nav(rt){
    rt=rt||'';
    let h='<a class="nav-a'+(rt==='home'?' on':'')+'" href="#iq/home"><span class="n">🧩</span>All tests</a>'
      +'<a class="nav-a" href="#iq/random"><span class="n">🎲</span>Random test</a>';
    if(st.cur)h+='<a class="nav-a'+(rt==='test/'+st.cur.test?' on':'')+'" href="#iq/test/'+st.cur.test+'"><span class="n">▶</span>Resume Test '+st.cur.test+'</a>';
    h+='<h5>Tests</h5>';
    TIERS.forEach(tr=>{
      h+='<div class="iqtier iqt'+tr.l+'"><span>'+tr.name+'</span><small>'+span(tr)+'</small></div><div class="iqnav">';
      tr.tests.forEach(n=>{const t=rec(n),on=rt==='test/'+n||rt==='results/'+n;
        h+='<a href="#iq/'+(t?'results/':'test/')+n+'" class="'+(t?'done':'')+(on?' on':'')+'" title="Test '+n+' · '+tr.name+(t?' · best '+t.best+'/'+PER:'')+'">'+n+'</a>'});
      h+='</div>';
    });
    return h;
  }
  function card(){
    const t=taken(),bests=Object.values(st.tests).filter(x=>!x.old).map(x=>x.best),avg=bests.length?Math.round(100*bests.reduce((a,b)=>a+b,0)/(bests.length*PER)):0;
    return '<div class="card acard"><div class="eyebrow">IQ · Brain puzzles</div><h2>🧩 IQ Brain Puzzles</h2>'
      +'<p class="muted">'+N+' tests of 15 visual puzzles, from warm-up to extreme. Mostly “Which one doesn’t belong?”, plus dots in shapes, what comes next, grids, analogies and mirror images. A hint on every puzzle, and you see right away whether you got each one right.</p>'
      +'<div class="bar"><i style="width:'+pct()+'%"></i></div><div class="muted acstat">'+t+' of '+N+' tests taken'+(t?' · average best score '+avg+'%':'')+'</div>'
      +'<div class="capactions"><a class="btn" href="#iq/'+(st.cur?'test/'+st.cur.test:'random')+'">'+(st.cur?'▶ Resume Test '+st.cur.test:'🎲 Random test')+'</a><a class="btn ghost" href="#iq/home">All tests</a></div></div>';
  }

  /* ---------- pages ---------- */
  function home(){
    let h='<div class="hero"><div class="eyebrow">IQ Brain Puzzles · '+N+' tests · '+PER+' puzzles each</div><h1>🧩 IQ Brain Puzzles</h1>'
      +'<p>Visual puzzles in the style of IQ tests. Every puzzle has a hint button, and you’ll see right away whether you got it right. The puzzles and the answer choices are shuffled every time you take a test.</p></div>';
    h+='<div class="capactions iqacts"><a class="btn" href="#iq/random">🎲 Start a random test</a>'+(st.cur?'<a class="btn ghost" href="#iq/test/'+st.cur.test+'">▶ Resume Test '+st.cur.test+' ('+Object.keys(st.cur.ans).length+' of '+PER+' answered)</a>':'')+'</div>';
    TIERS.forEach(tr=>{
      h+='<h2 class="iqtierh iqt'+tr.l+'" style="margin-top:24px"><span>'+tr.name+'</span> <small>Test'+(tr.tests.length>1?'s ':' ')+span(tr)+'</small></h2><p class="muted iqtiernote">'+TIER_NOTE[tr.l]+'</p><div class="iqtests">';
      tr.tests.forEach(n=>{const t=rec(n),o=oldRec(n);
        h+='<div class="card iqtest iqt'+tr.l+'"><div class="eyebrow">'+tr.name+'</div><h3>Test '+n+'</h3><div class="muted">'+(t?'Best '+t.best+'/'+PER+' · last '+t.last+'/'+PER+' · taken '+t.attempts+'×':o?'New puzzles since you took it':'Not taken yet')+'</div>'
          +'<div class="iqtest-a"><a class="btn sm" href="#iq/test/'+n+'">'+(st.cur&&st.cur.test===n?'Resume':t||o?'Retake':'Start')+'</a>'+(t?'<a class="btn sm ghost" href="#iq/results/'+n+'">Answers</a>':'')+'</div></div>'});
      h+='</div>';
    });
    h+='<h2 style="margin-top:28px">How it works</h2><div class="grid g2">'
      +[['15 puzzles a test','11 of the 15 are “Which one doesn’t belong?”: five figures, four of which follow the same rule. The other 4 mix the dot in the shapes, what comes next, complete the grid, analogies and mirror images. Tests '+TIERS.map(tr=>span(tr)+' '+tr.name.toLowerCase()).join(', ').replace(/, ([^,]*)$/,' and $1')+'.'],
        ['A hint on every puzzle','Stuck? Press 💡 Hint. It points you at what to look for without giving the answer away.'],
        ['Right or wrong, right away','Pick an answer and you’ll see at once whether it’s right, with a short explanation. Your answer then locks in. Finish the test to see your score and go back over every puzzle.'],
        ['Shuffled every time','Each attempt shuffles the order of the puzzles and of the answer choices. Your best score for each test is saved in this browser only.']]
      .map(x=>'<div class="card"><h3>'+x[0]+'</h3><div class="muted">'+x[1]+'</div></div>').join('')+'</div>'
      +'<p class="muted iqsmall">These are practice puzzles in the style of IQ tests, made for this academy. They are for fun and practice and don\'t measure your IQ.</p>';
    $('#main').innerHTML=h;
  }
  function runner(n){
    if(!st.cur||st.cur.test!==n||!fits(n,st.cur))start(n);
    const c=st.cur,ps=test(n),i=Math.max(0,Math.min(PER-1,c.i||0)),q=ps[c.order[i]],perm=c.perms[i],sel=c.ans[i],done=Object.keys(c.ans).length;
    // a puzzle is marked the moment it's answered, and its answer locks
    const okAt=k=>c.perms[k][c.ans[k]]===ps[c.order[k]].answer,shown=sel!==undefined,right=perm.indexOf(q.answer),good=Object.keys(c.ans).filter(k=>okAt(+k)).length,Ls=[];perm.forEach((o,k)=>{Ls[o]=L[k]});
    let h='<div class="iqtop"><a href="#iq/home">← All tests</a><b>Test '+n+' · '+levelName(n)+'</b><span class="muted">'+done+' of '+PER+' answered'+(done?' · <b class="iqgood">'+good+' right</b>':'')+'</span></div>';
    h+='<div class="iqdots" role="group" aria-label="Puzzles">';
    for(let k=0;k<PER;k++)h+='<button type="button" data-go="'+k+'" class="'+(k===i?'cur ':'')+(c.ans[k]!==undefined?'ans '+(okAt(k)?'ok':'bad'):'')+'" aria-label="Puzzle '+(k+1)+(c.ans[k]!==undefined?(okAt(k)?', right':', wrong'):'')+'">'+(k+1)+'</button>';
    h+='</div><div class="card iqq"><div class="eyebrow">Puzzle '+(i+1)+' of '+PER+' · '+esc(q.title)+'</div><h2>'+esc(q.prompt)+'</h2>'+stem(q)
      +'<div class="iqopts n'+perm.length+'">'+perm.map((o,k)=>opt(q.options[o],k,false,shown?(k===right?'right':k===sel?'wrong':''):'',shown)).join('')+'</div>'
      +(shown?'<div class="iqfb '+(sel===right?'ok':'bad')+'" tabindex="-1"><b>'+(sel===right?'✓ Correct!':'✗ Not quite. The answer is '+L[right]+'.')+'</b> '+esc(q.why(Ls))+'</div>':'')
      +'<div class="iqhint"'+(c.hints[i]?'':' hidden')+'><b>💡 Hint:</b> '+esc(q.hint)+'</div>'
      +'<div class="iqctl"><button type="button" class="btn ghost sm" data-iq="hint"'+(c.hints[i]||shown?' disabled':'')+'>💡 '+(c.hints[i]?'Hint shown':'Hint')+'</button><span class="grow"></span>'
      +'<button type="button" class="btn ghost sm" data-iq="prev"'+(i===0?' disabled':'')+'>← Previous</button>'
      +(i<PER-1?'<button type="button" class="btn sm" data-iq="next">Next →</button>':'<button type="button" class="btn sm" data-iq="finish">Finish and see your results</button>')+'</div></div>'
      +(i<PER-1?'<div class="iqfin"><button type="button" class="linklike" data-iq="finish">Finish the test now ('+(PER-done)+' unanswered)</button></div>':'');
    $('#main').innerHTML=h;
  }
  function finish(){
    const c=st.cur;if(!c)return;
    const n=c.test,ps=test(n),un=PER-Object.keys(c.ans).length;
    if(un&&!confirm(un+' puzzle'+(un>1?'s are':' is')+' unanswered. Finish anyway and see the answers?'))return;
    let score=0;for(let i=0;i<PER;i++)if(c.ans[i]!==undefined&&c.perms[i][c.ans[i]]===ps[c.order[i]].answer)score++;
    const prev=rec(n)||{best:0,attempts:0};
    st.tests[n]={best:Math.max(prev.best,score),last:score,attempts:prev.attempts+1,when:Date.now(),
      review:{order:c.order,perms:c.perms,ans:c.ans,hints:c.hints,secs:Math.round((Date.now()-c.start)/1000)}};
    st.cur=null;save();
    if(location.hash==='#iq/results/'+n)go();else location.hash='#iq/results/'+n;
  }
  function results(n){
    const t=rec(n),o=oldRec(n);
    if(!t||!fits(n,t.review)){$('#main').innerHTML='<div class="card"><h2>Test '+n+'</h2><p class="muted">'+(t||o?'Test '+n+' has new puzzles since you took it'+(o?' (your earlier best was '+o.best+'/'+PER+')':'')+', so the answers to that attempt are no longer available. Take it again to see the new puzzles and their answers.':'You haven’t finished this test yet.')+'</p><a class="btn" href="#iq/test/'+n+'">'+(t||o?'Retake':'Start')+' Test '+n+'</a></div>';return}
    const R=t.review,ps=test(n),hints=Object.keys(R.hints||{}).length;
    let h='<div class="hero"><div class="eyebrow">Test '+n+' · '+levelName(n)+' · your last attempt</div><h1>'+t.last+' / '+PER+'</h1>'
      +'<p>'+Math.round(100*t.last/PER)+'% · '+mmss(R.secs)+' · '+hints+' hint'+(hints===1?'':'s')+' used · best '+t.best+'/'+PER+'. '+note(t.last)+'</p></div>'
      +'<div class="capactions iqacts"><a class="btn" href="#iq/test/'+n+'">↻ Retake Test '+n+'</a><a class="btn ghost" href="#iq/random">🎲 Random test</a><a class="btn ghost" href="#iq/home">All tests</a></div>'
      +'<h2 style="margin-top:22px">Answers</h2>';
    for(let i=0;i<PER;i++){
      const q=ps[R.order[i]],perm=R.perms[i],a=R.ans[i],right=perm.indexOf(q.answer),Ls=[];perm.forEach((o,k)=>{Ls[o]=L[k]});
      const ok=a===right,status=a===undefined?'<span class="iqst skip">– Skipped</span>':ok?'<span class="iqst good">✓ Correct</span>':'<span class="iqst miss">✗ You chose '+L[a]+'</span>';
      h+='<div class="card iqq iqrev"><div class="eyebrow">Puzzle '+(i+1)+' · '+esc(q.title)+' '+status+(R.hints&&R.hints[i]?' <span class="iqst skip">💡 hint used</span>':'')+'</div><h3>'+esc(q.prompt)+'</h3>'+stem(q)
        +'<div class="iqopts n'+perm.length+'">'+perm.map((o,k)=>opt(q.options[o],k,false,k===right?'right':k===a?'wrong':'')).join('')+'</div>'
        +'<div class="iqwhy"><b>Answer: '+L[right]+'.</b> '+esc(q.why(Ls))+'</div></div>';
    }
    $('#main').innerHTML=h;
  }
  function render(r){
    const m=String(r||'home').match(/^(test|results)\/(\d+)/),n=m?+m[2]:0;
    if(r==='random'){const k=pickRandom();if(!st.cur||st.cur.test!==k)start(k);location.replace('#iq/test/'+k);return}
    if(m&&n>=1&&n<=N){if(m[1]==='test')runner(n);else results(n)}
    else home();
  }
  /* ---------- clicks and keys in the runner ---------- */
  $('#main').addEventListener('click',e=>{
    if(!/^#iq\/test\//.test(location.hash)||!st.cur)return;
    const c=st.cur,b=e.target.closest('.iqopt,[data-iq],[data-go]');if(!b)return;
    if(b.classList.contains('iqopt')){if(b.closest('.iqrev')||c.ans[c.i]!==undefined)return;c.ans[c.i]=+b.dataset.k;save();runner(c.test);renderSide();const f=$('#main .iqfb');if(f)f.focus();return}
    if(b.dataset.go!==undefined){c.i=+b.dataset.go;save();runner(c.test);window.scrollTo(0,0);return}
    const a=b.dataset.iq;
    if(a==='hint'){c.hints[c.i]=true;save();runner(c.test);return}
    if(a==='prev'||a==='next'){c.i+=a==='next'?1:-1;save();runner(c.test);window.scrollTo(0,0);return}
    if(a==='finish')finish();
  });
  document.addEventListener('keydown',e=>{
    if(!/^#iq\/test\//.test(location.hash)||!st.cur||e.altKey||e.ctrlKey||e.metaKey||/input|textarea|select/i.test((e.target.tagName||'')))return;
    const c=st.cur,k='abcde'.indexOf(e.key.toLowerCase());
    if(k>=0&&k<c.perms[c.i].length){if(c.ans[c.i]===undefined){c.ans[c.i]=k;save();runner(c.test);renderSide();const f=$('#main .iqfb');if(f)f.focus()}e.preventDefault()}
    else if(e.key==='ArrowRight'&&c.i<PER-1){c.i++;save();runner(c.test)}
    else if(e.key==='ArrowLeft'&&c.i>0){c.i--;save();runner(c.test)}
  });
  return {render,nav,card,pct};
})();
