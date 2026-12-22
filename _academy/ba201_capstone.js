// BA201 capstone engine ("The rush plate order"), taken verbatim from the standalone Pocket MBA page.
// make_academy.py wraps it in its own scope with CAP set to BA201's capstone data.
const capS=()=>(S.cap=S.cap||{tries:[]});
const money=v=>(v<-0.5?'−$':'$')+Math.round(Math.abs(v)).toLocaleString('en-US');
const pct0=v=>Math.round(v*100)+'%';
const tonsTxt=t=>Math.round(t).toLocaleString('en-US')+' t';
// one plan -> margin, delivery odds, quality and team load (the same model the debrief numbers come from)
function capPlan(d){
  const P=CAP.params,T=d.accept==='decline'?0:P.tons[d.accept];
  const r={d,parts:[],margin:0,rev:0,ld:0,esc:0,exposed:0,otdays:0,ontime:1,latest:0,cr:0,lost:!T||d.promise>P.need};
  if(r.lost)return r;
  const sh=d.where==='A'?{A:T}:d.where==='B'?{B:T}:{A:T/2,B:T/2};
  Object.keys(sh).forEach(m=>{
    const t=sh[m],M=P.mills[m],days=Math.ceil(t/M.rate),fix=m==='A'&&d.fix==='fix',run=m==='A'&&!fix;
    const ready=(fix?1+P.fixDays:1)+days-1,fr=P.freight[m][d.mode],nom=ready+fr[1];
    const dist=P.rel[d.mode].map(x=>[nom+x[0],x[1]]);
    const pOn=dist.reduce((a,x)=>a+(x[0]<=d.promise?x[1]:0),0);
    const eLate=dist.reduce((a,x)=>a+x[1]*Math.max(0,x[0]-d.promise),0);
    const make=M.cost+M.ot,q=run?P.quality.extra:0,unit=P.price-make-fr[0]-q,ld=t*P.ld*eLate;
    r.parts.push({m,t,days,ready,nom,make,frt:fr[0],q,unit,ld,pOn});
    r.margin+=t*unit-ld;r.rev+=t*P.price;r.ld+=ld;r.ontime*=pOn;
    r.esc+=t*(run?P.quality.escBad:P.quality.escOk);
    r.latest=Math.max(r.latest,nom);
    if(m==='A'){r.otdays=days;if(run)r.exposed=M.booked*days}
  });
  r.cr=P.need/r.latest;
  return r;
}
const usesA=d=>d.accept!=='decline'&&d.where!=='B';
function capSummary(d){
  if(d.accept==='decline')return 'Decline the order';
  const where={A:'all at Mill A',B:'all at Mill B',split:'split between Mills A and B'}[d.where];
  return tonsTxt(CAP.params.tons[d.accept])+' '+where+(usesA(d)?(d.fix==='fix'?', rolls changed first':', Mill A run as is'):'')+', by '+d.mode+', promise Day '+d.promise;
}
function capVerdict(r,mr){
  const d=r.d,P=CAP.params;
  if(r.lost)return ['bad','✕',d.accept==='decline'?'You declined the order.':'Your promise comes after their Day '+P.need+' need date, so they buy elsewhere.','No margin, and a long-time customer has to scramble for plate somewhere else.'];
  if(usesA(d)&&d.fix==='run')return ['bad','✕','Risky plan: Mill A would make bridge plate while its process is out of control.','The p-chart says something has changed on that line. Find the cause before you make more plate.'];
  if(r.ontime<.8)return ['bad','✕','Your promise is likely to be broken.','Only a '+pct0(r.ontime)+' chance that every ton arrives by Day '+d.promise+'.'];
  if(d.accept==='partial')return ['warn','!','Safe, but you left half the order on the table.','You have the capacity for all 1,200 t if you use both mills.'];
  if(r.ontime<.95)return ['warn','!','Workable, but your promise is tight.','A '+pct0(r.ontime)+' chance of arriving by Day '+d.promise+'.'];
  if(r.margin>=mr.margin-1)return ['ok','✓','Strong plan. It matches the model decision.','On time, in control, and the best margin available.'];
  return ['ok','✓','Solid plan: on time and in control.','The model plan earns '+money(mr.margin-r.margin)+' more. See why below.'];
}
function capTiles(r,mr){
  const tile=(c,k,v,st,sub)=>'<div class="captile '+c+'"><div class="k">'+esc(k)+'</div><b>'+esc(v)+'</b><div class="st">'+{ok:'✓ ',warn:'! ',bad:'✕ '}[c]+esc(st)+'</div><div class="sub">'+esc(sub)+'</div></div>';
  if(r.lost)return tile('bad','Expected margin','$0','No order','You earn nothing on this order.')+tile('bad','On time vs your promise','—','No delivery','The customer buys elsewhere.')+tile('warn','The customer','At risk','Relationship strained','They needed help, and someone else gave it.');
  const d=r.d,sh=r.margin/mr.margin,run=usesA(d)&&d.fix==='run';
  return tile(sh>=.97?'ok':sh>=.85?'warn':'bad','Expected margin',money(r.margin),sh>=.9999?'Best available':sh>=.97?'Close to the best':sh>=.85?'Leaves money on the table':'Well below the best',pct0(r.margin/r.rev)+' of '+money(r.rev)+' in revenue')
   +tile(r.ontime>=.95?'ok':r.ontime>=.8?'warn':'bad','On time vs your promise',pct0(r.ontime),r.ontime>=.95?'On track':r.ontime>=.8?'Tight':'Likely late','Promise Day '+d.promise+' · last share arrives Day '+r.latest+' if nothing slips'+(r.ld>.5?' · expected penalties '+money(r.ld):''))
   +tile(run?'bad':'ok','Defective plate reaching the customer',r.esc.toFixed(1)+' t',run?'Made out of control':'Made in control',run?'Plus about '+tonsTxt(r.exposed)+' of other customers’ plate at risk':'Both mills are in statistical control')
   +tile(r.otdays>3?'warn':'ok','Overtime at Mill A',r.otdays+(r.otdays===1?' day':' days'),r.otdays===0?'None needed':r.otdays>3?'Heavy':'Manageable',r.otdays>3?'Long overtime runs add fatigue, and Nucor’s challenge is to be the world’s safest steel company.':'Overtime is paid at time and a half.');
}
function capDrivers(r){
  const d=r.d,P=CAP.params,L=[];
  if(d.accept==='decline')return ['You declined. You earn nothing on this order, and a long-time customer has to scramble when they needed help most.'];
  if(r.lost)return ['You promised Day '+d.promise+', after their Day '+P.need+' need date. Their crane arrives on Day '+(P.need+1)+', so they buy elsewhere. A promise has to meet the customer’s need to win the order.'];
  const A=r.parts.find(p=>p.m==='A'),B=r.parts.find(p=>p.m==='B');
  L.push(d.accept==='partial'?'You took 600 t. That is easier on your mills, but the customer has to find the other 600 t on short notice, and you give up half the revenue.':'You took all 1,200 t: '+money(r.rev)+' of revenue, including a '+money(60*P.tons.full)+' rush premium.');
  if(A&&!B)L.push('All at Mill A: it is the closest mill and the cheapest to ship from, but it is already at 94% efficiency, so nearly every rush ton is overtime: '+A.days+' straight days of extended shifts.');
  if(B&&!A)L.push('All at Mill B: no overtime and an in-control process, but 600 miles of freight on every ton.');
  if(A&&B)L.push('Split: Mill B’s open capacity carries half the order, so Mill A needs only '+A.days+' days of extended shifts.');
  if(A)L.push(d.fix==='fix'?'You changed Mill A’s rolls first. It costs a day of output, and the plate is made in statistical control.':'You ran Mill A while its p-chart is out of control. That adds an expected $60 a ton in rejects and claims ('+money(A.t*P.quality.extra)+' here) and puts about '+tonsTxt(r.exposed)+' of other customers’ plate on the same worn rolls.');
  L.push(d.mode==='rail'?'Rail is the cheapest way to ship, but 40% of loads run one or two days late.':'Truck is fast and reliable, but it costs more than rail: $12 a ton more from Mill A and $42 more from Mill B.');
  const sl=P.need-r.latest;
  L.push('If nothing slips, your last share arrives Day '+r.latest+'. Critical ratio for Day '+P.need+': '+P.need+' ÷ '+r.latest+' = '+r.cr.toFixed(2)+(sl>1?', so you have '+sl+' days of slack.':sl===1?', so you have one day of slack.':sl===0?': no slack, so any delay makes you late.':': behind schedule before you start.'));
  L.push('Against your Day '+d.promise+' promise, the chance that every ton arrives on time is '+pct0(r.ontime)+(r.ld>.5?', and expected late penalties are '+money(r.ld)+'.':', so you expect no late penalties.'));
  return L;
}
function capBuild(r){
  if(r.lost)return '';
  const row=p=>'<tr><td><b>Mill '+p.m+'</b></td><td>'+tonsTxt(p.t)+'</td><td>Day '+p.ready+'</td><td>Day '+p.nom+'</td><td>'+money(p.make)+'</td><td>'+money(p.frt)+'</td><td>'+(p.q?money(p.q):'—')+'</td><td>'+money(p.unit)+'</td><td>'+(p.ld>.5?money(p.ld):'—')+'</td><td><b>'+money(p.t*p.unit-p.ld)+'</b></td></tr>';
  return '<h3>How the margin builds up</h3><div class="tbwrap"><table class="t"><tr><th>Share</th><th>Tons</th><th>Ready</th><th>Arrives*</th><th>Make / t</th><th>Freight / t</th><th>Quality / t</th><th>Margin / t</th><th>Expected late penalty</th><th>Margin</th></tr>'+r.parts.map(row).join('')
   +(r.parts.length>1?'<tr><td><b>Total</b></td><td>'+tonsTxt(r.parts.reduce((a,p)=>a+p.t,0))+'</td><td colspan="7"></td><td><b>'+money(r.margin)+'</b></td></tr>':'')+'</table></div>'
   +'<p class="muted capfine">*If nothing slips. Margin here is contribution: the $'+CAP.params.price.toLocaleString('en-US')+' price minus the costs this order adds (making, freight, expected quality cost and expected late penalties). Fixed costs are the same whatever you choose, so they drop out of the comparison; lesson 1.6 shows the full profit formula.</p>';
}
function capLink(n,id){const s=CH[n]&&CH[n].sections.find(x=>x.id===id);return s?'<a class="chip" href="'+secHash(n,id)+'">'+esc(id)+' '+esc(s.title)+'</a>':''}
function capModel(r,mr){
  const M=CAP.model;
  let h='<div class="card capmodel"><p class="capone">'+esc(capSummary(M.d))+'</p><div class="captiles">'+capTiles(mr,mr)+'</div>';
  h+='<p><b>The case in one breath:</b> “'+esc(M.oneliner)+'”</p>';
  h+='<h3>Why, step by step</h3><ol class="capsteps">'+M.steps.map(s=>'<li><b>'+esc(s.h)+'.</b> '+esc(s.t)+'<div class="chips">'+s.links.map(l=>capLink(l[0],l[1])).join('')+'</div></li>').join('')+'</ol>';
  h+='<h3>Other defensible plans</h3><ul class="caplist">'+M.alts.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
  h+='<h3>Common traps</h3><ul class="caplist">'+M.traps.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
  if(r){
    const run=x=>usesA(x.d)&&x.d.fix==='run';
    const cell=x=>x.lost?['$0','—','—','—']:[money(x.margin),pct0(x.ontime),x.esc.toFixed(1)+' t'+(run(x)?' (out of control)':''),x.otdays+(x.otdays===1?' day':' days')];
    const a=cell(r),b=cell(mr),lab=['Expected margin','On time vs promise','Defective plate reaching the customer','Overtime at Mill A'];
    h+='<h3>Your plan next to the model</h3><div class="tbwrap"><table class="t"><tr><th></th><th>Your plan</th><th>Model plan</th></tr><tr><td><b>Plan</b></td><td>'+esc(capSummary(r.d))+'</td><td>'+esc(capSummary(M.d))+'</td></tr>'+lab.map((l,i)=>'<tr><td><b>'+l+'</b></td><td>'+a[i]+'</td><td>'+b[i]+'</td></tr>').join('')+'</table></div>';
    if(r.d.note)h+='<div class="capyour"><b>Your case to the GM:</b> “'+esc(r.d.note)+'” <span class="muted">Does it name the trade-offs the model case names: capacity, quality, slack and the promise?</span></div>';
  }
  return h+'<div class="discuss">💬 '+esc(CAP.discuss)+'</div></div>';
}
function pChart(pc,W){
  W=W||640;const narrow=W<520,H=250,L=40,R=narrow?80:96,T=14,B=36,pw=W-L-R,ph=H-T-B,max=7.5,n=pc.days.length,hr=Math.min(12,pw/(n-1)/2);
  const X=i=>+(L+i*pw/(n-1)).toFixed(1),Y=v=>+(T+ph*(1-v/max)).toFixed(1);
  const out=pc.days.map(v=>v>pc.ucl),nOut=out.filter(Boolean).length;
  let s='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-labelledby="pcT"><title id="pcT">Mill A p-chart: share of plates failing inspection over the last '+n+' days. Center line '+(pc.pbar*100).toFixed(1)+'%, upper control limit '+(pc.ucl*100).toFixed(2)+'%. The last '+nOut+' days are above the upper control limit.</title>';
  [0,2,4,6].forEach(v=>{s+='<line class="gl" x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(v)+'" y2="'+Y(v)+'"/><text x="'+(L-8)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+v+'%</text>'});
  [[pc.ucl*100,'UCL '+(pc.ucl*100).toFixed(2)+'%'],[pc.pbar*100,'p̄ '+(pc.pbar*100).toFixed(1)+'%'],[0,'LCL 0%']].forEach(x=>{s+='<line class="ref" x1="'+L+'" x2="'+(L+pw)+'" y1="'+Y(x[0])+'" y2="'+Y(x[0])+'"/><text class="reflab" x="'+(L+pw+8)+'" y="'+(Y(x[0])+4)+'">'+x[1]+'</text>'});
  s+='<polyline class="ser" points="'+pc.days.map((v,i)=>X(i)+','+Y(v*100)).join(' ')+'"/>';
  pc.days.forEach((v,i)=>{s+='<g class="p'+(out[i]?' out':'')+'" tabindex="0" data-i="'+i+'" aria-label="'+(i===n-1?'Today':(n-1-i)+(n-1-i===1?' day ago':' days ago'))+': '+(v*100).toFixed(1)+'%'+(out[i]?', above the upper control limit':'')+'"><circle class="hit" cx="'+X(i)+'" cy="'+Y(v*100)+'" r="'+hr.toFixed(1)+'"/><circle class="pt" cx="'+X(i)+'" cy="'+Y(v*100)+'" r="4.5"/></g>'});
  if(nOut){const mid=out.lastIndexOf(true)-Math.floor((nOut-1)/2),top=Math.max(...pc.days);s+='<text class="anno" x="'+X(mid)+'" y="'+(Y(top*100)-16)+'" text-anchor="middle"><tspan class="ic">▲</tspan> '+nOut+' days above UCL</text>'}
  s+='<text x="'+L+'" y="'+(H-10)+'" text-anchor="start">'+(n-1)+' days ago</text>'+(narrow?'':'<text x="'+(L+pw/2)+'" y="'+(H-10)+'" text-anchor="middle">Daily samples of '+pc.n+' plates</text>')+'<text x="'+(L+pw)+'" y="'+(H-10)+'" text-anchor="end">Today</text>';
  return s+'</svg>';
}
let pcW=0;
function drawPChart(){const el=$('#pchart');if(!el)return;const w=Math.round(Math.max(320,Math.min(640,el.clientWidth-16)));if(Math.abs(w-pcW)<8&&el.querySelector('svg'))return;pcW=w;el.innerHTML=pChart(CAP.pchart,w)+'<div class="pctip" role="status"></div>';pChartWire(el,CAP.pchart)}
addEventListener('resize',()=>{clearTimeout(drawPChart.t);drawPChart.t=setTimeout(()=>{if(route==='capstone')drawPChart()},150)});
function pChartWire(root,pc){
  const tip=root.querySelector('.pctip'),n=pc.days.length;
  const show=g=>{const i=+g.dataset.i,v=pc.days[i],bb=g.querySelector('.pt').getBoundingClientRect(),rb=root.getBoundingClientRect();
    tip.textContent='';const b=document.createElement('b');b.textContent=(v*100).toFixed(1)+'%';const sp=document.createElement('span');
    sp.textContent=(i===n-1?'Today':(n-1-i)+(n-1-i===1?' day ago':' days ago'))+(v>pc.ucl?' · above UCL':' · within limits');tip.append(b,sp);
    tip.style.display='block';const x=bb.left-rb.left+bb.width/2;
    tip.style.left=Math.min(Math.max(x-tip.offsetWidth/2,0),root.clientWidth-tip.offsetWidth)+'px';tip.style.top=Math.max(0,bb.top-rb.top-tip.offsetHeight-8)+'px';g.classList.add('on')};
  const hide=g=>{tip.style.display='none';g.classList.remove('on')};
  root.querySelectorAll('g.p').forEach(g=>{g.addEventListener('pointerenter',()=>show(g));g.addEventListener('pointerleave',()=>hide(g));g.addEventListener('focus',()=>show(g));g.addEventListener('blur',()=>hide(g))});
}
function capTable(t){return '<div class="tbwrap"><table class="t"><tr>'+t.headers.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr>'+t.rows.map(r=>'<tr>'+r.map((c,i)=>i?'<td>'+esc(c)+'</td>':'<td><b>'+esc(c)+'</b></td>').join('')+'</tr>').join('')+'</table></div>'}
function capRead(f){const g=k=>{const x=f.querySelector('input[name="'+k+'"]:checked');return x?x.value:null};
  return {accept:g('accept'),where:g('where'),fix:g('fix'),mode:g('mode'),promise:g('promise')==null?null:+g('promise'),note:f.elements.note.value.trim().slice(0,400)}}
function capSync(f){
  const d=capRead(f),dec=d.accept==='decline',noA=dec||d.where==='B';
  ['where','mode','promise'].forEach(k=>{f.querySelector('[data-q="'+k+'"]').disabled=dec});
  f.querySelector('[data-q="fix"]').disabled=noA;
  const fh=f.querySelector('[data-q="fix"] .hint');fh.textContent=d.where==='B'&&!dec?'Not needed: Mill A isn’t making any of this order.':CAP.decisions.find(q=>q.id==='fix').hint;
  const ok=!!d.accept&&(dec||(d.where&&d.mode&&d.promise!=null&&(noA||d.fix)));
  f.querySelector('#capgo').disabled=!ok;f.querySelector('#capneed').textContent=ok?'':'Answer each question to see the results.';
}
function capShow(d,scroll){
  const r=capPlan(d),mr=capPlan(CAP.model.d),v=capVerdict(r,mr),st=capS();
  $('#capres').innerHTML='<h2>Your results</h2><div class="capverdict '+v[0]+'"><span class="ic" aria-hidden="true">'+v[1]+'</span><div><b>'+esc(v[2])+'</b><div>'+esc(v[3])+'</div></div></div><p class="capone">'+esc(capSummary(d))+'</p><div class="captiles">'+capTiles(r,mr)+'</div><h3>What drove these results</h3><ul class="caplist">'+capDrivers(r).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>'+capBuild(r)
    +'<div class="capactions"><button class="btn ghost" type="button" id="capagain">↺ Try a different plan</button>'+(st.seen?'':'<button class="btn" type="button" id="capreveal">See the model decision</button>')+'</div>';
  $('#capagain').onclick=()=>$('#capform').scrollIntoView({behavior:'smooth',block:'start'});
  const showModel=()=>{st.seen=true;save();$('#capmodelwrap').innerHTML='<h2 id="capmodel">The model decision</h2>'+capModel(r,mr);const b=$('#capreveal');if(b)b.remove()};
  if(st.seen)showModel();
  else{$('#capmodelwrap').innerHTML='';$('#capreveal').onclick=()=>{showModel();$('#capmodel').scrollIntoView({behavior:'smooth',block:'start'})}}
  const tr=st.tries.slice(-6).reverse();
  $('#captries').innerHTML=tr.length?'<h3>Your attempts</h3><div class="tbwrap"><table class="t"><tr><th>Plan</th><th>Expected margin</th><th>On time</th></tr>'+tr.map(x=>'<tr><td>'+esc(capSummary(x.d))+'</td><td>'+money(x.margin)+'</td><td>'+(x.ontime==null?'—':pct0(x.ontime))+'</td></tr>').join('')+'</table></div><p class="muted capfine">Saved in this browser only.</p>':'';
  if(scroll)$('#capres').scrollIntoView({behavior:'smooth',block:'start'});
}
function renderCapstone(){
  if(!CAP){$('#main').innerHTML='<p>The capstone could not load.</p>';return}
  const st=capS(),last=st.tries.length?st.tries[st.tries.length-1].d:null;
  let h='<div class="hero caphero"><div class="eyebrow">'+esc(CAP.eyebrow)+'</div><h1>'+esc(CAP.title)+'</h1><p>'+esc(CAP.lede)+'</p><div class="chips"><span class="chip">⏱ '+esc(CAP.time)+'</span><span class="chip">⚠ '+esc(CAP.disclaimer)+'</span></div></div>';
  h+='<h2>The situation</h2><p>'+esc(CAP.role)+'</p><div class="capmail"><div class="hd"><div><b>From:</b> '+esc(CAP.email.from)+'</div><div><b>Subject:</b> '+esc(CAP.email.subject)+'</div></div><div class="bd">'+CAP.email.body.map(p=>'<p>'+esc(p)+'</p>').join('')+'</div></div>';
  h+='<div class="stats">'+CAP.orderFacts.map(x=>'<div class="stat"><b>'+esc(x[0])+'</b><span>'+esc(x[1])+'</span></div>').join('')+'</div>';
  h+='<h2>The facts</h2><h3>Your two mills</h3>'+capTable(CAP.millsTable)+'<p class="muted capfine">'+esc(CAP.millsTable.note)+'</p>';
  h+='<h3>Freight to the customer’s yard</h3>'+capTable(CAP.freightTable);
  h+='<h3>The quality signal: Mill A’s p-chart</h3><p>'+esc(CAP.pchartIntro)+'</p><div class="pchart" id="pchart"></div>';
  h+='<details class="pdata"><summary>Show the chart data</summary><div class="tbwrap"><table class="t"><tr><th>Day</th><th>Plates failing inspection</th><th>Status</th></tr>'+CAP.pchart.days.map((v,i,a)=>'<tr><td>'+(i===a.length-1?'Today':(a.length-1-i)+(a.length-1-i===1?' day ago':' days ago'))+'</td><td>'+(v*100).toFixed(1)+'%</td><td>'+(v>CAP.pchart.ucl?'▲ Above UCL':'Within limits')+'</td></tr>').join('')+'</table></div></details>';
  h+='<p>'+esc(CAP.qualityNote)+'</p><h3>How timing works</h3><p>'+esc(CAP.timing)+'</p>';
  h+='<h2>Warm up: work these out first</h2><p class="muted">Each one uses a formula from the lessons. Try it on paper, then open the answer.</p><div class="capwarm">'+CAP.warmups.map((w,i)=>'<details><summary>'+(i+1)+'. '+esc(w.q)+'</summary><div class="ans">'+esc(w.a)+'<div class="chips">'+w.links.map(l=>capLink(l[0],l[1])).join('')+'</div></div></details>').join('')+'</div>';
  h+='<h2>Your decision</h2><form id="capform" class="capform" novalidate>'+CAP.decisions.map((q,i)=>'<fieldset class="capq" data-q="'+q.id+'"><legend>'+(i+1)+'. '+esc(q.q)+'</legend><div class="capopts">'+q.opts.map(o=>'<label class="capopt"><input type="radio" name="'+q.id+'" value="'+esc(String(o[0]))+'"'+(last&&String(last[q.id])===String(o[0])?' checked':'')+'><span>'+esc(o[1])+'</span></label>').join('')+'</div><div class="hint">'+esc(q.hint||'')+'</div></fieldset>').join('')
    +'<label class="capnote"><b>Your case to the GM</b> <span class="muted">(optional: one or two sentences)</span><textarea name="note" rows="2" maxlength="400" placeholder="We should … because …">'+esc(last&&last.note||'')+'</textarea></label><div class="capactions"><button class="btn" type="submit" id="capgo" disabled>See what happens</button><span class="muted" id="capneed"></span></div></form>';
  h+='<section id="capres" aria-live="polite"></section><section id="capmodelwrap"></section><section id="captries"></section><footer>'+esc(CAP.footer)+'</footer>';
  $('#main').innerHTML=h;
  pcW=0;drawPChart();
  const f=$('#capform');capSync(f);
  f.addEventListener('change',()=>capSync(f));
  f.addEventListener('submit',e=>{e.preventDefault();capSync(f);if($('#capgo').disabled)return;const d=capRead(f),r=capPlan(d);
    st.tries.push({d,margin:Math.round(r.margin),ontime:r.lost?null:+r.ontime.toFixed(4),ts:Date.now()});if(st.tries.length>12)st.tries.splice(0,st.tries.length-12);save();capShow(d,true)});
  if(last)capShow(last,false);
}
function capCard(){
  if(!CAP)return '';
  const st=capS(),n=st.tries.length,best=n?Math.max(...st.tries.map(x=>x.margin)):0;
  return '<a class="card capcard" href="#capstone"><div class="eyebrow">'+esc(CAP.eyebrow)+'</div><h3>🏁 '+esc(CAP.title)+'</h3><div class="muted">'+esc(CAP.card)+'</div><div class="capstat">'+(n?'Tried '+n+(n===1?' time':' times')+' · best expected margin '+money(best)+(st.seen?' · model reviewed':''):'Not started yet · '+esc(CAP.time))+'</div><span class="btn sm">'+(n?'Open the capstone →':'Start the capstone →')+'</span></a>';
}
