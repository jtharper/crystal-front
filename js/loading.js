'use strict';
/* ---------- loading screen ----------
   A match starts once its ground, its scenery and the models of every faction in it are here. Meanwhile the screen shows
   the battlefield, who starts where and how far the loading is. Online matches use it too: the player who is ready
   first simply waits a moment for the other one (the turns that arrive early are kept). */
const LOADING={on:false,id:0,t0:0,moved:0,at:0,hide:0};
const LOAD_TIPS=['Harvesters bring crystals to your Refinery. A second Refinery pays for itself quickly.','Low power takes your radar and your defenses offline. Build a Power Plant before you need it.',
  'War Factories repair vehicles parked next to them.','Mined crystals slowly grow back when a field is left alone for a while.','An Outpost Crawler drives out and unfolds into a new place to build.',
  (TOUCH?'Hold down on the ground':'Press A and click')+' to attack-move: your units fight whatever they meet on the way.','Grenades and heavy shells hurt everything near the spot they hit. Spread your soldiers out.',(TOUCH?'Double-tap':'Double-click')+' a unit to select every unit of that type.'];
/* what a match with these factions on this map draws, as a list of checks */
function matchNeeds(M,facs){
  const L=[],sf=[...new Set(facs)].map(f=>'_'+'vsh'[f]),model=k=>L.push(()=>!!(ART.m[k]||ART.failed[k]));
  for(const k of ART_LIST)if(k.endsWith('_n')||sf.some(s=>k.endsWith(s)))model(k);
  scnKeys(M).forEach(model);for(const k of scnPlants(M))L.push(()=>!!PLANT.m[k]);L.push(()=>!!(DCL.c||DCL.bad));
  L.push(()=>!!FXT.t||FXT.bad);
  if(G2())gNames(M).forEach((n,i)=>L.push(()=>groundAt(M)>i));
  return L}
function matchAsk(M,facs){for(const f of new Set(facs))artNeed(f);groundNeed(M);scnNeed(M);fxLoad()}
/* M: the map; L: {facs,cols,corners,names,diffs} as in startGame; fn starts the match; o.online: no way back */
function loadMatch(M,L,fn,o){
  o=o||{};const id=++LOADING.id,E=$('#loadScr'),bar=$('#ldBar'),need=matchNeeds(M,L.facs),W=WEATHER.find(w=>w[0]===(o.wx||pickWx)),N=mapSize(M),B=basesFor(N),esc=s=>String(s).replace(/[<&]/g,'');
  if(DESK)for(const im of uiFrames(L.facs[o.online?NET.slot:0]))need.push(()=>im.complete);
  LOADING.on=true;LOADING.t0=LOADING.moved=performance.now();LOADING.at=-1;clearTimeout(LOADING.hide);
  const me=o.online?NET.slot:0,name=k=>L.names&&L.names[k]?L.names[k]:k===me?LOBBY.name||'Commander':'Computer',c=k=>COLORS[L.cols[k]].col;
  E.style.setProperty('--acc',COLORS[L.cols[me]].ui?'#'+new THREE.Color(COLORS[L.cols[me]].ui).getHexString():c(me));
  $('#ldName').textContent=M.name;$('#ldTag').textContent=M.tag+(W&&W[0]!=='clear'?' \u00b7 '+W[1]:'');$('#ldImg').src=mapImage(MAPS.indexOf(M));if(!$('#ldBack').getAttribute('src'))$('#ldBack').src='tex/menu/key2.webp';
  if(o.title){$('#ldName').textContent=o.title;$('#ldTag').textContent=o.sub}
  $('#ldMarks').innerHTML=L.facs.map((f,k)=>{const b=B[L.corners[k]];return `<i style="left:${(b[0]+.5)/N*100}%;top:${(b[1]+.5)/N*100}%;--c:${c(k)}">${k+1}</i>`}).join('');
  $('#ldPl').innerHTML=L.facs.map((f,k)=>`<div class="ldRow" style="--c:${c(k)}"><img src="${emblemURL(f,L.cols[k])}" alt=""><div><b>${esc(name(k))}</b><span>${FACTIONS[f].name}${!o.online&&k!==me&&L.diffs?' \u00b7 '+L.diffs[k][0].toUpperCase()+L.diffs[k].slice(1):''}</span></div></div>`).join('');
  $('#ldTip').textContent=LOAD_TIPS[(vr()*LOAD_TIPS.length)|0];$('#ldBack2').hidden=!!o.online;$('#ldGo').hidden=true;
  E.hidden=false;E.classList.remove('out');bar.style.width='0%';matchAsk(M,L.facs);
  const go=()=>{if(id!==LOADING.id||!LOADING.on)return;clearInterval(LOADING.iv);bar.style.width='96%';$('#ldTxt').textContent='Deploying';$('#ldGo').hidden=true;$('#ldBack2').hidden=true;
    /* building the battlefield blocks the page for a moment: let the last state of the bar be drawn first */
    requestAnimationFrame(()=>setTimeout(()=>{if(id!==LOADING.id)return;LOADING.on=false;try{fn()}finally{bar.style.width='100%';let n=0;const f=()=>{if(id!==LOADING.id)return;if(++n<3){requestAnimationFrame(f);return}E.classList.add('out');LOADING.hide=setTimeout(()=>{E.hidden=true},450)};requestAnimationFrame(f)}},30))};
  const look=()=>{if(id!==LOADING.id)return;const now=performance.now(),n=need.reduce((a,f)=>a+(f()?1:0),0);if(n!==LOADING.at){LOADING.at=n;LOADING.moved=now}
    bar.style.width=(4+90*n/need.length).toFixed(1)+'%';$('#ldTxt').textContent='Loading '+Math.floor(100*n/need.length)+'%';
    if(n===need.length){if(now-LOADING.t0>500)go();return}
    if(!o.online&&now-LOADING.t0>12000)$('#ldGo').hidden=false;
    /* a connection that stands still must not keep the match from starting: simpler stand-ins fill the gaps */
    if(now-LOADING.moved>(o.online?15000:30000)||(o.online&&now-LOADING.t0>45000))go()};
  $('#ldGo').onclick=()=>{sfx('click');go()};clearInterval(LOADING.iv);LOADING.iv=setInterval(look,120);look()}
/* back to the lobby (or the other player is gone): forget the match that was about to start */
function loadStop(){if(!LOADING.on)return;LOADING.on=false;LOADING.id++;clearInterval(LOADING.iv);$('#loadScr').hidden=true}
$('#ldBack2').addEventListener('click',()=>{sfx('click');loadStop();if(CAMP.cur)campScreen()});
/* the lobby shows a map: fetch what it needs while the player is still choosing */
let lobbyAskT=0;function lobbyAsk(M,facs){clearTimeout(lobbyAskT);lobbyAskT=setTimeout(()=>{if(state==='menu'&&M)matchAsk(M,facs.filter(f=>f>=0))},700)}
/* start a skirmish through the loading screen */
function startMatch(dk){if(CAMP.cur){campLaunch();return}const L=lobbyResolve();loadMatch(MAPS[pickMap],L,()=>startGame(dk,null,L))}
