'use strict';
/* ---------- sidebar ---------- */
const tabsEl=$('#tabs'),barEl=$('#tabbar'),btn={},tabBtn={},tabSec={},rsBtn={};let rsHead=null;
/* Shrine research icons: a gold glyph on a dark disc (blade, shield, wing-chevrons) */
function upgIcon(k){
  const g={wpn:'<path d="M50 14l7 8-3 34h-8l-3-34z" fill="#ffd27a"/><rect x="36" y="56" width="28" height="6" rx="2" fill="#c8a048"/><rect x="46" y="62" width="8" height="18" rx="2" fill="#9a6a34"/><circle cx="50" cy="83" r="4" fill="#ffd27a"/>',
    arm:'<path d="M50 14l28 10v18c0 18-12 32-28 40-16-8-28-22-28-40V24z" fill="#c8a048"/><path d="M50 24l18 6v12c0 12-8 22-18 28z" fill="#ffd27a"/>',
    spd:'<path d="M22 30l18 20-18 20h12l18-20-18-20z" fill="#c8a048"/><path d="M48 30l18 20-18 20h12l18-20-18-20z" fill="#ffd27a"/>'}[k];
  return 'data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><radialGradient id="g"><stop offset="0" stop-color="#5a3f7a"/><stop offset="1" stop-color="#140f1c"/></radialGradient></defs><circle cx="50" cy="50" r="44" fill="url(#g)" stroke="#9a6a34" stroke-width="3"/>${g}</svg>`)}
function upgHTML(k){const U=UPG[k];return `<img class="icImg" alt="" src="${upgIcon(k)}"><div class="icBody"><div class="icName">${U.name}</div><div class="icRole">Shrine research · ${U.short}</div>
  <p class="icDesc">${U.desc} Researched once at the Secret Shrine; one research at a time.</p><div class="icMeta">${SANDBOX?'FREE':'$'+U.cost} · ${U.time}s</div></div>`}
function onResearch(k){if(state!=='play')return;const s=sides[ME];
  if(s.up[k]){msg(UPG[k].name+' is already researched.','');return}
  if(!has(s,'shrine')){msg('Requires the Secret Shrine','bad');sfx('err');return}
  if(s.rs){if(s.rs.k===k)return;msg('The Shrine is already researching '+UPG[s.rs.k].name+'.','bad');sfx('err');return}
  issue({c:'research',k});sfx('click');say('Researching','build',.6)}
/* The command console is made of metal: armour plates, bezels and buttons in the style of the player's faction, rendered from
   models like everything else (blender/ui.py). Only the player's faction is fetched. Until its pictures are here, or if they
   cannot be loaded, the console keeps the plain look of style.css */
const UI_PARTS=['panel','cap','radar','plate','btn','on','bar','barOn','card','cam'],UI_PIC={};
const uiFrames=f=>{const k='vsh'[f];return UI_PIC[k]||(UI_PIC[k]=UI_PARTS.map(p=>{const im=new Image();im.src=`tex/ui/${k}_${p}.webp`;return im}))};
function uiSkin(f){
  const b=document.body,L=uiFrames(f);b.dataset.fac='vsh'[f];
  const put=()=>{if(b.dataset.fac!=='vsh'[f])return;const ok=L.every(im=>im.complete&&im.naturalWidth);b.classList.toggle('metal',ok);if(ok)UI_PARTS.forEach((p,i)=>b.style.setProperty('--m-'+p,`url("${L[i].src}")`))};
  put();for(const im of L)if(!im.complete)im.addEventListener('load',put,{once:true});
}
const ICONS={
  b:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 21V11l5-3v3l5-3v3l5-3V4h3v17z"/></svg>',
  i:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 3h8v5H8z M7 9h10l2 6h-3v6h-3v-5h-2v5H8v-6H5z"/></svg>',
  v:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 15h18l-2 5H5z M5 10h11l2 4H5z M15 11h8v2h-8z"/></svg>',
  d:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z M12 6l-4 1.6V11c0 3 1.7 5.7 4 7z"/></svg>',
  a:'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 2h2l1 7 8 4v2l-8-1.5-.6 4.8 2.6 1.9V22l-4-1-4 1v-1.8l2.6-1.9L10 13.5 2 15v-2l8-4z"/></svg>'
};
const UNLOCK={b:null,d:'barracks',i:'barracks',v:'factory',a:'airfield'};
let curTab='b',trayOpen=false;
function showTab(c){curTab=c;for(const k in tabSec){tabSec[k].hidden=k!==c;tabBtn[k].classList.toggle('on',k===c);tabBtn[k].setAttribute('aria-selected',k===c)}}
for(const c of ['b','d','i','v','a']){
  const tb=document.createElement('button');tb.type='button';tb.className='tb';tb.setAttribute('role','tab');
  tb.innerHTML=ICONS[c]+`<span>${{b:'Base',d:'Defense',i:'Infantry',v:'Vehicles',a:'Air'}[c]}</span><i class="dot"></i><i class="tp"></i>`;
  tb.setAttribute('aria-label',UNLOCK[c]?`${TITLES[c]} (build a ${BDEF[UNLOCK[c]].name} to unlock)`:TITLES[c]);
  tb.addEventListener('click',()=>{if(tb.disabled)return;tb.classList.remove('fresh');if(DESK){if(trayOpen&&curTab===c)trayOpen=false;else{showTab(c);trayOpen=true}}else if(selBarOn){selBarOff=selKey;selBarOn=false;$('#selBar').hidden=true;showTab(c);trayOpen=true}else if(trayOpen&&curTab===c){trayOpen=false}else{showTab(c);trayOpen=true}sfx('click');updUI()});
  barEl.appendChild(tb);tabBtn[c]=tb;
  const sec=document.createElement('section');sec.className='tab';sec.setAttribute('role','tabpanel');tabSec[c]=sec;
  sec.innerHTML=`<h3>${TITLES[c]}</h3>`+(isUnitCat(c)?`<div class="subtabs" id="sub_${c}" hidden></div>`:'');
  for(const t of LISTS[c]){
    const d=def(t),b=document.createElement('button');
    b.type='button';b.className='bt';b.dataset.t=t;
    const reqs=(d.req||[]).map(r=>BDEF[r].name);if(isUnitCat(c))reqs.push(BDEF[PRODB[c]].name);
    b.setAttribute('aria-label',`${d.name}. Needs: ${reqs.join(', ')||'none'}. Build time ${d.time}s.`);
    b.innerHTML=`<img alt=""><i class="pg"></i><span class="nm">${d.name}</span><span class="cs">$${d.cost}</span><span class="bd"></span><b class="qn" hidden></b><i class="pgb"></i>`;
    b.addEventListener('click',()=>onBuild(t));
    b.addEventListener('contextmenu',e=>{e.preventDefault();onCancel(t)});
    sec.appendChild(b);btn[t]=b;
  }
  tabsEl.appendChild(sec);
}
/* Shrine research: its own panel, opened only by selecting your Secret Shrine (no tab button of its own) */
{const c='r',sec=document.createElement('section');sec.className='tab';sec.setAttribute('role','tabpanel');tabSec.r=sec;
  const tb=document.createElement('button');tb.type='button';tb.className='tb';tb.hidden=true;tabBtn.r=tb;
  {const h=document.createElement('h3');h.className='rsH';h.textContent='Shrine research';sec.appendChild(h);rsHead=h}
    for(const k of UPG_KEYS){const U=UPG[k],b=document.createElement('button');b.type='button';b.className='bt rsc';b.dataset.k=k;b.hidden=true;
      b.setAttribute('aria-label',`${U.name}: ${U.desc} Cost ${U.cost}, ${U.time}s.`);
      b.innerHTML=`<img alt="" src="${upgIcon(k)}"><i class="pg"></i><span class="nm">${U.name}</span><span class="cs">$${U.cost}</span><span class="bd"></span><i class="pgb"></i>`;
      b.addEventListener('click',()=>onResearch(k));b.addEventListener('contextmenu',e=>{e.preventDefault();if(state==='play')issue({c:'research',k,cancel:1})});
      b.addEventListener('pointerenter',e=>{if(e.pointerType!=='mouse')return;
        icKey='upg:'+k;icEl.innerHTML=upgHTML(k);const [x,y,a]=cardAt(b);placeInfo(x,y,a)});
      b.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse')hideInfo()});
      sec.appendChild(b);rsBtn[k]=b}
  tabsEl.appendChild(sec)}
showTab('b');
for(const c of ['i','v','a'])$('#sub_'+c).addEventListener('click',e=>{const b=e.target.closest('.stb');if(!b)return;prodSel[c]=+b.dataset.id;sfx('click');updUI()});
const unlocked={d:false,i:false,v:false,a:false};
let turnTip=2;
function onBuild(t){
  if(state!=='play')return;
  const s=sides[ME],c=CAT[t];
  if(isStruct(c)&&s[RD(c)]===t){place={t,rot:lastRot};mode=null;if(!TOUCH&&turnTip-->0)msg('Click to build. Hold and drag to turn it first.','');mouse={x:W/2,y:H*.42,in:true};sfx('click');return}
  if(t==='bomber'&&atCap(s,t)&&has(s,'airfield')){msg('Every landing pad is taken: each Airfield holds two bombers.','bad');sfx('err');return}
  if(atCap(s,t)&&BDEF[t]){msg('Limit reached: only one '+BDEF[t].name+' allowed.','bad');sfx('err');return}
  if(OP&&!OP.allow.has(t)){msg('Not available in this mission','bad');sfx('err');return}
  if(!canBuild(s,t)){msg('Requires '+((def(t).req||[]).concat(isUnitCat(c)?[PRODB[c]]:[]).map(r=>BDEF[r].name).join(', ')),'bad');sfx('err');return}
  if(isStruct(c)&&s.q[c].length){msg(c==='b'?'Already building a structure.':'Already building a defense.','bad');sfx('err');say('Unable to comply','err',2);return}
  const cp=isUnitCat(c)?curProd(c):null;if(cp&&prodQ(cp).length>=6){msg('Queue is full.','bad');sfx('err');return}
  issue({c:'build',t,p:cp?cp.id:null});sfx('click');say(c==='i'?'Training':'Building','build',.6);
}
function onCancel(t){
  if(state!=='play')return;const c=CAT[t],cp=isUnitCat(c)?curProd(c):null;
  issue({c:'cancel',t,p:cp?cp.id:null});if(isStruct(c)&&place&&place.t===t)place=null;
}
let wasLow=false,priceMode=null;
function updUI(){
  if(!sides||state==='menu')return;
  const s=sides[ME];
  $('#cr').textContent='$'+Math.floor(s.credits).toLocaleString('en-US');
  /* prices on the build and research cards: "FREE" in sandbox */
  if(priceMode!==SANDBOX){priceMode=SANDBOX;for(const b of document.querySelectorAll('#tabs .bt')){const c=b.querySelector('.cs'),cost=b.dataset.k?UPG[b.dataset.k].cost:def(b.dataset.t).cost;
    c.textContent=SANDBOX?'FREE':'$'+cost;c.classList.toggle('free',SANDBOX)}}
  const f=s.pw?Math.min(1,s.use/s.pw):(s.use?1:0),pb=$('#pmfill');pb.style.width=(s.low?100:f*100)+'%';
  pb.classList.toggle('low',s.low);pb.classList.toggle('warn',!s.low&&f>.85);
  if(s.low&&!wasLow&&state==='play'){msg('Low power: radar and defenses offline. Build a Power Plant.','bad');sfx('err');say('Low power','low',8)}wasLow=s.low;
  document.body.classList.toggle('placing',!!place);document.body.classList.toggle('moding',mode==='repair'||mode==='sell'||mode==='rift');$('#tray').hidden=DESK?!trayOpen:(!trayOpen||selBarOn);
  /* the open tab is highlighted; a closed tray leaves every tab unlit */
  for(const k in tabBtn){const on=trayOpen&&k===curTab;tabBtn[k].classList.toggle('on',on);tabBtn[k].setAttribute('aria-selected',on)}
  {const tb=$('#tbar');tb.hidden=true;if(!tb.hidden){const hasU=myArmy().length>0;$('#tbBox').classList.toggle('on',boxMode);$('#tbAtk').classList.toggle('on',mode==='amove');$('#tbAtk').disabled=!hasU;$('#tbStop').disabled=!hasU}}
  $('#sellBtn').classList.toggle('on',mode==='sell');$('#sellBtn').setAttribute('aria-pressed',mode==='sell');
  $('#repBtn').classList.toggle('on',mode==='repair');$('#repBtn').setAttribute('aria-pressed',mode==='repair');
  for(const c of ['b','d','i','v','a']){
    const tb=tabBtn[c],open=!UNLOCK[c]||has(s,UNLOCK[c]);
    if(UNLOCK[c]){
      if(open&&!unlocked[c]&&state==='play'){unlocked[c]=true;
        /* what is there from the start of a match is no news, and in a mission the tab itself lights up */
        if(time>2){tb.classList.add('fresh');if(!OP)msg(TITLES[c]+' unlocked','ok')}}
      if(!open)unlocked[c]=false;
    }
    tb.disabled=!open;
    if(!open&&curTab===c)showTab('b');
    const q=isUnitCat(c)?qAll(s,c):s.q[c],q0=q[0]&&LISTS[c].includes(q[0].t)?q[0]:null;tb.querySelector('.tp').style.width=(q0?q0.prog*100:0)+'%';
    tb.classList.toggle('has',isStruct(c)&&!!s[RD(c)]);
  }
  $('#army').textContent=units.filter(u=>u.side===ME&&u.type!=='harv').length;
  for(const t in btn){
    const b=btn[t],c=CAT[t],cp=isUnitCat(c)?curProd(c):null,q=cp?prodQ(cp):isUnitCat(c)?[]:s.q[c],d=def(t);
    const first=q[0]&&q[0].t===t?q[0]:null,n=q.filter(i=>i.t===t).length;
    let badge='',pg=0;
    if(isStruct(c)&&s[RD(c)]===t)badge='PLACE';
    else if(first){pg=first.prog*100;badge=s.credits<1?'NO FUNDS':(s.low?'LOW POWER':Math.floor(pg)+'%')}
    /* how many of this unit are waiting, across every barracks / war factory (shown even for a single one) */
    const tot=isStruct(c)?0:qAll(s,c).filter(i=>i.t===t).length,qn=b.querySelector('.qn');qn.hidden=!tot;qn.textContent=tot||'';
    if(!badge&&atCap(s,t))badge='MAX';
    if(OP)b.hidden=!OP.allow.has(t);
    b.classList.toggle('locked',!canBuild(s,t));
    b.classList.toggle('ready',isStruct(c)&&s[RD(c)]===t);
    b.querySelector('.bd').textContent=badge;
    b.querySelector('.pg').style.height=(first?100-pg:0)+'%';b.querySelector('.pgb').style.width=pg+'%';
  }
  /* Secret Shrine: its card is revealed by a Tech Center */
  if(btn.shrine&&!OP)btn.shrine.hidden=!has(s,'tech')&&!has(s,'shrine')&&!SANDBOX;
  /* the research panel belongs to the selected Shrine: leave it when the Shrine is no longer selected */
  if(curTab==='r'&&!sel.some(e=>e.type==='shrine'&&e.side===ME&&!e.dead)){showTab('b');if(DESK)trayOpen=false}
  {const on=has(s,'shrine');
    for(const k of UPG_KEYS){const b=rsBtn[k];if(!b)continue;b.hidden=false;if(!on)continue;
      const done=!!s.up[k],cur=s.rs&&s.rs.k===k,pg=cur?s.rs.prog*100:0;
      b.classList.toggle('locked',!done&&!!s.rs&&!cur);b.classList.toggle('done',done);
      b.querySelector('.bd').textContent=done?'RESEARCHED':cur?(s.credits<1?'NO FUNDS':s.low?'LOW POWER':Math.floor(pg)+'%'):'';
      b.querySelector('.pg').style.height=(cur?100-pg:0)+'%';b.querySelector('.pgb').style.width=pg+'%'}}
  for(const c of ['i','v','a']){
    const el=$('#sub_'+c),ps=prods(s,c);el.hidden=ps.length<2;if(ps.length<2)continue;
    const key=ps.map(p=>p.id).join(',');
    if(el.dataset.k!==key){el.dataset.k=key;el.innerHTML=ps.map((p,i)=>`<button type="button" class="stb" data-id="${p.id}">${c==='i'?'Barracks':c==='a'?'Airfield':'Factory'} ${i+1}<b></b><i></i></button>`).join('')}
    const cur=curProd(c);
    for(const b of el.children){const p=ps.find(x=>x.id===+b.dataset.id);if(!p)continue;const q=prodQ(p);
      b.classList.toggle('on',p===cur);b.querySelector('i').style.width=(q[0]?q[0].prog*100:0)+'%';b.querySelector('b').textContent=q.length?q.length:''}
  }
  updSel();campHud();
}
const ROLE={gren:['Heavy trooper, area damage','Infantry · Buildings','Tanks'],htank:['Slow twin-cannon heavy tank','Tanks · Buildings','Infantry'],mlrs:['Long-range missile carrier','Tanks · Aircraft','Infantry'],shield:['Halves damage to nearby buildings','',''],stank:['Invisible until it fires or is spotted','',''],rift:['Teleports nearby squads','',''],eng:['Captures buildings','',''],spike:['Generates income when captured','',''],radar:['Reveals the area when captured','',''],sniper:['Long-range marksman','Infantry','Tanks · Buildings'],buggy:['Fast raider','Infantry','Tanks'],arty:['Long-range siege gun','Buildings · Infantry','Fast units'],
  guard:['Anti-infantry tower','Infantry','Tanks'],missile:['Anti-armor, anti-air tower','Vehicles · Aircraft','Infantry'],tech:['Unlocks advanced units','',''],
  rifle:['Assault infantry','Infantry','Tanks · Buildings'],rocket:['Anti-armor and anti-air infantry','Tanks · Aircraft','Infantry'],
  tank:['Fast, cheap light tank','Tanks · Buildings','Infantry'],harv:['Crystal harvester','',''],yard:['Command center','',''],
  power:['Generates 100 power','',''],refinery:['Turns crystal into credits','',''],barracks:['Trains infantry','',''],
  factory:['Builds and repairs vehicles','',''],turret:['Base defense','Vehicles',''],
  airfield:['Builds, re-arms and repairs aircraft','',''],mcv:['Deploys into a Forward Base','',''],shrine:['Researches unit upgrades','',''],outpost:['Forward build zone','',''],gunship:['Hovering chain-gun gunship','Infantry · Light vehicles','Rocket troops · Missiles'],bomber:['Two-bomb strike jet','Buildings · Tanks','Rocket troops · Missiles']};
let selKey='',selRefs=[];
let selBarOn=false,selBarOff='';
function updSel(){
  const chip=$('#selChip'),bar=$('#selBar'),list=sel.filter(e=>!e.dead&&(e.side===ME||(sel.length===1&&e.k==='b')));chip.hidden=true;
  if(!list.length||state!=='play'){bar.hidden=true;selBarOn=false;selKey='';selBarOff='';return}
  const one=list.length===1?list[0]:null,pc=one&&one.k==='b'&&one.side===ME?({barracks:'i',factory:'v',airfield:'a'})[one.type]||null:null;
  const us=list.filter(e=>e.k==='u'),bs=list.filter(e=>e.k==='b'),key=list.map(e=>e.id).join(',');
  if(key!==selKey){selKey=key;if(pc){prodSel[pc]=one.id;showTab(pc);trayOpen=true}else if(one&&one.k==='b'&&one.side===ME&&one.type==='shrine'){showTab('r');trayOpen=true}selBarOff='';if(us.length)buildSelBar(us);else if(bs.length&&DESK)buildBldBar(bs[0]);else selRefs=[]}
  selBarOn=(us.length>0||(bs.length>0&&DESK))&&selBarOff!==key&&!place;bar.hidden=!selBarOn;
  for(const r of selRefs){
    if(r.bld){const b=r.bld,d=BDEF[b.type],f=Math.max(0,b.hp/b.mhp),sd=sides[b.side];
      r.bar.style.width=(f*100)+'%';r.bar.className=f>.55?'':f>.25?'warn':'low';r.txt.textContent=Math.ceil(Math.max(0,b.hp))+' / '+b.mhp;
      if(r.rep){r.rep.classList.toggle('on',!!b.repairing);r.rep.textContent=b.repairing?'Repairing':'Repair'}
      const st=[];if(d.power>0)st.push(`<span class="g">+${d.power} power</span>`);else if(d.power<0)st.push(`${d.power} power`);
      if(sd&&sd.low&&(d.dmg||d.power<0))st.push('<span class="r">Low power: running slow / offline</span>');
      if(b.repairing)st.push('<span class="g">Repairing</span>');
      const sh=st.join(' · ');if(r.stat.innerHTML!==sh)r.stat.innerHTML=sh;
      if(r.q){const q=prodQ(b),sig=q.map(i=>i.t).join(',');
        if(r.q.dataset.sig!==sig){r.q.dataset.sig=sig;r.q.innerHTML=q.length?q.map((i,k)=>`<span class="sbQi"><img alt="" src="${thumb(i.t,skinOf(b.side),96)}">${k?'':'<i><b></b></i>'}</span>`).join(''):'<span class="sbQe">Nothing in production</span>'}
        const pb=r.q.querySelector('i b');if(pb&&q[0])pb.style.width=(q[0].prog*100)+'%'}
      continue}
    if(r.all){let hp=0,mx=0,n=0;for(const e of r.all)if(!e.dead){hp+=Math.max(0,e.hp);mx+=e.mhp;n++}const f=mx?hp/mx:0;
      r.bar.style.width=(f*100)+'%';r.bar.className=f>.55?'':f>.25?'warn':'low';if(r.cnt)r.cnt.textContent='×'+n;continue}
    if(r.ab){const rws=r.list.filter(e=>e.type==='rift'&&!e.dead),cd=Math.min(...rws.map(e=>e.rcd>0?e.rcd:0));r.ab.disabled=cd>0;r.ab.textContent=cd>0?'Rift '+Math.ceil(cd)+'s':'Rift Jump';continue}
    const e=r.e,f=Math.max(0,e.hp/e.mhp);r.bar.style.width=(f*100)+'%';r.bar.className=f>.55?'':f>.25?'warn':'low';
    if(r.txt)r.txt.textContent=Math.ceil(Math.max(0,e.hp))+' / '+e.mhp;
    if(r.cargo){r.cargo.style.width=(e.cargo/UDEF.harv.cap*100)+'%';r.ctxt.textContent=Math.floor(e.cargo)+' / '+UDEF.harv.cap}
    if(r.card)r.card.classList.toggle('dead',!!e.dead);
  }
}
function buildSelBar(us){
  const sp=$('#selBar');selRefs=[];sp.classList.remove('sbTiles');sp.style.width='';
  const desel=`<button type="button" class="sbX" aria-label="Deselect">&#10005;</button>`;
  if(us.length===1){
    const e=us[0],ro=ROLE[e.type]||[''],hint=UDEF[e.type].deploy?'Drive to open ground, then deploy (D) to build a Forward Base':e.type==='eng'?PRESS2+' an enemy or map building to capture it':e.type==='harv'?PRESS2+' crystals to harvest there':PRESS2+' the ground to move, an enemy to attack';
    sp.innerHTML=`<div class="sbOne"><div class="sbPort"><img alt="" src="${thumb(e.type,skinOf(e.side),220)}"></div>
      <div class="sbInfo"><div class="sbName">${e.nm||nm(e.type,e.side)}</div><div class="sbRole">${ro[0]}</div>
      <div class="sbRow"><span class="lbl">Health</span><span class="sbV ht"></span></div><div class="hp hpm"><i></i></div>`+
      (e.type==='harv'?`<div class="sbRow"><span class="lbl">Cargo</span><span class="sbV ct"></span></div><div class="hp cargo"><i></i></div>`:'')+
      `<div class="sbHint">${hint}</div>`+(UDEF[e.type].deploy&&e.side===ME?`<div class="sbBtns"><button type="button" class="scBtn sbDep">Deploy</button></div>`:'')+`</div></div>`+desel;
    {const db=sp.querySelector('.sbDep');if(db)db.addEventListener('click',()=>{deploySel();sfx('click')})}
    selRefs.push({e,bar:sp.querySelector('.hpm i'),txt:sp.querySelector('.ht'),cargo:e.type==='harv'?sp.querySelector('.hp.cargo i'):null,ctxt:sp.querySelector('.ct')});
  }else if(DESK){
    /* desktop: one entry per selected unit, never a scrollbar. A few units get full rows (picture, name, health);
       a big army switches to compact tiles and the panel widens until every unit fits on screen. The tiles get
       smaller before the panel takes more than a quarter of the window from the battlefield. */
    const head=78,avail=Math.max(200,H/UIS-16-16-head),rowH=58,rows=us.length*rowH<=avail;
    let cols=1,tile=58,gap=6;
    if(!rows)for(const [t,g] of [[58,6],[50,5],[42,4],[35,3]]){tile=t;gap=g;
      const maxR=Math.max(1,Math.floor((avail+gap)/(tile+gap)));cols=Math.max(5,Math.ceil(us.length/maxR));if(cols*(tile+gap)+18<=W/UIS*.26)break}
    sp.classList.toggle('sbTiles',!rows);sp.style.width=rows?'':(cols*(tile+gap)-gap+24)+'px';
    sp.style.setProperty('--cols',cols);sp.style.setProperty('--tile',tile+'px');sp.style.setProperty('--tgap',gap+'px');
    sp.innerHTML=`<div class="sbArmy"><div class="sbAHead"><span class="sbN">${us.length}</span><span class="lbl">units selected</span></div>
      <div class="hp hpm sbAll"><i></i></div><div class="sbUnits"></div></div>`+desel;
    selRefs.push({all:us,bar:sp.querySelector('.sbAll i')});
    const box=sp.querySelector('.sbUnits');
    for(const e of us){const b=document.createElement('button');b.type='button';b.className=rows?'sbU':'sbT';b.setAttribute('aria-label',nm(e.type,e.side));
      b.innerHTML=rows?`<img alt="" src="${thumb(e.type,skinOf(e.side),96)}"><span class="uTxt"><span class="uN">${nm(e.type,e.side)}</span><span class="hp uH"><i></i></span></span>`
        :`<img alt="" src="${thumb(e.type,skinOf(e.side),96)}"><span class="mh"><i></i></span>`;
      b.addEventListener('click',ev=>{sel=ev.ctrlKey||ev.metaKey?sel.filter(x=>x!==e):[e];sfx('click');updSel()});
      box.appendChild(b);selRefs.push({e,bar:b.querySelector(rows?'.uH i':'.mh i'),card:b})}
  }else{
    const counts={};for(const e of us)counts[e.type]=(counts[e.type]||0)+1;
    const types=Object.entries(counts).sort((a,b)=>b[1]-a[1]);
    sp.innerHTML=`<div class="sbMulti"><div class="sbHead"><span class="sbN">${us.length}</span><span class="lbl">selected</span>
      <div class="sbTypes">${types.map(([t,n])=>`<button type="button" class="sbType" data-t="${t}"><img alt="" src="${thumb(t,skinOf(ME),96)}"><span>${nm(t,ME)}</span><b>×${n}</b></button>`).join('')}</div></div>
      <div class="sbCards"></div></div>`+desel;
    const cards=sp.querySelector('.sbCards');
    for(const e of us.slice(0,60)){const b=document.createElement('button');b.type='button';b.className='sbCard';b.setAttribute('aria-label',nm(e.type,e.side));
      b.innerHTML=`<img alt="" src="${thumb(e.type,skinOf(e.side),96)}"><span class="mh"><i></i></span>`;
      b.addEventListener('click',()=>{sel=[e];sfx('click');updSel()});cards.appendChild(b);selRefs.push({e,bar:b.querySelector('.mh i'),card:b})}
    sp.querySelectorAll('.sbType').forEach(b=>b.addEventListener('click',()=>{sel=sel.filter(e=>e.type===b.dataset.t);sfx('click');updSel()}));
  }
  /* Rift Jump only on an infantry-only selection, never on a mixed army */
  if(riftReady(us)){const ab=document.createElement('button');ab.type='button';ab.className='sbAb';ab.textContent='Rift Jump';sp.appendChild(ab);
    ab.addEventListener('click',()=>{if(ab.disabled)return;place=null;mode='rift';sfx('click');updUI()});selRefs.push({ab,list:us})}
  sp.querySelector('.sbX').addEventListener('click',()=>{sel=[];sfx('click');updSel();updUI()});
}
/* a selected structure: picture, what it does, health, status, Repair / Sell; production buildings show their queue */
function buildBldBar(b){
  const sp=$('#selBar');selRefs=[];sp.classList.remove('sbTiles');sp.style.width='';
  const d=BDEF[b.type],ro=ROLE[b.type]||[''],own=b.side===ME,canSell=own&&!d.cap&&b.type!=='yard',prod=own&&(b.type==='barracks'||b.type==='factory'||b.type==='airfield');
  const fight=d.dmg?`<div class="sbRow"><span class="lbl">Range</span><span class="sbV">${d.range} tiles</span></div><div class="sbRow"><span class="lbl">Damage</span><span class="sbV">${d.dmg} every ${d.rof}s</span></div>`:'';
  sp.innerHTML=`<div class="sbOne sbBld"><div class="sbPort"><img alt="" src="${thumb(b.type,skinOf(b.side),220)}"></div>
    <div class="sbInfo"><div class="sbName">${b.side>=0?nm(b.type,b.side):d.name}</div><div class="sbRole">${ro[0]||''}</div>
    <p class="sbDesc">${DESC[b.type]||''}</p>
    <div class="sbRow"><span class="lbl">Health</span><span class="sbV ht"></span></div><div class="hp hpm"><i></i></div>${fight}
    <div class="sbStat"></div>
    ${prod?`<div class="sbRow"><span class="lbl">Production</span></div><div class="sbQ"></div><div class="sbHint">${PRESS2} the ground to set its rally point</div>`:''}
    ${own?'':`<div class="sbHint">${b.side<0?'Neutral: send an Engineer to capture it':d.cap?'Enemy-held: send an Engineer to take it back':'Enemy structure: '+nm(b.type,b.side)}</div>`}
    </div></div><button type="button" class="sbX" aria-label="Deselect">&#10005;</button>`;
  const rb=sp.querySelector('[data-a="rep"]'),sb=sp.querySelector('[data-a="sell"]');
  selRefs.push({bld:b,bar:sp.querySelector('.hpm i'),txt:sp.querySelector('.ht'),rep:rb,stat:sp.querySelector('.sbStat'),q:sp.querySelector('.sbQ')});
  if(rb)rb.addEventListener('click',()=>{if(b.hp>=b.mhp&&!b.repairing){msg(d.name+' is not damaged','');return}issue({c:'repair',b:b.id,on:b.repairing?0:1});sfx('click')});
  if(sb)sb.addEventListener('click',()=>{issue({c:'sell',b:b.id});sel=[];sfx('click');updSel()});
  sp.querySelector('.sbX').addEventListener('click',()=>{sel=[];sfx('click');updSel();updUI()});
}
function buildSel(list){
  const sp=$('#selChip');selRefs=[];
  if(list.length===1){
    const e=list[0],isB=e.k==='b',dn=isB?BDEF[e.type].name:nm(e.type,e.side);
    sp.innerHTML=`<img class="scImg" alt="" src="${thumb(e.type,skinOf(e.side),96)}"><div class="scMain"><div class="scName">${dn}</div><div class="hp hpm"><i></i></div>${e.type==='harv'?'<div class="hp cargo"><i></i></div>':''}</div>`+
      `<button type="button" class="scX" aria-label="Deselect">&#10005;</button>`;
    selRefs.push({e,bar:sp.querySelector('.hpm i'),cargo:e.type==='harv'?sp.querySelector('.hp.cargo i'):null,rep:sp.querySelector('[data-a="rep"]')});
    const rb=sp.querySelector('[data-a="rep"]');if(rb)rb.addEventListener('click',()=>{if(e.hp>=e.mhp&&!e.repairing){msg(BDEF[e.type].name+' is not damaged','');return}issue({c:'repair',b:e.id,on:e.repairing?0:1});sfx('click');updSel()});
    const sb=sp.querySelector('[data-a="sell"]');if(sb)sb.addEventListener('click',()=>{if(e.side!==ME||BDEF[e.type].cap)return;issue({c:'sell',b:e.id});sel=[];updSel()});
  }else{
    const counts={};for(const e of list)counts[e.type]=(counts[e.type]||0)+1;
    const sum=Object.entries(counts).sort((a,b)=>b[1]-a[1]).map(([t,n])=>`${nm(t,ME)} ×${n}`).join(' · ');
    sp.innerHTML=`<div class="scCount">${list.length}</div><div class="scMain"><div class="scName">${sum}</div><div class="hp hpm"><i></i></div></div><button type="button" class="scX" aria-label="Deselect">&#10005;</button>`;
    selRefs.push({list,bar:sp.querySelector('.hpm i')});
  }
  sp.querySelector('.scX').addEventListener('click',()=>{sel=[];sfx('click');updSel()});
}
function msg(text,kind){
  const box=$('#msgs');while(box.children.length>3)box.firstChild.remove();
  const d=document.createElement('div');d.className='msg '+(kind||'');d.textContent=text;box.appendChild(d);
  setTimeout(()=>d.remove(),4000);
}
/* ---------- info card: larger portrait, description and stats for any unit or structure ---------- */
const DESC={
  rifle:'Cheap, quick-to-train foot soldier. Shreds enemy infantry but barely scratches armour.',
  rocket:'Shoulder-launched missiles punch through tanks and buildings and bring down aircraft. Nearly useless against infantry.',
  gren:'Heavy trooper with a grenade launcher. Slow and tough, its blasts hit groups of infantry and structures.',
  sniper:'Long-range marksman. Picks off infantry from far outside their reach. Fragile up close.',
  eng:'Unarmed specialist. Walks into an enemy or neutral building to capture it for your side.',
  rift:'Helix specialist that can tear open a rift and teleport nearby squads a short distance.',
  tank:'Fast, cheap light tank. Good all-round armour hunter that can also hit buildings.',
  htank:'Slow, heavily armed twin-cannon tank. Crushes armour and bases; keep infantry away from it.',
  stank:'Syndicate tank that stays invisible until it fires or an enemy comes close.',
  mlrs:'Fires long-range missile volleys that wreck tanks and buildings and shoot down aircraft. Lightly armoured.',
  buggy:'Very fast raider with a rapid-fire gun. Hunts infantry and scouts the map.',
  arty:'Long-range siege gun. Its shells splash over an area. Needs protection.',
  harv:'Gathers crystal from fields and brings it to a Refinery for credits.',
  yard:'Your command centre. Lose every building and the match is over.',
  power:'Generates 100 power. Without enough power, defenses and production slow down.',
  refinery:'Processes crystal into credits. Comes with a Harvester.',
  barracks:'Trains infantry. Build more to train several squads at once.',
  factory:'Builds vehicles and repairs damaged vehicles parked nearby.',
  tech:'Unlocks advanced units and defenses: Marksman, Heavy Tank, Siege Artillery, Missile Tower and the Vanguard Shield Generator, and reveals the Secret Shrine. Limit one.',
  turret:'Cannon emplacement. Strong against vehicles.',
  guard:'Machine-gun tower. Strong against infantry.',
  missile:'Missile launcher tower. Hits vehicles hard from long range and shoots down aircraft.',
  shrine:'A hidden shrine of crystal-forged relics. Research three permanent upgrades for all your units here: stronger weapons, tougher armour and faster drives. Limit one.',
  mcv:'Slow, unarmed crawler carrying a folded base. Drive it anywhere and deploy it to open a new build zone for expansions, forward defenses and remote refineries.',
  outpost:'Forward Base unfolded by an Outpost Crawler. You can place structures around it, just like around your Command Yard. Adds 20 power.',
  airfield:'Builds aircraft. Bombers land on its two pads to re-arm and repair, so each Airfield supports two bombers.',
  gunship:'Hovering gunship with a rotary chain gun. Flies over anything and shreds infantry. Only rocket weapons can hit it.',
  bomber:'Strike jet. Order it onto a target: it drops two heavy bombs, flies home to re-arm, then goes back. Only rocket weapons can hit it in the air.',
  shield:'Vanguard generator that halves damage to nearby buildings.',
  spike:'Neutral crystal spike. Capture it with an Engineer for steady income.',
  radar:'Neutral radar tower. Capture it with an Engineer to reveal the area around it.'};
const icEl=document.createElement('div');icEl.id='infoCard';icEl.className='glass';icEl.hidden=true;$('#hud').appendChild(icEl);
let icKey='';
function infoHTML(t,side){
  const d=def(t),U=!!UDEF[t],ro=ROLE[t]||['','',''],sk=skinOf(side==null?0:side);
  const bar=(l,v,mx)=>`<div class="icStat"><span>${l}</span><i><b style="width:${Math.max(4,Math.min(100,v/mx*100))}%"></b></i></div>`;
  let stats='';
  if(U&&d.dmg)stats=bar('Health',d.hp,950)+bar('Damage',d.dmg/d.rof,40)+bar('Range',d.range,11)+bar('Speed',d.speed,128);
  else if(U)stats=bar('Health',d.hp,950)+bar('Speed',d.speed,128);
  else if(d.dmg)stats=bar('Health',d.hp,1600)+bar('Damage',d.dmg/d.rof,40)+bar('Range',d.range,11);
  else stats=bar('Health',d.hp,3000);
  const meta=[d.cost?(SANDBOX?'FREE':'$'+d.cost):'',d.time?d.time+'s':'',!U&&d.power?(d.power>0?'+':'')+d.power+' power':'',(d.req||[]).length?'Needs '+d.req.map(r=>BDEF[r].name).join(', '):''].filter(Boolean).join(' · ');
  return `<img class="icImg" alt="" src="${thumb(t,sk,260)}"><div class="icBody"><div class="icName">${nm(t,side||0)}</div><div class="icRole">${ro[0]||d.name}</div>
    <p class="icDesc">${DESC[t]||''}</p>${stats}
    ${ro[1]||ro[2]?`<div class="icVs">${ro[1]?`<span class="g">Strong vs ${ro[1]}</span>`:''}${ro[2]?`<span class="r">Weak vs ${ro[2]}</span>`:''}</div>`:''}
    ${meta?`<div class="icMeta">${meta}</div>`:''}</div>`;
}
/* where an element is, in interface pixels (the desktop interface is enlarged as a whole, see uiSize) */
function hudBox(el){const r=el.getBoundingClientRect(),h=$('#hud').getBoundingClientRect();return {x:(r.left-h.left)/UIS,y:(r.top-h.top)/UIS,w:r.width/UIS,h:r.height/UIS}}
/* the hover card of a build card: on a desktop left of the command console, level with the card, otherwise above it */
function cardAt(b){const r=hudBox(b);return DESK?[Math.min(r.x,hudBox($('#console')).x),r.y+r.h/2,'left']:[r.x+r.w/2,r.y,'above']}
function placeInfo(x,y,anchor){
  icEl.hidden=false;const W1=W/UIS,H1=H/UIS,w=icEl.offsetWidth,h=icEl.offsetHeight;
  let lx,ly;if(anchor==='above'){lx=x-w/2;ly=y-h-10}else if(anchor==='left'){lx=x-w-12;ly=y-h/2}else{lx=x+18;ly=y-h/2;if(lx+w>W1-8)lx=x-w-18}
  icEl.style.left=Math.max(8,Math.min(W1-w-8,lx))+'px';icEl.style.top=Math.max(8,Math.min(H1-h-8,ly))+'px';
}
function showInfo(t,side,x,y,anchor){const k=t+':'+side;if(icKey!==k){icEl.innerHTML=infoHTML(t,side);icKey=k}placeInfo(x,y,anchor)}
function hideInfo(){icEl.hidden=true}
/* build cards: hover with a mouse, or press and hold on touch */
for(const t in btn){const b=btn[t];let lp=0,shown=false;
  b.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')showInfo(t,ME,...cardAt(b))});
  b.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse')hideInfo();clearTimeout(lp)});
  b.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;shown=false;clearTimeout(lp);lp=setTimeout(()=>{showInfo(t,0,...cardAt(b));shown=true;try{navigator.vibrate&&navigator.vibrate(12)}catch(er){}},420)});
  for(const ev of ['pointerup','pointercancel'])b.addEventListener(ev,e=>{clearTimeout(lp);if(e.pointerType!=='mouse'&&shown)setTimeout(hideInfo,1600)});
  b.addEventListener('click',e=>{if(shown){shown=false;e.stopImmediatePropagation();e.preventDefault()}},true);
  b.addEventListener('contextmenu',e=>{if(e.pointerType!=='mouse')e.preventDefault()});
}
/* the battlefield: only your own Command Yard shows a hover card (everything else has one in the build menu) */
let hovT=0,hovE=null;
cvs.addEventListener('pointermove',e=>{if(e.pointerType!=='mouse'||state!=='play'||drag)return;
  /* cursor lock: the browser still reports the hidden system cursor here; only the drawn cursor's moves count */
  if(typeof PL!=='undefined'&&PL.on&&e.isTrusted)return;const now=performance.now();if(now-hovT<90)return;hovT=now;
  const r=cvs.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,hit=pickScreen(x,y,o=>!o.dead&&o.type==='yard'&&o.side===ME);
  if(hit){hovE=hit;clearTimeout(hovE._t);showInfo(hit.type,hit.side,x/UIS,y/UIS)}else{hovE=null;hideInfo()}});
cvs.addEventListener('pointerleave',e=>{if(typeof PL!=='undefined'&&PL.on&&e.isTrusted)return;hovE=null;hideInfo()});
cvs.addEventListener('pointerdown',e=>{if(typeof PL!=='undefined'&&PL.on&&e.isTrusted)return;hideInfo()});
/* touch: tap the portrait in the selection panel */
$('#selBar').addEventListener('click',e=>{const p=e.target.closest('.sbPort');if(!p)return;const one=sel.filter(o=>!o.dead)[0];if(!one)return;
  if(!icEl.hidden){hideInfo();return}const r=hudBox(p);showInfo(one.type,one.side,r.x+r.w/2,r.y,DESK?undefined:'above');e.stopPropagation()});
