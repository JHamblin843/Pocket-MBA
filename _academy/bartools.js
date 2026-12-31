/* ---------- BA101 Bar Mill edition try-it tools (Nucor Steel–Texas). Numbers come from the NSTX Business Acumen class;
   anything else is labelled an example. Uses the engine's toolS/save/fmtM/fmtT and the .tool styles. ---------- */
(function(){
const usd0=v=>(v<-0.5?'−$':'$')+Math.abs(Math.round(v)).toLocaleString('en-US');
const usd2=v=>(v<-0.005?'−$':'$')+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const pct1=v=>(Math.round(v*1000)/10).toFixed(1)+'%';
const hrs=h=>{const m=Math.round(h*60);return Math.floor(m/60)+' h '+String(m%60).padStart(2,'0')+' min'};
const tk=(lab,val,neg)=>'<div class="tk'+(neg?' neg':'')+'"><span>'+lab+'</span><b>'+val+'</b></div>';
const slider=(id,lab,min,max,step,show)=>'<div class="tsl"><label for="'+id+'">'+lab+' <output id="'+id+'-o"></output></label><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" step="'+step+'"><div class="muted">'+show+'</div></div>';
const numIn=(id,lab,step,show)=>'<div class="tnum"><label for="'+id+'">'+lab+'</label><input type="number" inputmode="decimal" id="'+id+'" step="'+step+'"><div class="muted">'+show+'</div></div>';

/* 1 · The profit line, starting from NSTX's class chart */
TOOLS.bebar=function(el){
  const BASE={fc:5.209954,mov:358,tons:30},CFC=5.209954,CMOV=358.15,XM=100000,T=Object.assign({},BASE,toolS('bbe'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>NSTX’s profit line</h4><p class="muted" style="margin:0">It starts where the class chart starts: $5,209,954 of fixed cost a month and the chart’s average MOV, about $358 a ton (a strong-market average). Move a slider or pull a lever. The dashed line is the class chart, so you can compare.</p>'
   +'<div class="tgrid">'+slider('bbe-fc','Fixed cost a month',2,10,0.1,'How deep the hole is ($ millions)')+slider('bbe-mov','MOV per ton',-50,600,1,'How steep the line is')+slider('bbe-tons','Tons shipped',0,100,1,'How long the line is (thousand tons)')+'</div>'
   +'<div class="tlevers"><button type="button" class="btn sm" data-lv="fc">Shallower hole: cut fixed cost $250,000</button><button type="button" class="btn sm" data-lv="mov">Steeper slope: add $10 of MOV a ton</button><button type="button" class="btn sm" data-lv="tons">Longer line: ship 1,000 more tons</button><button type="button" class="btn ghost sm" data-lv="reset">Reset</button></div>'
   +'<div class="tmsg" aria-live="polite"></div><div class="tout"></div>'
   +'<div class="tkey" aria-hidden="true"><span><i></i>Your month</span><span><i class="base"></i>The class chart (−$5,209,954 start, $358,150 per 1,000 tons)</span></div>'
   +'<div class="tchart"><svg class="bechart" viewBox="0 0 640 330" role="img" aria-label="Profit line chart"></svg></div>'
   +'<details class="pdata"><summary>Show the numbers as a table</summary><div class="tbwrap"></div></details>';
  const q=s=>el.querySelector(s),svg=q('svg'),L=70,R=600,Tp=18,B=290;let msg='';
  const dcAt=(t,fc,mov)=>mov*t-fc*1e6;
  function draw(){
    const tons=T.tons*1000,dc=dcAt(tons,T.fc,T.mov),be=T.mov>0?T.fc*1e6/T.mov:null,cdc=dcAt(tons,CFC,CMOV);
    q('#bbe-fc').value=T.fc;q('#bbe-mov').value=T.mov;q('#bbe-tons').value=T.tons;
    q('#bbe-fc-o').textContent=usd0(T.fc*1e6);q('#bbe-mov-o').textContent=usd0(T.mov);q('#bbe-tons-o').textContent=fmtT(tons);
    q('.tout').innerHTML=tk('DC this month',fmtM(dc),dc<0)+tk('Breakeven',be==null?'Never':be>XM?'Over 100,000 t':fmtT(be))+tk('DC per ton',tons?usd0(dc/tons):'—',dc<0)+tk('Vs the class chart',(dc-cdc>=0?'+':'')+fmtM(dc-cdc),dc-cdc<0);
    q('.tmsg').textContent=msg;msg='';
    const ys=[-T.fc*1e6,dc,-CFC*1e6,dcAt(XM,CFC,CMOV),0];let ymin=Math.min(...ys),ymax=Math.max(...ys);
    const step=(ymax-ymin)>40e6?10e6:5e6;ymin=Math.floor(ymin/step)*step;ymax=Math.ceil(ymax/step)*step;if(ymax===ymin)ymax+=step;
    const X=t=>L+(R-L)*t/XM,Y=v=>Tp+(B-Tp)*(ymax-v)/(ymax-ymin);let g='';
    for(let v=ymin;v<=ymax+1;v+=step)g+='<line class="'+(v===0?'zero':'gl')+'" x1="'+L+'" x2="'+R+'" y1="'+Y(v)+'" y2="'+Y(v)+'"/><text x="'+(L-8)+'" y="'+(Y(v)+4)+'" text-anchor="end">'+fmtM(v).replace('.0M','M')+'</text>';
    for(let t=0;t<=XM;t+=20000)g+='<text x="'+X(t)+'" y="'+(B+18)+'" text-anchor="middle">'+(t/1000)+'K</text>';
    g+='<text x="'+((L+R)/2)+'" y="'+(B+36)+'" text-anchor="middle">Tons shipped in the month</text><line class="ax" x1="'+L+'" x2="'+L+'" y1="'+Tp+'" y2="'+B+'"/>';
    g+='<line class="ser" style="stroke:var(--text2);stroke-width:2;stroke-dasharray:6 5" x1="'+X(0)+'" y1="'+Y(-CFC*1e6)+'" x2="'+X(XM)+'" y2="'+Y(dcAt(XM,CFC,CMOV))+'"/>';
    g+='<line class="ser s1" x1="'+X(0)+'" y1="'+Y(-T.fc*1e6)+'" x2="'+X(tons)+'" y2="'+Y(dc)+'"/><circle class="mk s1" cx="'+X(0)+'" cy="'+Y(-T.fc*1e6)+'" r="5"/>';
    g+='<text class="lab sv-halo" x="'+(X(0)+10)+'" y="'+(Y(-T.fc*1e6)+18)+'">The hole: '+fmtM(-T.fc*1e6)+'</text>';
    if(be!=null&&be<=tons)g+='<circle class="mk" style="stroke:var(--text)" cx="'+X(be)+'" cy="'+Y(0)+'" r="6"/><text class="lab sv-halo" x="'+X(be)+'" y="'+(Y(0)-12)+'" text-anchor="middle">Breakeven '+fmtT(be)+'</text>';
    if(tons>0)g+='<circle class="mk s1" cx="'+X(tons)+'" cy="'+Y(dc)+'" r="5"/><text class="lab sv-halo" x="'+(X(tons)>R-80?X(tons)-10:X(tons)+10)+'" y="'+(Y(dc)-10)+'" text-anchor="'+(X(tons)>R-80?'end':'start')+'">DC '+fmtM(dc)+'</text>';
    svg.innerHTML=g;
    const pts=[];for(let t=0;t<=tons;t+=10000)pts.push(t);if(pts[pts.length-1]!==tons)pts.push(tons);
    q('.tbwrap').innerHTML='<table class="t"><tr><th>Tons shipped</th><th class="num">DC, your month</th><th class="num">DC, class chart</th></tr>'+pts.map(t=>'<tr><td>'+fmtT(t)+'</td><td class="num">'+fmtM(dcAt(t,T.fc,T.mov))+'</td><td class="num">'+fmtM(dcAt(t,CFC,CMOV))+'</td></tr>').join('')+'</table>';
    Object.assign(toolS('bbe'),{fc:T.fc,mov:T.mov,tons:T.tons});save();
  }
  [['fc','#bbe-fc'],['mov','#bbe-mov'],['tons','#bbe-tons']].forEach(([k,s])=>q(s).addEventListener('input',e=>{T[k]=+e.target.value;draw()}));
  el.querySelectorAll('[data-lv]').forEach(b=>b.onclick=()=>{const k=b.dataset.lv,before=dcAt(T.tons*1000,T.fc,T.mov);
    if(k==='reset'){Object.assign(T,BASE);msg='Back to the class chart’s numbers.';draw();return}
    if(k==='fc')T.fc=Math.max(2,Math.round((T.fc-0.25)*1e6)/1e6);if(k==='mov')T.mov=Math.min(600,T.mov+10);if(k==='tons')T.tons=Math.min(100,T.tons+1);
    const d=dcAt(T.tons*1000,T.fc,T.mov)-before;
    msg=d===0?'That lever is at its limit here.':'That lever added '+usd0(d)+' of DC.'+(k==='fc'?' A dollar of fixed cost saved is a dollar of DC at any volume.':k==='mov'?' A steeper slope pays on every ton shipped.':' Each extra ton adds its MOV.');draw()});
  draw();
};

/* 2 · Fixed, variable or both: NSTX's own rules */
TOOLS.sorterbar=function(el){
  const ITEMS=[['Scrap','v','Raw material: 100% variable. Ship zero tons and scrap cost is $0.'],['Alloys','v','Raw material: 100% variable.'],
    ['Electricity','v','NSTX treats electricity as 100% variable.'],['Depreciation','f','100% fixed: taken even if we didn’t ship a ton.'],
    ['Regular payroll','f','NSTX treats regular payroll as 100% fixed.'],['Bonus pay','v','On NSTX’s variable list: it rises and falls with tons.'],
    ['Refractory','v','On NSTX’s variable list.'],['Insurance','f','On NSTX’s fixed list.'],['Contractor labor','b','Both: most contractor labor counts 50% fixed, 50% variable (routine work plus work driven by tons, like furnace maintenance).'],
    ['SG&A / admin','b','Both: NSTX splits SG&A 50% fixed, 50% variable.'],['Supplies & services','b','Both: 25% fixed, 75% variable.'],
    ['Maintenance & environmental','b','Both: 25% fixed, 75% variable.'],['Taxes','f','On NSTX’s fixed list.'],['Gatorade','f','Really: it’s on NSTX’s fixed list.']];
  const S0=toolS('bsort');S0.a=S0.a||{};
  const lab={f:'Fixed',v:'Variable',b:'Both'};
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Fixed, variable or both?</h4><p class="muted" style="margin:0">Sort each NSTX cost the way the NSTX class does. Pick an answer to see the rule.</p><div class="sortlist"></div><div class="tout"></div><div class="tlevers"><button type="button" class="btn ghost sm" data-rs>Start over</button></div>';
  const q=s=>el.querySelector(s);
  function draw(){
    let right=0,done=0;
    q('.sortlist').innerHTML=ITEMS.map(([name,ans,why],i)=>{const a=S0.a[i];if(a){done++;if(a===ans)right++}
      return '<div class="srow" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0"><b style="min-width:190px">'+name+'</b>'+['f','v','b'].map(k=>'<button type="button" class="btn sm'+(a?(k===ans?'':' ghost'):' ghost')+'" data-i="'+i+'" data-k="'+k+'"'+(a?' disabled':'')+'>'+lab[k]+(a&&k===ans?' ✓':a===k&&k!==ans?' ✗':'')+'</button>').join('')
        +(a?'<div class="muted" style="flex-basis:100%">'+(a===ans?'Right. ':'Not quite: '+lab[ans].toLowerCase()+'. ')+why+'</div>':'')+'</div>'}).join('');
    q('.tout').innerHTML=tk('Sorted',done+' of '+ITEMS.length)+tk('Right',right+' of '+done,done&&right<done);
    save();
  }
  el.addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b){S0.a[b.dataset.i]=b.dataset.k;draw();return}if(e.target.closest('[data-rs]')){S0.a={};draw()}});
  draw();
};

/* 3 · Run slow or go down? */
TOOLS.votbar=function(el){
  const PRE={melt:{rate:185,pct:80,down:2,tons:1600,mov:0,lab:'Melt shop: strand #4 (185 TPH, 80%, 2 h, 1,600 t)'},tx1:{rate:95,pct:75,down:1,tons:200,mov:18158,lab:'TX 1: stacker (95 TPH, 75%, 1 h, 200 t)'}};
  const V=Object.assign({p:'melt'},PRE.melt,toolS('bvot'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Run slow, or go down and fix it?</h4><p class="muted" style="margin:0">Repairs made during the size change cost no production, as in the class examples. Compare running slow until then with going down now and running full. Start from one of the class examples, then change the numbers.</p>'
   +'<div class="tlevers" role="group" aria-label="Class examples"><span class="tlab">Class examples:</span>'+Object.entries(PRE).map(([k,p])=>'<button type="button" class="btn ghost sm" data-p="'+k+'">'+p.lab+'</button>').join('')+'</div>'
   +'<div class="tgrid">'+numIn('bvot-rate','Full rate (TPH)',1,'Tons per hour when running right')+slider('bvot-pct','Rate while running slow',10,100,5,'Percent of full rate')+numIn('bvot-down','Downtime to fix it now (hours)',0.25,'Hours down for the repair')+numIn('bvot-tons','Tons to the size change',10,'When the repair costs nothing')+'</div>'
   +'<div class="tgrid">'+numIn('bvot-mov','What an hour is worth (MOV per hour)',100,'Optional. The TX 1 example uses the Profit Cube’s rebar average, $18,158 a rolling hour. The class gives no melt shop figure.')+'</div>'
   +'<div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  function draw(src){
    ['rate','down','tons','mov'].forEach(k=>{if(src!==k)q('#bvot-'+k).value=V[k]});q('#bvot-pct').value=V.pct;q('#bvot-pct-o').textContent=V.pct+'%';
    el.querySelectorAll('[data-p]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.p===V.p)));
    if(!(V.rate>0&&V.tons>0&&V.pct>0)){q('.tout').innerHTML='';q('.tmsg').textContent='Enter a rate, a percent and tons.';return}
    const a=V.tons/(V.rate*V.pct/100),b=V.tons/V.rate+(+V.down||0),d=a-b,beDown=V.tons/V.rate*(100/V.pct-1);
    q('.tout').innerHTML=tk('A · run slow',hrs(a))+tk('B · go down, then full',hrs(b))+tk('Difference',hrs(Math.abs(d)),false)+tk('Worth',V.mov>0?usd0(Math.abs(d)*V.mov):'—');
    q('.tmsg').textContent=(Math.abs(d)<1/120?'It’s a tie: both reach the size change at the same time.':(d>0?'Go down now (B): it reaches the size change '+hrs(d)+' sooner.':'Run slow (A): it reaches the size change '+hrs(-d)+' sooner.'))
      +(V.mov>0?'':' Enter what an hour is worth to put a dollar value on the difference.')+' Going down wins whenever the repair takes less than '+hrs(beDown)+' here. Then weigh what the hours can’t show: safety first, refractory, startup cost, yield loss, maintenance availability, process control and power.';
    Object.assign(toolS('bvot'),V);save();
  }
  el.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{Object.assign(V,PRE[b.dataset.p],{p:b.dataset.p});draw()});
  ['rate','down','tons','mov'].forEach(k=>q('#bvot-'+k).addEventListener('input',e=>{V[k]=+e.target.value;V.p='';draw(k)}));
  q('#bvot-pct').addEventListener('input',e=>{V.pct=+e.target.value;V.p='';draw()});
  draw();
};

/* 4 · 0.5%/10 net 30 */
TOOLS.discbar=function(el){
  const V=Object.assign({tons:22.5,price:869},toolS('bdisc'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>0.5%/10 net 30: what the discount is worth</h4><p class="muted" style="margin:0">Nucor’s terms: take 0.5% off if you pay within 10 days, otherwise pay the full amount within 30. The example load is 22.5 tons of #6 rebar at the class’s $869 a ton; change it to any order.</p>'
   +'<div class="tgrid">'+numIn('bdisc-tons','Tons on the invoice',0.5,'Example: one load')+numIn('bdisc-price','Price a ton ($)',1,'#6 rebar ASP in the class: $869')+'</div><div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  function draw(src){
    ['tons','price'].forEach(k=>{if(src!==k)q('#bdisc-'+k).value=V[k]});
    const inv=V.tons*V.price,disc=inv*0.005,yr=0.005/0.995*365/20;
    q('.tout').innerHTML=tk('Invoice',usd2(inv))+tk('Discount if paid by day 10',usd2(disc))+tk('Customer pays by day 10',usd2(inv-disc))+tk('Yearly rate of paying 20 days early',pct1(yr));
    q('.tmsg').textContent='Paying 20 days early to save 0.5% works out to about '+pct1(yr)+' a year for the customer. For NSTX, the discount buys cash 20 days sooner, which keeps receivables, and the money tied up in them, lower.';
    Object.assign(toolS('bdisc'),V);save();
  }
  ['tons','price'].forEach(k=>q('#bdisc-'+k).addEventListener('input',e=>{V[k]=+e.target.value;draw(k)}));
  draw();
};

/* 5 · Does the project beat NSTX's 12% hurdle? (pre-tax cash savings, as the class examples work) */
TOOLS.capbar=function(el){
  const PRE={billet:{lab:'Billet unloading: $850,000',cost:850000,flows:Array(10).fill(223310),note:'$2.74 a ton × 81,500 tons = $223,310 a year for 10 years. The class’s IRR template shows 22.83%; this simpler math lands within a tenth of a point.'},
             dryer:{lab:'Air compressor dryers: $354,000',cost:354000,flows:[164000,122000,122000,122000,79000,122000,122000,122000,122000,79000],note:'The class’s savings: $164,000 in year 1, $122,000 a year after, $79,000 in years 5 and 10 when the desiccant is changed.'}};
  const V=Object.assign({p:'billet',cost:850000,ben:223310,life:10,hurdle:12},toolS('bcap'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Does the project beat the 12% hurdle?</h4><p class="muted" style="margin:0">NSTX’s hurdle is 12%. Pick one of the class’s projects or enter your own savings. The tool works on yearly cash savings before tax, the way the class examples do.</p>'
   +'<div class="tlevers" role="group" aria-label="Class projects"><span class="tlab">Class projects:</span>'+Object.entries(PRE).map(([k,p])=>'<button type="button" class="btn ghost sm" data-p="'+k+'">'+p.lab+'</button>').join('')+'<button type="button" class="btn ghost sm" data-p="own">My own</button></div>'
   +'<div class="tgrid">'+numIn('bcap-cost','What it costs ($)',1000,'Spent up front')+numIn('bcap-ben','Savings a year ($)',1000,'Used for "My own" (the class projects use their own year-by-year savings)')+slider('bcap-life','Years of savings',1,20,1,'For "My own"')+slider('bcap-hurdle','Hurdle rate',5,30,1,'NSTX: 12%')+'</div>'
   +'<div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  const flows=()=>V.p&&PRE[V.p]?PRE[V.p].flows:Array(V.life).fill(+V.ben||0);
  const npv=(cf,r)=>cf.reduce((a,c,i)=>a+c/Math.pow(1+r,i+1),0)-V.cost;
  function irr(cf){if(!(V.cost>0)||cf.reduce((a,c)=>a+c,0)<=V.cost)return null;let lo=-0.99,hi=20;for(let i=0;i<200;i++){const m=(lo+hi)/2;if(npv(cf,m)>0)lo=m;else hi=m}return (lo+hi)/2}
  function payback(cf){let cum=0;for(let t=0;t<cf.length;t++){if(cum+cf[t]>=V.cost)return t+(V.cost-cum)/cf[t];cum+=cf[t]}return null}
  function draw(src){
    if(V.p&&PRE[V.p])V.cost=PRE[V.p].cost;
    ['cost','ben'].forEach(k=>{if(src!==k)q('#bcap-'+k).value=V[k]});q('#bcap-life').value=V.life;q('#bcap-life-o').textContent=V.life+' years';q('#bcap-hurdle').value=V.hurdle;q('#bcap-hurdle-o').textContent=V.hurdle+'%';
    el.querySelectorAll('[data-p]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.p===(V.p||'own'))));
    const cf=flows(),h=V.hurdle/100,r=irr(cf),n=npv(cf,h),pb=payback(cf);
    q('.tout').innerHTML=tk('IRR',r===null?'None':pct1(r),r===null||r<h)+tk('Payback',pb===null?'Never':(Math.round(pb*10)/10).toFixed(1)+' years',pb===null)+tk('NPV at '+V.hurdle+'%',(n>=0?'+':'')+usd0(n),n<0)+tk('Years of savings',cf.length);
    q('.tmsg').textContent=(r===null||r<h?'It doesn’t beat the '+V.hurdle+'% hurdle'+(r===null?': it never earns back its cost.':' (IRR '+pct1(r)+').'):'It beats the '+V.hurdle+'% hurdle: an IRR of '+pct1(r)+', and '+usd0(n)+' of value on top of earning '+V.hurdle+'%.')+(V.p&&PRE[V.p]?' '+PRE[V.p].note:'')+' Safety projects don’t need an IRR.';
    Object.assign(toolS('bcap'),V);save();
  }
  el.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{V.p=b.dataset.p==='own'?'':b.dataset.p;draw()});
  ['cost','ben'].forEach(k=>q('#bcap-'+k).addEventListener('input',e=>{V[k]=+e.target.value;V.p='';draw(k)}));
  q('#bcap-life').addEventListener('input',e=>{V.life=+e.target.value;V.p='';draw()});q('#bcap-hurdle').addEventListener('input',e=>{V.hurdle=+e.target.value;draw()});
  draw();
};

/* 6 · Metal margin */
TOOLS.mmbar=function(el){
  const BASE={asp:715.90,scrap:350.34},V=Object.assign({},BASE,toolS('bmm'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Metal margin: selling price minus scrap</h4><p class="muted" style="margin:0">It starts with the class example: $715.90 average selling price and $350.34 scrap. Change either one, or pull a lever.</p>'
   +'<div class="tgrid">'+numIn('bmm-asp','Average selling price ($ a ton)',0.01,'From the OA or the Profit Cube')+numIn('bmm-scrap','Scrap cost ($ a ton)',0.01,'From the OA or the trial balance')+'</div>'
   +'<div class="tlevers"><button type="button" class="btn sm" data-lv="s+">Scrap up $10</button><button type="button" class="btn sm" data-lv="a+">Price up $10</button><button type="button" class="btn ghost sm" data-lv="reset">Reset</button></div><div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  function draw(src){['asp','scrap'].forEach(k=>{if(src!==k)q('#bmm-'+k).value=V[k]});
    const mm=V.asp-V.scrap;q('.tout').innerHTML=tk('Metal margin',usd2(mm)+' a ton',mm<0)+tk('Scrap share of the price',V.asp>0?pct1(V.scrap/V.asp):'—');
    q('.tmsg').textContent='Power, alloys, rolls, payroll and maintenance all come out of the metal margin. A $10 move in scrap or price moves it by the same $10 on every ton.';
    Object.assign(toolS('bmm'),V);save()}
  ['asp','scrap'].forEach(k=>q('#bmm-'+k).addEventListener('input',e=>{V[k]=+e.target.value;draw(k)}));
  el.querySelectorAll('[data-lv]').forEach(b=>b.onclick=()=>{const k=b.dataset.lv;if(k==='reset')Object.assign(V,BASE);if(k==='s+')V.scrap=Math.round((V.scrap+10)*100)/100;if(k==='a+')V.asp=Math.round((V.asp+10)*100)/100;draw()});
  draw();
};

/* 7 · Per ton vs per rolling hour (Profit Cube product classes) */
TOOLS.hourbar=function(el){
  const ROWS=[['Rebar',170,18158],['MBQ (merchant bar)',368,30619],['SBQ',172,13776],['  MBQ · equal angles',345,27035],['  MBQ · flats',356,30884],['  MBQ · channels',407,33916],['  MBQ · unequal angles',435,35903],['  MBQ · rounds',413,31913]];
  const V=Object.assign({h:10},toolS('bhour'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Per ton or per rolling hour?</h4><p class="muted" style="margin:0">The Profit Cube’s product classes for a full year. Tons an hour is implied: MOV per hour ÷ MOV per ton. Pick how many open rolling hours you have and compare.</p>'
   +'<div class="tgrid">'+slider('bhour-h','Open rolling hours',1,24,1,'Hours on the mill you can sell')+'</div><div class="tbwrap"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  function draw(){q('#bhour-h').value=V.h;q('#bhour-h-o').textContent=V.h+(V.h===1?' hour':' hours');
    const best=ROWS.slice(0,3).slice().sort((a,b)=>b[2]-a[2])[0],bestT=ROWS.slice(0,3).slice().sort((a,b)=>b[1]-a[1])[0];
    q('.tbwrap').innerHTML='<table class="t"><tr><th>Product</th><th class="num">MOV a ton</th><th class="num">MOV a rolling hour</th><th class="num">Tons an hour (implied)</th><th class="num">MOV in '+V.h+' h</th></tr>'
      +ROWS.map(([n,t,hr])=>'<tr><td>'+n.trim()+'</td><td class="num">'+usd0(t)+'</td><td class="num">'+usd0(hr)+'</td><td class="num">'+(hr/t).toFixed(1)+'</td><td class="num"><b>'+usd0(hr*V.h)+'</b></td></tr>').join('')+'</table>';
    q('.tmsg').textContent='Per ton, '+bestT[0]+' leads ('+usd0(bestT[1])+'). Per hour, '+best[0]+' leads ('+usd0(best[2])+'). SBQ earns $2 a ton more than rebar but $4,382 less every rolling hour: when the mill is full, the hour is what we sell.';
    Object.assign(toolS('bhour'),V);save()}
  q('#bhour-h').addEventListener('input',e=>{V.h=+e.target.value;draw()});
  draw();
};

/* 8 · ROA = DC ÷ assets (example numbers) */
TOOLS.roabar=function(el){
  const BASE={dc:50,assets:250},V=Object.assign({},BASE,toolS('broa'));
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Division ROA = DC ÷ assets</h4><p class="muted" style="margin:0">Example numbers, not NSTX’s: $50 million of DC a year on $250 million of assets. Pull a lever to see which way ROA moves.</p>'
   +'<div class="tgrid">'+numIn('broa-dc','DC a year ($ millions)',1,'Division contribution')+numIn('broa-assets','Assets ($ millions)',1,'What the division carries')+'</div>'
   +'<div class="tlevers"><button type="button" class="btn sm" data-lv="earn">Earn more: +$2M DC</button><button type="button" class="btn sm" data-lv="carry">Carry less: −$10M inventory</button><button type="button" class="btn sm" data-lv="cea">New CEA: +$5M assets, +$0.6M DC a year</button><button type="button" class="btn ghost sm" data-lv="reset">Reset</button></div><div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);let msg='';
  function draw(src){['dc','assets'].forEach(k=>{if(src!==k)q('#broa-'+k).value=V[k]});
    const r=V.assets>0?V.dc/V.assets:null;q('.tout').innerHTML=tk('ROA',r==null?'—':pct1(r),r!=null&&r<0)+tk('DC',usd0(V.dc*1e6))+tk('Assets',usd0(V.assets*1e6));
    q('.tmsg').textContent=msg||'Assets up, ROA down; assets down (depreciating, or carrying less), ROA up. A new project helps ROA only if its DC grows faster than the assets it adds.';msg='';
    Object.assign(toolS('broa'),V);save()}
  ['dc','assets'].forEach(k=>q('#broa-'+k).addEventListener('input',e=>{V[k]=+e.target.value;draw(k)}));
  el.querySelectorAll('[data-lv]').forEach(b=>b.onclick=()=>{const k=b.dataset.lv,before=V.assets>0?V.dc/V.assets:0;
    if(k==='reset')Object.assign(V,BASE);if(k==='earn')V.dc+=2;if(k==='carry')V.assets=Math.max(1,V.assets-10);if(k==='cea'){V.assets+=5;V.dc=Math.round((V.dc+0.6)*10)/10}
    const after=V.assets>0?V.dc/V.assets:0;if(k!=='reset')msg='ROA moved from '+pct1(before)+' to '+pct1(after)+'.'+(k==='cea'?' This one returns 12% on its own ($0.6M on $5M), so it pulls ROA toward 12%.':'');draw()});
  draw();
};
/* 9 · Should we buy it? Payback and NSTX's 12% hurdle (examples are made up) */
TOOLS.paybar=function(el){
  const PRE=[['up','$30,000 upgrade that saves $5,000 a month',{cost:30000,save:5000,life:5,safe:false}],
             ['rb','$8,000 rebuild that saves $400 a month',{cost:8000,save:400,life:5,safe:false}],
             ['big','$120,000 project that saves $2,500 a month',{cost:120000,save:2500,life:10,safe:false}],
             ['sg','$6,000 safety guard, no savings',{cost:6000,save:0,life:10,safe:true}]];
  const V=Object.assign({},PRE[0][2],toolS('bpb')),H=0.12;
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Should we buy it?</h4><p class="muted" style="margin:0">Enter what a purchase costs and what it would save a month, or pick a made-up example. See its payback, and its IRR against NSTX’s 12% hurdle.</p>'
   +'<div class="tlevers" role="group" aria-label="Examples">'+PRE.map(p=>'<button type="button" class="btn ghost sm" data-pb="'+p[0]+'">'+p[1]+'</button>').join('')+'</div>'
   +'<div class="tgrid">'+numIn('bpb-cost','What it costs ($)',100,'Price, freight and installation')+numIn('bpb-save','What it saves a month ($)',50,'Lower costs, less energy, fewer delays')+'</div>'
   +'<div class="tgrid">'+slider('bpb-life','How long it will last',1,20,1,'Its useful life (production equipment: 12 years)')
   +'<div class="tchk"><label for="bpb-safe"><input type="checkbox" id="bpb-safe">It makes us safer</label><div class="muted">NSTX: safety projects don’t require an IRR</div></div></div>'
   +'<div class="tout"></div><div class="tmsg" aria-live="polite"></div>';
  const q=s=>el.querySelector(s);
  const npv=(r,yr)=>{let v=-V.cost;for(let t=1;t<=V.life;t++)v+=yr/Math.pow(1+r,t);return v};
  const irr=yr=>{if(!(V.cost>0)||yr*V.life<=V.cost)return null;let lo=-0.99,hi=20;for(let i=0;i<200;i++){const m=(lo+hi)/2;if(npv(m,yr)>0)lo=m;else hi=m}return (lo+hi)/2};
  function draw(src){
    if(src!=='cost')q('#bpb-cost').value=V.cost;if(src!=='save')q('#bpb-save').value=V.save;
    q('#bpb-life').value=V.life;q('#bpb-life-o').textContent=V.life+(V.life===1?' year':' years');q('#bpb-safe').checked=!!V.safe;
    el.querySelectorAll('[data-pb]').forEach(b=>{const p=PRE.find(x=>x[0]===b.dataset.pb);b.setAttribute('aria-pressed',String(!!p&&V.cost===p[2].cost&&V.save===p[2].save&&V.life===p[2].life&&!!V.safe===p[2].safe))});
    const yr=V.save*12,pay=V.save>0?V.cost/V.save:Infinity,gain=yr*V.life-V.cost,r=irr(yr);
    const payTxt=!(V.cost>0)?'—':!isFinite(pay)?'Never':pay<1?'Under a month':pay<24?(Math.round(pay*10)/10).toLocaleString('en-US')+' months':(Math.round(pay/12*10)/10).toLocaleString('en-US')+' years';
    q('.tout').innerHTML=tk('Simple payback',payTxt)+tk('IRR over its life',r==null?'None':r>=19.99?'Over 1,000%':pct1(r),r==null||r<H)+tk('Net gain over its life',usd0(gain),gain<0);
    const cap=V.cost>50000?' At over $50,000 with a life over a year, it’s capital: it needs a CEA.':'';let msg;
    if(!(V.cost>0))msg='Enter what the purchase costs.';
    else if(V.safe)msg=(V.save>0?'It makes us safer, and it pays back in '+payTxt.toLowerCase()+'. ':'It makes us safer. ')+'Safety projects don’t require an IRR at NSTX, so the case rests on safety. Still get three quotes when you can.'+cap;
    else if(!(V.save>0))msg='With no savings, it never pays back. It needs another reason: safety, or because we have to have it to make steel.';
    else if(r==null)msg='It won’t pay back before it wears out: '+payTxt.toLowerCase()+' to pay back, against a '+V.life+'-year life. Don’t buy it for the savings.';
    else if(r>=H)msg='It pays back in '+payTxt.toLowerCase()+' and earns an IRR of '+(r>=19.99?'over 1,000%':pct1(r))+' over its '+V.life+'-year life, so it clears NSTX’s 12% hurdle. A measurable payback like this only helps approval.'+cap;
    else msg='It pays back in '+payTxt.toLowerCase()+', but its IRR over a '+V.life+'-year life is '+pct1(r)+', under NSTX’s 12% hurdle. Look for a cheaper option or a bigger saving.'+cap;
    q('.tmsg').textContent=msg;
    Object.assign(toolS('bpb'),V);save();
  }
  ['cost','save'].forEach(k=>q('#bpb-'+k).addEventListener('input',e=>{const v=parseFloat(e.target.value);V[k]=isFinite(v)&&v>=0?v:0;draw(k)}));
  q('#bpb-life').addEventListener('input',e=>{V.life=+e.target.value;draw()});
  q('#bpb-safe').addEventListener('change',e=>{V.safe=e.target.checked;draw()});
  el.querySelectorAll('[data-pb]').forEach(b=>b.onclick=()=>{const p=PRE.find(x=>x[0]===b.dataset.pb);if(p)Object.assign(V,p[2]);draw()});
  draw();
};
/* 10 · Operating, investing or financing? (bar mill events; Nucor-wide 2025 figures from its results release) */
TOOLS.cfsortbar=function(el){
  const ITEMS=[
    ['cust','A customer pays an invoice for rebar we shipped last month.','op','Operating. Collecting from customers is the biggest cash inflow from running the business. The revenue already counted last month, when the rebar shipped.'],
    ['scrap','We pay DJJ for scrap delivered to the yard.','op','Operating. Paying for materials is part of running the business. DJJ and sister divisions are paid right away.'],
    ['wages','We pay wages and the production bonus.','op','Operating. Paying teammates is part of running the business.'],
    ['drives','We pay for new mill drives for TX 2, which will run for 12 years.','inv','Investing. Buying a long-term asset is capital spending: $3.4 billion at Nucor in 2025.'],
    ['loader','We sell an old loader to an equipment dealer.','inv','Investing. Selling a long-term asset brings cash in through investing. Nucor got $45 million from selling plant and equipment in 2025.'],
    ['div','Nucor pays its quarterly dividend to shareholders.','fin','Financing. It’s cash paid to owners: $512 million of dividends in 2025.'],
    ['bond','Nucor sells bonds to investors to raise cash.','fin','Financing. Borrowing brings cash in from lenders: Nucor issued $1.2 billion of long-term debt in 2025.'],
    ['buy','Nucor buys back some of its own shares.','fin','Financing. It’s cash paid to owners: $700 million of buybacks in 2025.'],
    ['depr','A month’s depreciation on TX 2’s mill drives is recorded: $4,606 in a 4-week month.','none','No cash moves. Depreciation is an expense, but no cash goes out: the cash left when the drives were bought. That’s why the indirect method adds it back.'],
    ['ship','A truckload of rebar ships to a customer on 0.5%/10 net 30 terms.','none','No cash moves yet. The revenue counts at shipment confirmation, but the cash comes when the customer pays. Until then it’s a receivable, which is why growing receivables reduce operating cash flow.']];
  const NAME={op:'Operating',inv:'Investing',fin:'Financing',none:'No cash moves'},KEYS=['op','inv','fin','none'],A=toolS('bcfs');
  el.innerHTML='<div class="eyebrow">Try it</div><h4>Operating, investing or financing?</h4><p class="muted" style="margin:0">Every movement of cash lands in one of the three sections of the statement of cash flows, and some events move no cash at all. Where does each one go?</p><div class="srt"></div><div class="capactions"><span class="tscore" aria-live="polite"></span><button type="button" class="btn ghost sm" data-sreset>Start over</button></div>';
  const box=el.querySelector('.srt');
  box.innerHTML=ITEMS.map(it=>'<div class="row" data-id="'+it[0]+'"><b>'+esc(it[1])+'</b><div class="opts" role="group" aria-label="'+esc(it[1])+'">'+KEYS.map(k=>'<button type="button" data-k="'+k+'">'+NAME[k]+'</button>').join('')+'</div><div class="why"></div></div>').join('');
  function paint(){
    let ok=0,n=0;
    ITEMS.forEach(it=>{const row=box.querySelector('[data-id="'+it[0]+'"]'),ch=A[it[0]],good=ch===it[2];
      row.querySelectorAll('button').forEach(b=>{b.className='';b.disabled=!!ch;if(ch){if(b.dataset.k===it[2])b.className='ok';else if(b.dataset.k===ch)b.className='bad'}});
      row.querySelector('.why').innerHTML=ch?'<span class="verd '+(good?'ok':'bad')+'">'+(good?'✓ Right.':'✗ Not quite.')+'</span> '+esc(it[3]):'';
      if(ch){n++;if(good)ok++}});
    el.querySelector('.tscore').textContent=n?ok+' of '+n+' right'+(n<ITEMS.length?' · '+(ITEMS.length-n)+' to go':' · all done'):ITEMS.length+' events to sort';
  }
  box.addEventListener('click',e=>{const b=e.target.closest('button[data-k]');if(!b||b.disabled)return;const id=b.closest('.row').dataset.id;A[id]=b.dataset.k;save();paint()});
  el.querySelector('[data-sreset]').onclick=()=>{Object.keys(A).forEach(k=>delete A[k]);save();paint()};
  paint();
};
})();
