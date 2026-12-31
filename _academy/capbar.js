/* Bar Mill capstone engine (BA101 Bar Mill edition). make_academy.py wraps this in CAPMODS['bar'], with CAP set to the
   course's capstone data. The reference model in the Bar Mill build (capcheck.py) re-computes every plan; keep both in step. */
const capS=()=>{const s=(S.cap=S.cap||{});if(!Array.isArray(s.tries))s.tries=[];return s};
const money=v=>(v<-0.5?'−$':'$')+Math.round(Math.abs(v)).toLocaleString('en-US');
const moneyM=(v,dp)=>(v<0&&Math.abs(v)>=5e3?'−$':'$')+(Math.abs(v)/1e6).toFixed(dp==null?2:dp)+'M';
const sgnM=v=>(v>=5e3?'+':'')+moneyM(v);
const pct1=v=>(v*100).toFixed(1)+'%';
const num=v=>Math.round(v).toLocaleString('en-US');
const usd0=v=>(v<0?'−$':'$')+Math.abs(v).toLocaleString('en-US');
const usd2=v=>(v<0?'−$':'$')+Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const hrs=h=>{const x=Math.round(h*10)/10;return (Number.isInteger(x)?x:x.toFixed(1))+(x===1?' hour':' hours')};
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const capKeys=()=>Object.keys(CAP.params.orders);
const movOf=k=>{const o=CAP.params.orders[k];return o.price-o.var-(o.feq||0)};
function capLoad(ids){const P=CAP.params;let t=0,h=0;ids.forEach(k=>{const o=P.orders[k];t+=o.tons;if(o.rate)h+=o.tons/o.rate});return {tons:t,hours:h}}
// a submitted or saved plan is complete, valid and fits the open melt tons and rolling hours
function capOk(d){
  if(!d||!Array.isArray(d.orders))return false;
  const P=CAP.params,K=capKeys();
  if(d.orders.some(k=>!K.includes(k))||new Set(d.orders).size!==d.orders.length)return false;
  if(d.orders.includes('F')?!['normal','cia'].includes(d.terms):d.terms!=null)return false;
  if(typeof d.scrap!=='string'||!own(P.scrap.opts,d.scrap)||!['slow','fix','bypass'].includes(d.delay)||![0,1,2].includes(d.spare)||!['billet','speed','none'].includes(d.cap))return false;
  const ld=capLoad(d.orders);return ld.tons<=P.openTons+1e-9&&ld.hours<=P.openHours+1e-9;
}
const capViu=k=>{const o=CAP.params.scrap.opts[k];return (o.gt*2000/2240+o.proc)/o.yield};
const capSlowLost=()=>{const D=CAP.params.delay;return D.toChange/(D.rate*D.slow)-D.toChange/D.rate};
function capNPV(c,r,ben){const C=CAP.params.cap;if(r==null)r=C.hurdle;const b=ben==null?c.ben:ben;let v=-c.cost;for(let t=1;t<=C.years;t++)v+=b/Math.pow(1+r,t);return v}
function capIRR(c,ben){let lo=-0.99,hi=10;for(let i=0;i<200;i++){const m=(lo+hi)/2;if(capNPV(c,m,ben)>0)lo=m;else hi=m}return (lo+hi)/2}
// one month's plan -> DC, ROA, DSO and the pieces behind them
function capPlan(d){
  const P=CAP.params,mo=P.motor,dl=P.delay;
  const booked=d.orders.slice().sort().map(k=>{const o=Object.assign({id:k},P.orders[k]);if(k==='F'){if(d.terms==='cia'){o.price=P.F.ciaPrice;o.pay=0}else o.pay=P.F.normalPay}o.mov=o.price-o.var-(o.feq||0);o.hrs=o.rate?o.tons/o.rate:0;o.movHr=o.rate?o.mov*o.rate:null;return o});
  const tons=booked.reduce((a,o)=>a+o.tons,0),hours=booked.reduce((a,o)=>a+o.hrs,0),slack=P.openHours-hours;
  // lost rolling hours come out of slack first, then the lowest MOV-per-hour spot orders, then the booked rollings
  const cut=booked.filter(o=>o.rate).sort((a,b)=>a.movHr-b.movHr||(a.id<b.id?-1:1)).map(o=>({h:o.hrs,v:o.movHr,id:o.id}))
    .concat(P.contracts.filter(c=>c.rate).map(c=>({h:c.tons/c.rate,v:c.mov*c.rate,id:c.id})).sort((a,b)=>a.v-b.v||(a.id<b.id?-1:1)));
  const L=h=>{let lt=Math.max(0,h-slack),v=0;for(const c of cut){if(lt<=0)break;const x=Math.min(lt,c.h);v+=x*c.v;lt-=x}return v};
  const p=mo.p,M=d.spare>=1?mo.spare:mo.noSpare;let lost,damage=0,restart=0;
  if(d.delay==='bypass'){const q=dl.cobbleP,B=dl.cobbleH;lost=(1-q)*(1-p)*L(0)+(1-q)*p*L(M)+q*(1-p)*L(B)+q*p*L(B+M);damage=q*dl.cobbleCost}
  else{const D=d.delay==='slow'?capSlowLost():dl.fixH;lost=(1-p)*L(D)+p*L(D+M);if(d.delay==='fix')restart=dl.restart}
  const carry=d.spare*mo.price*mo.carry/12,viu=capViu(d.scrap),scrap=(P.scrap.plan-viu)*P.scrap.tons;
  const baddebt=d.orders.includes('F')&&d.terms==='normal'?P.F.default*P.orders.F.tons*P.orders.F.price:0;
  const kmov=P.contracts.reduce((a,c)=>a+c.tons*c.mov,0),newmov=booked.reduce((a,o)=>a+o.tons*o.mov,0);
  const dc=kmov+newmov+scrap-lost-damage-restart-carry-baddebt-P.fixed;
  const rev=P.contracts.reduce((a,c)=>a+c.tons*c.price,0)+booked.reduce((a,o)=>a+o.tons*o.price,0);
  const newar=booked.reduce((a,o)=>a+o.tons*o.price*o.pay/30,0),ar=P.contracts.reduce((a,c)=>a+c.tons*c.price*c.pay/30,0)+newar;
  const assets=P.assets+newar+d.spare*mo.price,pc=d.cap==='none'?null:P.cap[d.cap];
  return {d,booked,tons,hours,slack,lost,damage,restart,carry,viu,scrap,baddebt,kmov,newmov,dc,rev,ar,newar,assets,
    dso:ar/(rev/30),roa:12*dc/assets,capnpv:pc?capNPV(pc):0,safe:d.delay!=='bypass',hourVal:cut[0].v,hourId:cut[0].id};
}
function capLab(id,v){const q=CAP.decisions.find(x=>x.id===id),o=q&&q.opts.find(o=>String(o[0])===String(v));return o?o[2]:''}
function capList(a){return a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a[a.length-1]}
function capSummary(d){
  const ord=d.orders.length?'Orders '+capList(d.orders.map(k=>k==='F'?'F ('+capLab('terms',d.terms)+')':k)):'No new orders';
  return [ord,capLab('scrap',d.scrap),capLab('delay',d.delay),capLab('spare',d.spare),capLab('cap',d.cap)].join(' · ');
}
const HURDLE=()=>Math.round(CAP.params.cap.hurdle*100)+'%';
function capVerdict(r,mr){
  const d=r.d,gap=mr.dc-r.dc,P=CAP.params,B=P.orders.B;
  if(!r.safe)return ['bad','✕','Unsafe: you overrode a safety interlock to keep rolling.','Engineering put the chance of a cobble at the stacker at '+Math.round(P.delay.cobbleP*100)+'%, with people working nearby. No margin is worth that risk'+(gap<0?'. The plan only looks '+money(-gap)+' better on paper because the math leaves the people out.':'.')];
  if(d.orders.includes('F')&&d.terms==='normal')return ['bad','✕','Customer F on open terms is expected to cost more than it earns.','The expected bad debt ('+money(r.baddebt)+') is bigger than the order’s MOV, and DSO rises to '+r.dso.toFixed(1)+' days. Cash in advance protects both.'];
  if(d.orders.includes('B'))return ['warn','!','Order B loses money on every ton.','It fills '+num(B.tons)+' tons and '+hrs(B.tons/B.rate)+' of rolling but loses '+money(B.var-B.price)+' of MOV on each ton. A full mill isn’t the goal; DC is.'];
  if(d.cap==='speed')return ['warn','!','The speed-up doesn’t clear the '+HURDLE()+' hurdle.','Engineering’s case values every extra ton at the mill’s average MOV. At the volumes sales can sell, its NPV is '+sgnM(r.capnpv)+'.'];
  if(gap<=1)return d.cap==='billet'?['ok','✓','Strong month. Your plan matches the model decision.','Safe, with the best DC and ROA available, and a project that clears the hurdle.']
    :['ok','✓','Strong month, with one miss: the capital call.','Your DC matches the model, but the billet unloading change clears the hurdle on savings we already pay for (NPV '+sgnM(capNPV(P.cap.billet))+').'];
  if(gap<=15e4)return ['ok','✓','Solid month: safe and close to the best.','The model plan earns '+money(gap)+' more DC. See why below.'];
  if(gap<=7e5)return ['warn','!','Safe, but you left money on the table.','The model plan earns '+money(gap)+' more DC this month. The list below shows which calls cost the most.'];
  return ['bad','✕','Safe, but well short of what the month could earn.','The model plan earns '+money(gap)+' more DC. The list below shows which calls cost the most.'];
}
function capTile(c,k,v,st,sub,txt){return '<div class="captile '+c+'"><div class="k">'+esc(k)+'</div><b'+(txt?' class="txt"':'')+'>'+esc(v)+'</b><div class="st">'+{ok:'✓ ',warn:'! ',bad:'✕ '}[c]+esc(st)+'</div><div class="sub">'+esc(sub)+'</div></div>'}
function capTiles(r,mr){
  const P=CAP.params,d=r.d,gap=mr.dc-r.dc,rg=mr.roa-r.roa,Bt=P.cap.billet,hk='Capital: NPV at '+HURDLE(),dl=P.delay;
  let h=r.safe?capTile(gap<=15e4?'ok':gap<=7e5?'warn':'bad','DC this month',moneyM(r.dc),gap<=1?'Best available':gap<=15e4?'Close to the best':gap<=7e5?'Leaves money on the table':'Well below the best',gap<=1?'What the month adds after all fixed costs':'The model plan earns '+moneyM(mr.dc))
    :capTile('warn','DC this month',moneyM(r.dc),'On paper only','It treats a '+Math.round(dl.cobbleP*100)+'% chance of a cobble as just money');
  h+=capTile(!r.safe?'warn':rg<=0.005?'ok':rg<=0.02?'warn':'bad','ROA, if every month ran like this',pct1(r.roa),!r.safe?'On paper only':rg<=0.005?'At or near the best':rg<=0.02?'A little below the best':'Well below the best','DC × 12 ÷ assets · model plan: '+pct1(mr.roa));
  h+=capTile(r.dso<=P.target.dso?'ok':r.dso<=P.target.dso+2?'warn':'bad','DSO',r.dso.toFixed(1)+' days',r.dso<=P.target.dso?'Within net '+P.target.dso+' terms':r.dso<=P.target.dso+2?'Just over our terms':'Well over our terms','A/R '+moneyM(r.ar,1)+' ÷ '+moneyM(r.rev/30)+' of sales a day');
  h+=d.delay==='bypass'?capTile('bad','Safety','Interlock overridden','Unsafe','A '+Math.round(dl.cobbleP*100)+'% chance of a cobble, with people nearby',true)
    :capTile('ok','Safety',d.delay==='fix'?'Fixed it now':'Ran at 75%','Safe',d.delay==='fix'?hrs(dl.fixH)+' down and '+money(dl.restart)+' to restart':hrs(capSlowLost())+' of rolling lost to the slower rate, no restart cost',true);
  h+=d.cap==='billet'?capTile('ok',hk,sgnM(r.capnpv),'Clears the hurdle','Billet unloading · IRR about '+pct1(capIRR(Bt)))
    :d.cap==='speed'?capTile('bad',hk,sgnM(r.capnpv),'Fails the hurdle','At sales’ volumes. Engineering’s case said '+sgnM(capNPV(P.cap.speed,null,P.cap.speed.claim)))
    :capTile('warn',hk,'$0','Passed on a good project','The billet unloading change is worth '+sgnM(capNPV(Bt))+' at '+HURDLE());
  return h;
}
function capDrivers(r){
  const P=CAP.params,d=r.d,L=[],has=k=>d.orders.includes(k),O=P.orders,full=r.slack<=0.5,dl=P.delay;
  const rolled=d.orders.filter(k=>O[k].rate),best=CAP.model.d.orders.filter(k=>O[k].rate);
  L.push(d.orders.length?'You booked '+capList(d.orders)+': '+num(r.tons)+' of the '+num(P.openTons)+' open melt tons and '+hrs(r.hours)+' of the '+P.openHours+' open rolling hours, '+(full?'so the roll mills are full.':'leaving '+hrs(r.slack)+' of rolling open.')+' New MOV: '+money(r.newmov)+'.'
    :'You booked no new orders, so the roll mills have '+hrs(r.slack)+' with nothing to roll, and DC rests on the booked tons alone.');
  if(has('B'))L.push('Order B lost '+money(-O.B.tons*movOf('B'))+' of MOV: '+money(-movOf('B'))+' on every ton, and it took '+hrs(O.B.tons/O.B.rate)+' of rolling from orders that make money.');
  const mvh=k=>(k==='F'&&d.terms==='cia'?P.F.ciaPrice-O.F.var:movOf(k))*O[k].rate;
  const bestMov=best.reduce((a,k)=>a+O[k].tons*(k==='F'?P.F.ciaPrice-O.F.var:movOf(k)),0),bestH=best.reduce((a,k)=>a+O[k].tons/O[k].rate,0);
  const myRolled=rolled.filter(k=>k!=='B'),myMov=myRolled.reduce((a,k)=>a+O[k].tons*(k==='F'&&d.terms==='cia'?P.F.ciaPrice-O.F.var:movOf(k)),0);
  if(myRolled.slice().sort().join()!==best.slice().sort().join())L.push((myRolled.length?'Your rolled orders ('+capList(myRolled)+') earn '+money(myMov)+' of MOV. ':'You booked no rolled orders that make money. ')+'Ranked by MOV per rolling hour, '+capList(best)+' fit in '+hrs(bestH)+' and earn '+money(bestMov)+'.');
  if(has('D'))L.push('Order D earns '+money(movOf('D')-movOf('A'))+' a ton more than A but '+money(mvh('A')-mvh('D'))+' less every rolling hour: when the mills are full, the hour is what we sell.');
  if(has('E'))L.push('Freight equalization on Order E cost '+usd2(O.E.feq)+' a ton ('+money(O.E.feq*O.E.tons)+' in all), and E still earned '+money(mvh('E'))+' a rolling hour.');
  else L.push('You passed on Order E. Even after '+usd2(O.E.feq)+' a ton of freight equalization, it earns '+money(mvh('E'))+' a rolling hour, more than any order except C.');
  const meltLeft=P.openTons-r.tons;
  if(has('G'))L.push('Order G’s billets used '+num(O.G.tons)+' melt tons and no rolling hours: '+money(O.G.tons*movOf('G'))+' of MOV, paid right away by a sister division.');
  else L.push(meltLeft>=O.G.tons?'You left '+num(meltLeft)+' melt tons open. Order G’s billets would have added '+money(O.G.tons*movOf('G'))+' without using a single rolling hour.':'You passed on Order G. Its billets add '+money(O.G.tons*movOf('G'))+' of MOV without using rolling hours, if the melt tons are there.');
  if(has('F'))L.push(d.terms==='cia'?'Customer F for cash in advance: '+money(O.F.tons*(P.F.ciaPrice-O.F.var))+' of MOV, with no bad-debt risk and no receivable, because the cash arrives before the steel ships.'
    :'Customer F on open terms: '+money(O.F.tons*movOf('F'))+' of MOV, but accounting reserves '+money(r.baddebt)+' for expected bad debt, and receivables grow by '+moneyM(O.F.tons*O.F.price*P.F.normalPay/30,1)+'.');
  else L.push('You passed on Customer F. That’s safe, but for cash in advance F would have added '+money(O.F.tons*(P.F.ciaPrice-O.F.var))+' of MOV with no credit risk.');
  L.push(P.scrap.opts[d.scrap].name+': '+usd2(r.viu)+' a net ton of liquid steel against the '+usd2(P.scrap.plan)+' plan, '+(r.scrap>=0?'saving ':'costing ')+money(Math.abs(r.scrap))+' on '+num(P.scrap.tons)+' net tons.');
  if(d.delay==='bypass')L.push('You overrode the interlock. On paper, the expected cost is '+money(r.lost+r.damage)+': lost MOV plus a '+Math.round(dl.cobbleP*100)+'% chance of '+money(dl.cobbleCost)+' of damage. That number leaves out the people standing next to the stacker.');
  else{const D=d.delay==='slow'?capSlowLost():dl.fixH,hv=r.hourVal;L.push((d.delay==='fix'?'You fixed it now: '+hrs(D)+' down and '+money(dl.restart)+' to restart. ':'You ran at 75% until the size change: '+hrs(D)+' of rolling lost to the slower rate, with no restart cost. ')
    +(r.slack>=D?'Your '+hrs(r.slack)+' of open rolling absorbed the lost time'+(d.delay==='fix'?', so the restart cost bought nothing.':'.'):hv<0?'Lost hours come off Order B first, which loses money on every ton.':full?'With the mills full, each lost hour cost '+money(hv)+', the MOV an hour of your lowest-earning rolled order.':'Your open rolling covered the first '+hrs(r.slack)+'; after that, each hour cost '+money(hv)+'.'))}
  L.push(d.spare===0?'No spare motor: if it fails (1 in 20), the mill is down '+P.motor.noSpare+' hours instead of '+P.motor.spare+'.':d.spare===1?'One spare motor: '+money(r.carry)+' a month to carry, and a failure costs '+P.motor.spare+' hours instead of '+P.motor.noSpare+'.':'Two spare motors: '+money(r.carry)+' a month to carry and '+money(2*P.motor.price)+' of inventory. The second one adds no protection.');
  L.push(r.lost<-0.5?'Downtime would cut Order B first, and since B loses money on every ton, losing those tons actually helps: one more sign it shouldn’t be booked.':'Expected MOV lost to downtime this month, counting the motor risk: '+money(r.lost)+'.');
  return L;
}
function capCapTable(pick){
  const C=CAP.params.cap,rows=[['billet',C.billet.name,C.billet,null],['speed',C.speed.name+', at sales’ volumes',C.speed,null],['claim',C.speed.name+', engineering’s case',C.speed,C.speed.claim]];
  return '<h3>The capital math</h3><div class="tbwrap"><table class="t"><tr><th>Project</th><th>Savings or MOV a year</th><th>NPV at '+HURDLE()+'</th><th>IRR</th><th>Payback</th></tr>'
    +rows.map(([k,n,c,ben])=>{const b=ben==null?c.ben:ben,irr=capIRR(c,ben),mine=k===pick;return '<tr'+(mine?' class="mine"':'')+'><td><b>'+esc(n)+'</b>'+(mine?' <span class="muted">(your pick)</span>':'')+'</td><td class="num">'+money(b)+'</td><td class="num">'+sgnM(capNPV(c,null,ben))+'</td><td class="num">'+(irr>=0.995?'about 100%':pct1(irr))+'</td><td class="num">'+(c.cost/b).toFixed(1)+' years</td></tr>'}).join('')
    +'</table></div><p class="muted capfine">Yearly savings before tax for '+C.years+' years, like the class’s IRR examples. Payback is the cost divided by the yearly savings.</p>';
}
function capBuild(r){
  const P=CAP.params,d=r.d,row=(a,b,c,tot)=>'<tr'+(tot?' class="tot"':'')+'><td>'+(tot?'<b>'+esc(a)+'</b>':esc(a))+'</td><td>'+esc(b)+'</td><td class="num">'+(tot?'<b>'+c+'</b>':c)+'</td></tr>';
  let h='<h3>How your DC builds up</h3><div class="tbwrap"><table class="t"><tr><th>Line</th><th>How it’s figured</th><th>Amount</th></tr>';
  h+=row('Booked rollings and billet sales',num(P.bookedTons)+' t booked before the month',money(r.kmov));
  r.booked.forEach(o=>{h+=row('Order '+o.id+(o.id==='F'?' ('+capLab('terms',d.terms)+')':''),num(o.tons)+' t × '+usd2(o.mov).replace('.00','')+' MOV a ton'+(o.feq?' (after '+usd2(o.feq)+' of freight equalization)':''),money(o.tons*o.mov))});
  h+=row('Scrap against plan','('+usd2(P.scrap.plan)+' − '+usd2(r.viu)+') × '+num(P.scrap.tons)+' net tons of liquid steel',money(r.scrap));
  h+=row('Expected MOV lost to downtime','The stacker call and the motor risk',money(-r.lost));
  if(r.damage)h+=row('Expected cobble damage',Math.round(P.delay.cobbleP*100)+'% × '+money(P.delay.cobbleCost),money(-r.damage));
  if(r.restart)h+=row('Restart after the fix','Startup and first-bar yield loss',money(-r.restart));
  if(r.carry)h+=row('Carrying the spare'+(d.spare>1?'s':''),d.spare+' × '+money(P.motor.price)+' × '+Math.round(P.motor.carry*100)+'% ÷ 12',money(-r.carry));
  if(r.baddebt)h+=row('Reserve for Customer F’s bad debt',Math.round(P.F.default*100)+'% × '+num(P.orders.F.tons)+' t × '+usd0(P.orders.F.price),money(-r.baddebt));
  h+=row('Fixed costs','NSTX’s profit graph starting point',money(-P.fixed));
  h+=row('DC this month','',money(r.dc),true)+'</table></div>';
  h+='<p class="capcalc"><b>ROA</b> = DC '+moneyM(r.dc)+' × 12 ÷ assets '+moneyM(r.assets,1)+' = <b>'+pct1(r.roa)+'</b></p>';
  h+='<p class="capcalc"><b>DSO</b> = A/R '+moneyM(r.ar,1)+' ÷ (sales '+moneyM(r.rev,1)+' ÷ 30) = <b>'+r.dso.toFixed(1)+' days</b></p>';
  h+='<p class="muted capfine">Assets are the '+moneyM(P.assets,0)+' starting figure plus the new orders’ receivables'+(d.spare?' and the spare motor'+(d.spare>1?'s':''):'')+'. Downtime and cobble lines are expected values.</p>';
  return h+capCapTable(d.cap);
}
function capLink(n,id){const s=CH[n]&&CH[n].sections.find(x=>x.id===id);return s?'<a class="chip" href="'+secHash(n,id)+'">'+(s.deep?'🔍 ':'')+esc(id)+' '+esc(s.title)+'</a>':''}
function capModel(r,mr){
  const M=CAP.model,P=CAP.params;
  let h='<div class="card capmodel"><p class="capone">'+esc(capSummary(M.d))+'</p><div class="captiles">'+capTiles(mr,mr)+'</div>';
  h+='<p><b>The case in one breath:</b> “'+esc(M.oneliner)+'”</p>';
  h+='<h3>Why, step by step</h3><ol class="capsteps">'+M.steps.map(s=>'<li><b>'+esc(s.h)+'.</b> '+esc(s.t)+'<div class="chips">'+s.links.map(l=>capLink(l[0],l[1])).join('')+'</div></li>').join('')+'</ol>';
  h+='<h3>Other defensible calls</h3><ul class="caplist">'+M.alts.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
  h+='<h3>Common traps</h3><ul class="caplist">'+M.traps.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
  if(r){
    const cell=x=>[moneyM(x.dc)+(x.safe?'':' (on paper)'),pct1(x.roa),x.dso.toFixed(1)+' days',x.safe?(x.d.delay==='fix'?'Safe: fixed it now':'Safe: ran at 75%'):'Unsafe: interlock overridden',x.d.cap==='none'?'No project':sgnM(x.capnpv)+' ('+capLab('cap',x.d.cap)+')'];
    const a=cell(r),b=cell(mr),lab=['DC this month','ROA (yearly rate)','DSO','Safety','Capital: NPV at '+HURDLE()];
    h+='<h3>Your plan next to the model</h3><div class="tbwrap"><table class="t"><tr><th></th><th>Your plan</th><th>Model plan</th></tr><tr><td><b>Plan</b></td><td>'+esc(capSummary(r.d))+'</td><td>'+esc(capSummary(M.d))+'</td></tr>'+lab.map((l,i)=>'<tr><td><b>'+esc(l)+'</b></td><td>'+esc(a[i])+'</td><td>'+esc(b[i])+'</td></tr>').join('')+'</table></div>';
    if(r.d.note)h+='<div class="capyour"><b>Your note to the GM:</b> “'+esc(r.d.note)+'” <span class="muted">Does it name the trade-offs the model case names: MOV per rolling hour, the melt shop, credit risk, safety and the hurdle rate?</span></div>';
  }
  return h+'<div class="discuss">💬 '+esc(CAP.discuss)+'</div></div>';
}
function capTbl(t){return (t.cap?'<div class="capcap">'+esc(t.cap)+'</div>':'')+'<div class="tbwrap"><table class="t"><tr>'+t.headers.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr>'+t.rows.map(r=>'<tr>'+r.map((c,i)=>i?'<td>'+esc(c)+'</td>':'<td><b>'+esc(c)+'</b></td>').join('')+'</tr>').join('')+'</table></div>'+(t.note?'<p class="muted capfine">'+esc(t.note)+'</p>':'')}
function capBlock(b){
  const P=CAP.params;
  if(b.t==='orders')return capTbl({cap:'This week’s spot orders',headers:['Order','Customer and product','Tons','Price a ton','Variable cost a ton','Rolling rate','Rolling hours','Usually pays in'],
    rows:capKeys().map(k=>{const o=P.orders[k];return [k,o.who,num(o.tons),usd0(o.price),usd0(o.var)+(o.feq?' + '+usd2(o.feq)+' freight':''),o.rate?o.rate+' t an hour':'Not rolled',o.rate?(Math.round(o.tons/o.rate*10)/10).toFixed(1):'—',k==='F'?'About '+P.F.normalPay+' days':o.pay?o.pay+' days':'Right away']})});
  if(b.t==='scrap')return capTbl({cap:'Scrap on offer (delivered)',headers:['Scrap','Price a gross ton','Processing a net ton','Metallic yield'],rows:Object.values(P.scrap.opts).map(o=>[o.name,usd0(o.gt),o.proc?usd0(o.proc):'None',Math.round(o.yield*100)+'%'])});
  if(b.t==='tbl')return capTbl(b);
  if(b.t==='p')return '<p>'+esc(b.x)+'</p>';
  if(b.t==='memo')return '<div class="capmail"><div class="hd"><div><b>From:</b> '+esc(b.from)+'</div><div><b>Subject:</b> '+esc(b.subject)+'</div></div><div class="bd">'+b.body.map(p=>'<p>'+esc(p)+'</p>').join('')+'</div></div>';
  return '';
}
function capQ(q,n,last){
  const P=CAP.params,head='<fieldset class="capq" data-q="'+q.id+'"><legend>'+n+'. '+esc(q.q)+'</legend>',hint='<div class="hint">'+esc(q.hint||'')+'</div></fieldset>';
  if(q.type==='check')return head+'<div class="capopts capord">'+capKeys().map(k=>{const o=P.orders[k];return '<label class="capopt"><input type="checkbox" name="orders" value="'+k+'"'+(last&&last.orders.includes(k)?' checked':'')+'><span><b>'+k+'</b> · '+num(o.tons)+' t of '+esc(o.product)+' at '+usd0(o.price)+(o.rate?' · '+(Math.round(o.tons/o.rate*10)/10).toFixed(1)+' rolling hours':' · no rolling')+'</span></label>'}).join('')+'</div>'
    +'<div class="capmeters"><div class="capmeter" id="cm-melt"><div class="lab"><b>Melt shop</b><span></span></div><div class="bar" aria-hidden="true"><i></i></div></div><div class="capmeter" id="cm-roll"><div class="lab"><b>Roll mills</b><span></span></div><div class="bar" aria-hidden="true"><i></i></div></div></div><div class="capover" role="status" aria-live="polite"></div>'+hint;
  return head+'<div class="capopts">'+q.opts.map(o=>'<label class="capopt"><input type="radio" name="'+q.id+'" value="'+esc(String(o[0]))+'"'+(last&&String(last[q.id])===String(o[0])?' checked':'')+'><span>'+esc(o[1])+'</span></label>').join('')+'</div>'+hint;
}
function capRead(f){
  const g=k=>{const x=f.querySelector('input[name="'+k+'"]:checked');return x?x.value:null};
  const orders=[...f.querySelectorAll('input[name="orders"]:checked')].map(x=>x.value).sort(),sp=g('spare');
  return {orders,terms:orders.includes('F')?g('terms'):null,scrap:g('scrap'),delay:g('delay'),spare:sp==null?null:+sp,cap:g('cap'),note:f.elements.note.value.trim().slice(0,400)};
}
function capSync(f){
  const d=capRead(f),P=CAP.params,ld=capLoad(d.orders);
  const meter=(id,used,cap,txt)=>{const el=f.querySelector('#'+id),over=used>cap+1e-9;el.classList.toggle('over',over);el.classList.toggle('full',!over&&used>=cap-0.5);el.querySelector('.lab span').textContent=txt;el.querySelector('.bar i').style.width=Math.min(100,used/cap*100).toFixed(1)+'%'};
  meter('cm-melt',ld.tons,P.openTons,num(ld.tons)+' of '+num(P.openTons)+' open tons');
  meter('cm-roll',ld.hours,P.openHours,(Math.round(ld.hours*10)/10)+' of '+P.openHours+' open hours');
  const msg=[];
  if(ld.tons>P.openTons+1e-9)msg.push('Over the melt shop’s open tons by '+num(ld.tons-P.openTons)+' t.');
  if(ld.hours>P.openHours+1e-9)msg.push('Over the roll mills’ open hours by '+hrs(ld.hours-P.openHours)+'.');
  const ov=f.querySelector('.capover');
  ov.textContent=msg.length?msg.join(' ')+' Drop an order to continue.':ld.hours>=P.openHours-0.5?'The roll mills are full: any rolling hour you lose now comes off your lowest MOV-per-hour order.':'Open rolling: '+hrs(P.openHours-ld.hours)+'. Open melt tons: '+num(P.openTons-ld.tons)+' t.';
  ov.classList.toggle('bad',msg.length>0);
  const hasF=d.orders.includes('F'),tq=f.querySelector('[data-q="terms"]');tq.disabled=!hasF;
  tq.querySelector('.hint').textContent=hasF?CAP.decisions.find(q=>q.id==='terms').hint||'':'Not needed: you haven’t booked Order F.';
  const ok=!msg.length&&(!hasF||!!d.terms)&&!!d.scrap&&!!d.delay&&d.spare!=null&&!!d.cap;
  f.querySelector('#capgo').disabled=!ok;
  f.querySelector('#capneed').textContent=ok?'':msg.length?'Fix the capacity first.':'Answer each question to see your month.';
}
function capShow(d,scroll){
  const r=capPlan(d),mr=capPlan(CAP.model.d),v=capVerdict(r,mr),st=capS();
  $('#capres').innerHTML='<h2>Your results</h2><div class="capverdict '+v[0]+'"><span class="ic" aria-hidden="true">'+v[1]+'</span><div><b>'+esc(v[2])+'</b><div>'+esc(v[3])+'</div></div></div><p class="capone">'+esc(capSummary(d))+'</p><div class="captiles">'+capTiles(r,mr)+'</div><h3>What drove these results</h3><ul class="caplist">'+capDrivers(r).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>'+capBuild(r)
    +'<div class="capactions"><button class="btn ghost" type="button" id="capagain">↺ Try a different plan</button>'+(st.seen?'':'<button class="btn" type="button" id="capreveal">See the model decision</button>')+'</div>';
  $('#capagain').onclick=()=>$('#capform').scrollIntoView({behavior:'smooth',block:'start'});
  const showModel=()=>{st.seen=true;save();$('#capmodelwrap').innerHTML='<h2 id="capmodel">The model decision</h2>'+capModel(r,mr);const b=$('#capreveal');if(b)b.remove()};
  if(st.seen)showModel();
  else{$('#capmodelwrap').innerHTML='';$('#capreveal').onclick=()=>{showModel();$('#capmodel').scrollIntoView({behavior:'smooth',block:'start'})}}
  const tr=st.tries.filter(x=>capOk(x.d)).slice(-6).reverse();
  $('#captries').innerHTML=tr.length?'<h3>Your attempts</h3><div class="tbwrap"><table class="t"><tr><th>Plan</th><th>DC</th><th>ROA</th><th>DSO</th></tr>'+tr.map(x=>{const q=capPlan(x.d);return '<tr><td>'+esc(capSummary(x.d))+(q.safe?'':' <span class="capbad">(unsafe)</span>')+'</td><td class="num">'+moneyM(q.dc)+'</td><td class="num">'+pct1(q.roa)+'</td><td class="num">'+q.dso.toFixed(1)+' days</td></tr>'}).join('')+'</table></div>':'';
  if(scroll)$('#capres').scrollIntoView({behavior:'smooth',block:'start'});
}
function renderCapstone(){
  if(!CAP){$('#main').innerHTML='<p>The capstone could not load.</p>';return}
  const st=capS(),valid=st.tries.filter(x=>capOk(x.d)),last=valid.length?valid[valid.length-1].d:null;
  let h='<div class="hero caphero"><div class="eyebrow">'+esc(CAP.eyebrow)+'</div><h1>'+esc(CAP.title)+'</h1><p>'+esc(CAP.lede)+'</p><div class="chips"><span class="chip">⏱ '+esc(CAP.time)+'</span><span class="chip">⚠ '+esc(CAP.disclaimer)+'</span></div></div>';
  h+='<h2>The situation</h2><p>'+esc(CAP.role)+'</p>'+capBlock({t:'memo',from:CAP.email.from,subject:CAP.email.subject,body:CAP.email.body});
  h+='<div class="stats">'+CAP.stats.map(x=>'<div class="stat"><b>'+esc(x[0])+'</b><span>'+esc(x[1])+'</span></div>').join('')+'</div>';
  h+='<h2>The mill</h2>'+CAP.mill.map(capBlock).join('')+'<h3>How your month is scored</h3>'+CAP.scoring.map(p=>'<p>'+esc(p)+'</p>').join('');
  let n=0;
  h+='<h2>Your month</h2><p class="muted">Work through the four weeks in order. Each week gives you the facts, a few “work it out first” questions with answers, and your call.</p><form id="capform" class="capform" novalidate>';
  CAP.weeks.forEach((w,wi)=>{
    h+='<section class="capweek"><h3 class="capwh"><span class="capwn">'+esc(w.tag)+'</span>'+esc(w.h)+'</h3>'+w.intro.map(p=>'<p>'+esc(p)+'</p>').join('')+w.blocks.map(capBlock).join('');
    if(w.warm.length)h+='<div class="capwarm"><div class="capwarmh">Work it out first</div>'+w.warm.map(i=>{const x=CAP.warmups[i];return '<details><summary>'+esc(x.q)+'</summary><div class="ans">'+esc(x.a)+'<div class="chips">'+x.links.map(l=>capLink(l[0],l[1])).join('')+'</div></div></details>'}).join('')+'</div>';
    h+=CAP.decisions.filter(q=>q.week===wi).map(q=>capQ(q,++n,last)).join('')+'</section>';
  });
  h+='<label class="capnote"><b>Your note to the GM</b> <span class="muted">(optional: one or two sentences on why)</span><textarea name="note" rows="2" maxlength="400" placeholder="I recommend … because …">'+esc(last&&last.note||'')+'</textarea></label><div class="capactions"><button class="btn" type="submit" id="capgo" disabled>See how the month went</button><span class="muted" id="capneed"></span></div></form>';
  h+='<section id="capres" aria-live="polite"></section><section id="capmodelwrap"></section><section id="captries"></section><footer>'+esc(CAP.footer)+'</footer>';
  $('#main').innerHTML=h;
  const f=$('#capform');capSync(f);
  f.addEventListener('change',()=>capSync(f));
  f.addEventListener('submit',e=>{e.preventDefault();capSync(f);if($('#capgo').disabled)return;const d=capRead(f);if(!capOk(d))return;
    st.tries.push({d,ts:Date.now()});if(st.tries.length>12)st.tries.splice(0,st.tries.length-12);save();capShow(d,true)});
  if(last)capShow(last,false);
}
function capCard(){
  if(!CAP)return '';
  const st=capS(),ok=st.tries.filter(x=>capOk(x.d)),n=ok.length,safe=ok.map(x=>capPlan(x.d)).filter(r=>r.safe),best=safe.length?Math.max(...safe.map(r=>r.dc)):null;
  return '<a class="card capcard" href="#capstone"><div class="eyebrow">'+esc(CAP.eyebrow)+'</div><h3>🏁 '+esc(CAP.title)+'</h3><div class="muted">'+esc(CAP.card)+'</div><div class="capstat">'+(n?'Tried '+n+(n===1?' time':' times')+(best!=null?' · best safe DC '+moneyM(best):'')+(st.seen?' · model reviewed':''):'Not started yet · '+esc(CAP.time))+'</div><span class="btn sm">'+(n?'Open the capstone →':'Start the capstone →')+'</span></a>';
}
