'use strict';
/* ---------- campaign ----------
   A mission is a match with a script (missions.js). This file runs the script inside the simulation and holds what a script can use (class
   Mission), what the player sees of it during the match (objectives, radio messages, clock, marks) and the screens around it (campaign map,
   briefing, result). OP (core.js) is the mission being played, null in every other match.
   A script is a generator: `yield 3` waits three seconds, `yield ()=>test` waits until the test is true, `yield m.quiet` until nobody speaks. */
const CAMP={cur:null,diff:'normal',keep:null,sel:null,save:{done:{},intel:[]}};
try{const s=JSON.parse(localStorage.getItem('cf-campaign')||'null');if(s&&s.done&&Array.isArray(s.intel))CAMP.save=s;const d=localStorage.getItem('cf-campaign-diff');if(DIFF[d])CAMP.diff=d}catch(e){}
const campStore=()=>{try{localStorage.setItem('cf-campaign',JSON.stringify(CAMP.save));localStorage.setItem('cf-campaign-diff',CAMP.diff)}catch(e){}};
const campMission=k=>MISSIONS.find(m=>m.key===k),campMap=d=>MAPS.findIndex(M=>M.key===d.map);
/* for testing: every mission is open on a branch's preview (<branch>.crystal-front.pages.dev) and with ?unlock in the address, never on the website itself */
const CAMP_ALL=/\.crystal-front\.pages\.dev$/.test(location.hostname)||/[?&]unlock\b/.test(location.search);
const campOpen=d=>CAMP_ALL||(d.needs||[]).every(k=>CAMP.save.done[k]);
const commander=()=>LOBBY.name||'Commander';
/* {name} in a text is the name the player gave in the lobby */
const campTxt=s=>{const n=commander();return s.replace(/Commander \{name\}/g,/^commander$/i.test(n)?'Commander':'Commander '+n).replace(/\{name\}/g,n)};

/* ---------- voices: recordings (voice/, made by tools/voices.py), and the browser's speech for a line that has none ---------- */
/* the name of a line's recording: a hash of who says it and the text as written in missions.js */
function voxId(who,text){const s=who+'|'+text;let h=0x811c9dc5;for(let i=0;i<s.length;i++)h=Math.imul(h^(s.charCodeAt(i)&255),0x01000193)>>>0;return h.toString(16).padStart(8,'0')}
const voxFile={};
function voxGet(id){return voxFile[id]||(voxFile[id]=fetch('voice/'+id+'.mp3?v='+VOX[id][1]).then(r=>{if(!r.ok)throw new Error('voice '+r.status);return r.arrayBuffer()}).catch(e=>{delete voxFile[id];throw e}))}
/* fetch a mission's lines ahead of time, a few at once, so that nobody waits for a voice */
function voxPreload(key){const L=(VOX_MIS[key]||[]).filter(id=>VOX[id]),next=()=>{const id=L.shift();if(id)voxGet(id).catch(()=>{}).then(next)};next();next();next()}
let vox=null;
const voxDuck=v=>{if(duck)duck.gain.setTargetAtTime(v,AC.currentTime,.12)};
/* silence the recording that plays. tell: whoever waits for its end hears that it was cut short */
function voxStop(tell){const v=vox;if(!v)return;vox=null;voxDuck(1);if(v.src)try{v.src.stop()}catch(e){}if(tell&&v.done)v.done(false)}
function voxPlay(id,done,fail){
  const v=vox={done,src:null};
  Promise.race([voxGet(id),new Promise((_,no)=>setTimeout(no,3000,new Error('voice: too slow')))]).then(b=>new Promise((ok,no)=>AC.decodeAudioData(b.slice(0),ok,no))).then(buf=>{
    if(vox!==v)return;const s=v.src=AC.createBufferSource();s.buffer=buf;s.connect(voxOut);s.onended=()=>{if(vox!==v)return;vox=null;voxDuck(1);if(done)done(true)};voxDuck(.45);s.start()
  }).catch(()=>{if(vox===v){vox=null;voxDuck(1);fail()}})}
const VOICE_F=/female|samantha|karen|serena|zira|hazel|susan|moira|tessa|fiona|libby|sonia|jenny|aria|victoria/i,VOICE_M=/\bmale|daniel|alex|guy|ryan|george|mark|david|fred|oliver|thomas/i;
function campVoice(who){
  if(!('speechSynthesis' in window))return null;const C=CAST[who],vs=speechSynthesis.getVoices().filter(v=>/^en/i.test(v.lang));if(!vs.length)return null;
  const fit=vs.filter(v=>C.fem?VOICE_F.test(v.name):VOICE_M.test(v.name)&&!VOICE_F.test(v.name)),L=fit.length?fit:vs;return L[(C.pick||0)%L.length]}
let campUtter=null;
function campSynth(who,text,done){
  const end=()=>{if(campUtter===u){campUtter=null;if(done)done(true)}};let u=null;
  if(muted||!('speechSynthesis' in window))return false;
  try{speechSynthesis.cancel();u=new SpeechSynthesisUtterance(text);const v=campVoice(who),C=CAST[who];if(!v)return false;u.voice=v;u.pitch=C.pitch||1;u.rate=C.rate||1;u.volume=1;u.onend=end;u.onerror=end;campUtter=u;speechSynthesis.speak(u);return true}catch(e){campUtter=null;return false}}
/* speak a line; false: nobody can. done(true) when it has been said, done(false) when it was not or not to its end */
function campSpeak(who,text,done,id){
  campHush();if(muted)return false;
  if(!VOX[id]||!AC||AC.state!=='running')return campSynth(who,text,done);
  voxPlay(id,done,()=>{if(!campSynth(who,text,done)&&done)done(false)});return true}
function campHush(){voxStop();campUtter=null;if('speechSynthesis' in window)try{speechSynthesis.cancel()}catch(e){}}
/* the announcer keeps quiet while somebody is on the radio (say, audio.js) */
const campTalking=()=>!!(OP&&OP.line);

/* ---------- the running mission ---------- */
class Mission{
  constructor(d){Object.assign(this,{d,k:{easy:.65,normal:1,hard:1.4}[CAMP.diff]||1,jobs:[],objs:[],lines:[],line:null,lineT:0,clock:null,marks:[],eyes:[],hunters:[],allow:new Set(),over:null,look_:null,huntT:0,lost:0,found:[]});
    this.quiet=()=>!this.line&&!this.lines.length}
  /* --- script --- */
  go(gen){this.jobs.push({gen,wait:0,test:null});return this}
  step(dt){for(const j of [...this.jobs]){if(this.over)return;if(j.wait>0){j.wait-=dt;continue}if(j.test&&!j.test())continue;j.test=null;const r=j.gen.next();if(r.done){j.end=true;continue}if(typeof r.value==='function')j.test=r.value;else j.wait=+r.value||0}
    this.jobs=this.jobs.filter(j=>!j.end)}
  /* --- objectives. o: {bonus, at:[x,y] tiles or a function giving a unit or building, hide} --- */
  obj(id,text,o){const x=Object.assign({id,text,st:'open',bonus:false,t:time},o);this.objs.push(x);
    /* the list shows it; the ones a mission starts with come without a sound */
    if(time<3){this.dirty=true;return x}sfx('ready');if(!x.bonus&&this.quiet())say('New objective','obj',2);this.dirty=true;return x}
  /* no attack warnings while a mission opens, nor before the player has reached home */
  calm(){const h=this.find('home');return time<10||!!h&&h.st==='open'}
  find(id){return this.objs.find(o=>o.id===id)}
  text(id,t){const o=this.find(id);if(o&&o.text!==t){o.text=t;this.dirty=true}}
  done(id){const o=this.find(id);if(!o||o.st!=='open')return;o.st='done';this.dirty=true;sfx('ready');msg((o.bonus?'Bonus complete: ':'Objective complete: ')+o.text,'ok');if(this.quiet())say(o.bonus?'Bonus objective complete':'Objective complete','obj',1)}
  fail(id){const o=this.find(id);if(!o||o.st!=='open')return;o.st='fail';this.dirty=true;msg('Bonus lost: '+o.text,'bad')}
  isDone(id){const o=this.find(id);return !!o&&o.st==='done'}
  win(){if(!this.over)this.over={win:true}}
  lose(why){if(!this.over)this.over={win:false,why}}
  /* --- radio --- */
  radio(who,text){this.lines.push({who,text:campTxt(text),vox:voxId(who,text)})}
  talk(...L){for(const [who,text] of L)this.radio(who,text);return this.quiet}
  tickRadio(dt){
    if(this.line){this.lineT-=dt;if(this.lineT<=0&&!(this.voiced&&this.lineT>-4)){this.line=null;this.gap=.35;commsShow(null)}return}
    if((this.gap=(this.gap||0)-dt)>0||!this.lines.length)return;
    const l=this.line=this.lines.shift();this.lineT=1.3+l.text.length*.058;sfx('radio');commsShow(l);
    this.voiced=campSpeak(l.who,l.text,said=>{if(this.line===l){this.voiced=false;if(said)this.lineT=Math.min(this.lineT,.5)}},l.vox);if(this.voiced&&VOX[l.vox])this.lineT=Math.max(this.lineT,VOX[l.vox][0]+.6)}
  /* --- places: tiles in, world units out --- */
  p(x,y){return {x:(x+.5)*T,y:(y+.5)*T}}
  look(x,y){this.look_=this.p(x,y)}
  scout(x,y,r){const e={...this.p(x,y),r};this.eyes.push(e);return e}
  timer(sec,label){this.clock=sec==null?null:{t:sec,label}}
  /* --- forces --- */
  n(x){return Math.max(1,Math.round(x*this.k))}
  build(type,side,tx,ty,rot){rot=rot||0;const d=dims(type,rot);
    const free=(x,y)=>{if(x<2||y<2||x+d.w>MW-2||y+d.h>MH-2)return false;for(let b=y-1;b<y+d.h+1;b++)for(let a=x-1;a<x+d.w+1;a++){const i=b*MW+a,in_=b>=y&&b<y+d.h&&a>=x&&a<x+d.w;if(occ[i]||ter[i]===5||(in_&&cry[i]>0))return false}return true};
    for(let r=0;r<14;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++)if(Math.max(Math.abs(dx),Math.abs(dy))===r&&free(tx+dx,ty+dy)){const b=addBld(type,side,tx+dx,ty+dy,rot);if(typeof world!=='undefined'&&world&&state==='play'&&typeof clearDetail==='function'){b.born=time;clearDetail(b)}return b}
    console.warn('mission: no room for',type,tx,ty);return null}
  /* types: 'rifle*3 tank' */
  squad(types,side,x,y,o){o=o||{};const L=[],taken=[],c=this.p(x,y);
    for(const w of types.split(' ')){const [t,n]=w.split('*');for(let i=0;i<(+n||1);i++){const a=UDEF[t].air,g=a?c:tc(findFree(x,y)),s=a?{x:c.x+(rng()-.5)*T*3,y:c.y+(rng()-.5)*T*3}:openSpot(g.x,g.y,{type:t},taken);taken.push({x:s.x,y:s.y,r:sepR({type:t})});
      const u=addUnit(t,side,s.x,s.y);if(o.face!=null)u.ang=u.tang=o.face;if(a){u.alt=UDEF[t].alt}L.push(u)}}
    if(o.to)moveGroup(L,...Object.values(this.p(...o.to)),!!o.fight);return L}
  /* own troops that arrive from the edge of the map */
  reinforce(types,x,y,to){const L=this.squad(types,ME,x,y,{to});say('Reinforcements have arrived','rein',4);msg('Reinforcements have arrived','ok');const c=this.p(...to);fxs.push({t:'ping',x:c.x,y:c.y,age:0,life:1.4,r:80,col:'#8dff9f'});this.marks.push({at:to,label:'Reinforcements',col:'#8dff9f',until:time+12});return L}
  /* attackers: go to a place fighting, and look for the nearest target of the player when they get there */
  attack(types,side,x,y,to){const L=this.squad(types,side,x,y,{to,fight:true});this.hunters.push(...L);return L}
  hunt(us){this.hunters.push(...us)}
  tickHunt(){this.hunters=this.hunters.filter(u=>!u.dead);
    for(const u of this.hunters){if(u.path||u.atk||u.cand||u.amove&&u.air||u.cap&&!u.cap.dead)continue;let b=null,bd=1e9;
      for(const e of [...blds,...units]){if(e.dead||!enemy(u.side,e.side)||(e.k==='b'&&BDEF[e.type].cap)||!canHit(u,e))continue;const d=Math.hypot(e.x-u.x,e.y-u.y)*(e.side===ME?1:1.3);if(d<bd){bd=d;b=e}}
      if(!b)continue;if(u.air)airAttack(u,b);else{u.amove={x:b.x,y:b.y};pathToward(u,b)}}}
  capture(u,b){u.cap=b;pathToward(u,b)}
  own(side,types){const S=types&&new Set(types.split(' '));return [...units,...blds].filter(e=>!e.dead&&e.side===side&&(!S||S.has(e.type)))}
  count(side,types){return this.own(side,types).length}
  near(side,x,y,r,types){const c=this.p(x,y),S=types&&new Set(types.split(' '));return units.filter(u=>!u.dead&&u.side===side&&(!S||S.has(u.type))&&Math.hypot(u.x-c.x,u.y-c.y)<r*T)}
  /* buildings that belong to the military part of a camp: what has to fall */
  camp(side){return blds.filter(b=>!b.dead&&b.side===side&&!BDEF[b.type].cap)}
  pay(n){sides[ME].credits+=n;msg('$'+n+' received','ok')}
  hero(u,name){u.nm=name;u.hero=true;return u}
  /* something to find: picked up by the first unit that comes close */
  cache(id,x,y,label){this.marks.push({cache:id,at:[x,y],label:label||'Data',col:'#6fe3ff'})}
  tick(dt){
    if(this.over)return;
    for(const k of this.marks)if(k.cache&&!k.got&&this.near(ME,...k.at,2.4).length){k.got=true;this.found.push(k.cache);const I=INTEL[k.cache];sfx('ready');msg('Intelligence recovered: '+I.title,'ok');if(this.quiet())say('Intelligence data acquired','intel',2);if(!CAMP.save.intel.includes(k.cache)){CAMP.save.intel.push(k.cache);campStore()}this.dirty=true;if(this.onIntel)this.onIntel(k.cache)}
    this.marks=this.marks.filter(k=>!k.got&&!(k.until<time));
    if(this.clock&&this.clock.t>0)this.clock.t=Math.max(0,this.clock.t-dt);
    if((this.huntT-=dt)<=0){this.huntT=1.5;this.tickHunt();if(!this.count(ME)&&!this.d.alone)this.lose('Nothing is left of your force.')}
    this.tickRadio(dt);this.step(dt);
    if(this.over)campEnd(this.over.win,this.over.why)}
}
/* called by newWorld (game.js) once the empty battlefield stands, and by startGame when it can be seen */
function campSetup(){OP.d.setup(OP);for(const b of blds)if(b.side===ME)b.seen=true}
function campStart(){const s=OP.d.start;if(s){const c=OP.p(...s);cam.x=c.x;cam.y=c.y;clampCam()}OP.go(OP.d.script(OP));OP.dirty=true;commsShow(null);document.body.classList.add('mission');if(!DESK&&!OP.allow.size)trayOpen=false}
/* the camera glides to a place the script points at; any order of the player's own takes it back */
function campCam(dt){const g=OP&&OP.look_;if(!g)return;if(drag||keys['arrowleft']||keys['arrowright']||keys['arrowup']||keys['arrowdown']){OP.look_=null;return}
  const k=1-Math.exp(-dt*3.2);cam.x+=(g.x-cam.x)*k;cam.y+=(g.y-cam.y)*k;if(Math.hypot(g.x-cam.x,g.y-cam.y)<6)OP.look_=null}

/* ---------- in the match: radio, objectives, clock, marks ---------- */
const campPic=who=>'tex/campaign/'+CAST[who].pic+'.webp';
function commsShow(l){const E=$('#comms');if(!l){E.classList.remove('on');return}const C=CAST[l.who];
  $('#cmPic').src=campPic(l.who);$('#cmName').textContent=campTxt(C.name);$('#cmRole').textContent=C.role;$('#cmText').textContent=l.text;E.dataset.who=l.who;E.classList.remove('on');void E.offsetWidth;E.classList.add('on')}
const clockTxt=t=>{t=Math.ceil(t);return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')};
function campHud(){
  const on=!!OP&&state==='play';$('#goals').hidden=!on;if(!on){$('#mClock').hidden=true;return}
  const c=OP.clock;$('#mClock').hidden=!c;if(c){$('#mClock b').textContent=clockTxt(c.t);$('#mClock span').textContent=c.label;$('#mClock').classList.toggle('low',c.t<30)}
  if(!OP.dirty)return;OP.dirty=false;
  const row=o=>`<li class="${o.st}${o.bonus?' bonus':''}${o.t>3&&time-o.t<1?' new':''}"><i></i><span>${o.text}</span></li>`,A=OP.objs.filter(o=>!o.bonus),B=OP.objs.filter(o=>o.bonus);
  /* what is done stays for the record, but only the last two of them, so that the list does not cover the battlefield */
  const old=A.filter(o=>o.st!=='open').slice(-2),now=A.filter(o=>o.st==='open');
  $('#goalList').innerHTML=[...old,...now].map(row).join('')+(B.length?'<li class="hd">Bonus</li>'+B.map(row).join(''):'')}
const markAt=o=>{const a=typeof o.at==='function'?o.at():o.at;if(!a)return null;return Array.isArray(a)?OP.p(...a):a.dead?null:{x:a.x,y:a.y}};
/* marks on the battlefield, drawn over the picture: brackets and a pointer at the edge for objectives, a diamond for intelligence */
function campMarks(){
  if(!OP||state!=='play')return;const t=performance.now()/1000,L=[];
  for(const o of OP.objs)if(o.st==='open'&&o.at){const p=markAt(o);if(p)L.push({p,col:o.bonus?'#7cc8ff':'#ffd27a',label:o.tag||'',edge:!o.bonus})}
  for(const k of OP.marks)L.push({p:OP.p(...k.at),col:k.col,label:k.label,dia:!!k.cache});
  for(const u of units)if(u.hero&&!u.dead&&u.side===ME)L.push({p:{x:u.x,y:u.y},col:'#8dff9f',label:u.nm,name:true});
  const vw=W-sideW(),m=34*UIS;
  for(const q of L){const h=hAt(q.p.x,q.p.y)+(q.name?20:12),s=toScreen(q.p.x,h,q.p.y);let {x,y}=s;const out=s.behind||x<m||y<m||x>vw-m||y>H-m;
    if(out){if(!q.edge)continue;const dx=q.p.x-cam.x,dy=q.p.y-cam.y,a=Math.atan2(dx*Math.sin(yaw)+dy*Math.cos(yaw),dx*Math.cos(yaw)-dy*Math.sin(yaw)),cx=vw/2,cy=H/2,k=Math.min((vw/2-m)/Math.abs(Math.cos(a)||1e-6),(H/2-m)/Math.abs(Math.sin(a)||1e-6));x=cx+Math.cos(a)*k;y=cy+Math.sin(a)*k;
      ox.save();ox.translate(x,y);ox.rotate(a);ox.scale(UIS,UIS);ox.globalAlpha=.75+.25*Math.sin(t*4);ox.beginPath();ox.moveTo(15,0);ox.lineTo(-9,-11);ox.lineTo(-4,0);ox.lineTo(-9,11);ox.closePath();ox.fillStyle=q.col;ox.fill();ox.lineWidth=2;ox.strokeStyle='rgba(10,8,2,.85)';ox.stroke();ox.restore();continue}
    ox.save();ox.translate(x,y);ox.scale(UIS,UIS);ox.lineJoin='round';
    if(!q.name){const b=q.dia?0:Math.sin(t*3)*2,r=q.dia?9:17+b;ox.beginPath();
      if(q.dia){const y0=-16+Math.sin(t*2.6)*3;ox.moveTo(0,y0-r);ox.lineTo(r*.72,y0);ox.lineTo(0,y0+r);ox.lineTo(-r*.72,y0);ox.closePath();ox.fillStyle=q.col;ox.globalAlpha=.9;ox.shadowColor=q.col;ox.shadowBlur=14;ox.fill();ox.shadowBlur=0;ox.globalAlpha=1}
      else for(const [a,c] of [[-1,-1],[1,-1],[1,1],[-1,1]]){ox.moveTo(a*r,c*(r-8));ox.lineTo(a*r,c*r);ox.lineTo(a*(r-8),c*r)}
      ox.lineWidth=q.dia?2:4.5;ox.strokeStyle='rgba(6,8,6,.8)';ox.stroke();if(!q.dia){ox.lineWidth=2.2;ox.strokeStyle=q.col;ox.stroke()}}
    if(q.label){ox.font='700 13px Rajdhani,Arial Narrow,sans-serif';ox.textAlign='center';const ty=q.name?-14:q.dia?-34:-25;ox.lineWidth=4;ox.strokeStyle='rgba(4,8,6,.85)';ox.strokeText(q.label.toUpperCase(),0,ty);ox.fillStyle=q.col;ox.fillText(q.label.toUpperCase(),0,ty)}
    ox.restore()}}
function campRadar(S,q){
  if(!OP)return;const k=(performance.now()/900)%1;
  const dot=(p,col,dia)=>{mx.save();mx.translate(p.x/T*S,p.y/T*S);mx.scale(q,q);if(dia){mx.rotate(Math.PI/4);mx.fillStyle='rgba(0,0,0,.7)';mx.fillRect(-5,-5,10,10);mx.fillStyle=col;mx.fillRect(-3.4,-3.4,6.8,6.8)}
    else{mx.strokeStyle=col;mx.lineWidth=2.4;mx.beginPath();mx.arc(0,0,6,0,6.3);mx.stroke();mx.globalAlpha=1-k;mx.beginPath();mx.arc(0,0,6+k*9,0,6.3);mx.stroke()}mx.restore()};
  for(const o of OP.objs)if(o.st==='open'&&o.at){const p=markAt(o);if(p)dot(p,o.bonus?'#7cc8ff':'#ffd27a')}
  for(const m of OP.marks)dot(OP.p(...m.at),m.col,!!m.cache)}

/* ---------- starting, ending ---------- */
/* the lobby's map and weather come back when the campaign is left */
function campKeep(){if(!CAMP.keep)CAMP.keep=[pickMap,pickWx]}
function campLeave(){CAMP.cur=null;if(CAMP.keep){[pickMap,pickWx]=CAMP.keep;CAMP.keep=null}}
function campSetupOf(d){const s=d.sides;return {seed:(vr()*1e9)|0,facs:s.map(q=>q.fac),cols:s.map(q=>q.col),corners:s.map(q=>q.corner),teams:s.map(q=>q.team||0),ai:s.map(q=>!!q.ai),noYard:s.map(q=>!q.yard),max:s.map(q=>q.max?Math.round(q.max*{easy:.65,normal:1,hard:1.4}[CAMP.diff]):0),
  diffs:s.map(()=>CAMP.diff),credits:Math.round(d.credits*{easy:1.4,normal:1,hard:.85}[CAMP.diff]),names:s.map((q,i)=>i?q.name:null),mis:d.key}}
function campLaunch(){
  const d=campMission(CAMP.cur);campHush();campKeep();pickMap=campMap(d);pickWx=d.wx||'clear';const L=campSetupOf(d);$('#camp').hidden=true;$('#brief').hidden=true;
  loadMatch(curMap=MAPS[pickMap],L,()=>startGame(CAMP.diff,L),{wx:pickWx,title:d.title,sub:'Mission '+d.no+' \u00b7 '+MAPS[pickMap].name})}
const RIBBON=(on,l)=>`<span class="rib${on?' on':''}">${l}</span>`;
const medalOf=r=>!r?'none':r.diff==='hard'?'gold':r.diff==='normal'?'silver':'bronze';
const medalSvg=k=>`<svg class="medal ${k}" viewBox="0 0 48 60" aria-hidden="true"><path d="M13 2h22l-6 22H19z" class="mR"/><path d="M20 2h8l-2 22h-4z" class="mS"/><path d="M24 20l5 6 8-1-1 8 6 5-6 5 1 8-8-1-5 6-5-6-8 1 1-8-6-5 6-5-1-8 8 1z" class="mB"/><path d="M24 28l5 9-3 11h-4l-3-11z" class="mC"/></svg>`;
function campEnd(win,why){
  const d=OP.d,B=OP.objs.filter(o=>o.bonus),all=B.length>0&&B.every(o=>o.st==='done'),intel=d.intel.every(k=>CAMP.save.intel.includes(k)),rank={easy:0,normal:1,hard:2};
  campHush();commsShow(null);say(win?'Mission accomplished':'Mission failed','end',0);state='over';document.body.classList.add('over');document.body.classList.remove('mission');sfx(win?'win':'lose');
  if(win){const o=CAMP.save.done[d.key];CAMP.save.done[d.key]={diff:o&&rank[o.diff]>rank[CAMP.diff]?o.diff:CAMP.diff,bonus:!!(o&&o.bonus)||all,intel};campStore()}
  $('#ovTitle').textContent=win?'Mission accomplished':'Mission failed';$('#ovTitle').hidden=false;$('#ovTitle').classList.toggle('lost',!win);
  $('#ovText').textContent=win?d.after:why||'Your force has been destroyed.';showPanel('end');$('#ovTitle').hidden=false;
  $('#mResult').innerHTML=(win?`<div class="mrTop">${medalSvg(medalOf({diff:CAMP.diff}))}<div><b>${d.title}</b><span>${{easy:'Easy',normal:'Normal',hard:'Hard'}[CAMP.diff]} \u00b7 ${clockTxt(time)}</span><div>${RIBBON(all,'Bonus objectives')}${RIBBON(intel,'Intelligence')}</div></div></div>`:'')+
    `<ul class="goalList">${OP.objs.map(o=>`<li class="${o.st==='open'&&!win?'fail':o.st}${o.bonus?' bonus':''}"><i></i><span>${o.text}</span></li>`).join('')}</ul>`;
  $('#mResult').hidden=false;$('#againBtn').hidden=false;$('#againBtn').textContent=win?'Play again':'Try again';$('#menuBtn2').textContent=win?'Continue':'Campaign';$('#againBtn').classList.toggle('go',!win);$('#menuBtn2').classList.toggle('go',win);$('#overlay').hidden=false}
function campEndClear(){$('#mResult').hidden=true;$('#againBtn').textContent='Play again';$('#menuBtn2').textContent='Main menu';$('#againBtn').classList.add('go');$('#menuBtn2').classList.remove('go')}

/* ---------- briefing: the character speaks to the player from the screen ---------- */
const BRIEF={i:0,t:0,iv:0,go:null};
function briefShow(L,title,go){campHush();BRIEF.L=L;BRIEF.i=-1;BRIEF.go=go;$('#brTitle').textContent=title;$('#brief').hidden=false;briefNext()}
function briefNext(){
  clearInterval(BRIEF.iv);clearTimeout(BRIEF.to);const i=++BRIEF.i,l=BRIEF.L[i];if(!l){briefEnd();return}
  const C=CAST[l[0]],text=campTxt(l[1]),E=$('#brief'),same=E.dataset.who===l[0];E.dataset.who=l[0];if(!same){$('#brPic').src=campPic(l[0]);const f=$('#brFeed');f.classList.remove('cut');void f.offsetWidth;f.classList.add('cut');sfx('radio')}
  $('#brName').textContent=campTxt(C.name);$('#brRole').textContent=C.role;const T_=$('#brText');T_.textContent='';let n=0;$('#brNext').textContent=i===BRIEF.L.length-1?'Continue':'Next';
  BRIEF.iv=setInterval(()=>{n+=2;T_.textContent=text.slice(0,n);if(n>=text.length)clearInterval(BRIEF.iv)},34);
  const on=said=>{if(BRIEF.i!==i)return;BRIEF.to=setTimeout(()=>{if(BRIEF.i===i&&!$('#brief').hidden)briefNext()},said===false?900+text.length*62:700)};BRIEF.full=()=>{clearInterval(BRIEF.iv);T_.textContent=text};
  if(!campSpeak(l[0],text,on,voxId(...l)))BRIEF.to=setTimeout(on,900+text.length*62)}
function briefEnd(){clearInterval(BRIEF.iv);clearTimeout(BRIEF.to);campHush();delete $('#brief').dataset.who;const g=BRIEF.go;BRIEF.go=null;if(g)g()}

/* out of a mission (Exit, or the result's button): back to the campaign map instead of the main menu */
function campQuit(){document.body.classList.remove('mission');campHush();commsShow(null);OP=null;if(CAMP.cur)campScreen()}

/* ---------- the campaign map ---------- */
function campScreen(k){
  campHush();campLeave();$('#brief').hidden=true;$('#camp').hidden=false;$('#cpBack').src='tex/campaign/front.webp';
  CAMP.sel=k||CAMP.sel||(MISSIONS.find(d=>campOpen(d)&&!CAMP.save.done[d.key])||MISSIONS[0]).key;campRender()}
function campRender(){
  const d=campMission(CAMP.sel),r=CAMP.save.done[d.key];campPane('mission');
  $('#cpNodes').innerHTML=MISSIONS.map(m=>{const op=campOpen(m),q=CAMP.save.done[m.key];return `<button type="button" class="node${m===d?' on':''}${q?' done':op?' open':' shut'}" data-k="${m.key}" style="left:${m.pos[0]}%;top:${m.pos[1]}%" aria-label="Mission ${m.no}: ${m.title}${q?' (finished)':op?'':' (locked)'}"><i></i><span>${op?m.title:'Locked'}</span></button>`}).join('');
  $('#cpNo').textContent='Mission '+d.no+' \u00b7 '+d.place;$('#cpTitle').textContent=d.title;$('#cpText').textContent=campOpen(d)?d.text:'Finish '+d.needs.filter(k=>!CAMP.save.done[k]).map(k=>campMission(k).title).join(' and ')+' to open this mission.';
  $('#cpGoals').hidden=!campOpen(d);$('#cpGoals').innerHTML=d.goals.map(g=>`<li>${g}</li>`).join('');
  /* what is left of an earlier win: one line, and nothing at all before the first */
  const won=r&&[`Finished on ${{easy:'Easy',normal:'Normal',hard:'Hard'}[r.diff]}`,r.bonus&&'all bonuses',d.intel.every(k=>CAMP.save.intel.includes(k))&&'all intelligence'].filter(Boolean).join(', ');
  $('#cpMission').classList.toggle('won',!!r);$('#cpMedal').hidden=!r;$('#cpMedal').innerHTML=r?medalSvg(medalOf(r))+`<span>${won}</span>`:'';
  for(const b of $('#cpDiff').children){b.classList.toggle('on',b.dataset.v===CAMP.diff);b.setAttribute('aria-pressed',b.dataset.v===CAMP.diff)}
  $('#cpGo').disabled=!campOpen(d);$('#cpGo').textContent=r?'Play again':'Start mission'}
function campPane(p){$('#cpMission').hidden=p!=='mission';$('#cpIntel').hidden=p!=='intel';$('#cpDiff').hidden=$('#cpGo').hidden=p==='intel';$('#cpIntelBtn').textContent=p==='intel'?'Back to the mission':'Intelligence'+(CAMP.save.intel.length?` (${CAMP.save.intel.length})`:'');
  if(p==='intel')$('#cpIntelList').innerHTML=CAMP.save.intel.filter(k=>INTEL[k]).map(k=>`<details><summary>${INTEL[k].title}</summary><p>${campTxt(INTEL[k].text)}</p></details>`).join('')||'<p class="cpNone">Nothing yet. Data you recover on the battlefield is filed here.</p>'}
{
  const on=(id,f)=>$(id).addEventListener('click',e=>{audioInit();sfx('click');f(e)});
  on('#playCampBtn',()=>campScreen());
  on('#cpMain',()=>{$('#camp').hidden=true;campLeave()});
  $('#cpNodes').addEventListener('click',e=>{const b=e.target.closest('.node[data-k]');if(!b)return;audioInit();sfx('click');CAMP.sel=b.dataset.k;campRender()});
  on('#cpDiff',e=>{const b=e.target.closest('button');if(!b)return;CAMP.diff=b.dataset.v;campStore();campRender()});
  on('#cpIntelBtn',()=>campPane($('#cpIntel').hidden?'intel':'mission'));
  on('#cpGo',()=>{const d=campMission(CAMP.sel);CAMP.cur=d.key;voxPreload(d.key);matchAsk(MAPS[campMap(d)],d.sides.map(s=>s.fac));$('#camp').hidden=true;briefShow(d.brief,d.title,campLaunch)});
  on('#brNext',briefNext);on('#brSkip',()=>briefEnd());
  $('#goalBtn').addEventListener('click',()=>{$('#goals').classList.toggle('shut');sfx('click')});
  /* the keys of the briefing: on with space, out with Escape */
  addEventListener('keydown',e=>{if($('#brief').hidden)return;if(e.key==='Escape'){briefEnd();e.stopImmediatePropagation()}else if((e.key===' '||e.key==='Enter')&&e.target.tagName!=='BUTTON'){briefNext();e.preventDefault()}},true);
}
