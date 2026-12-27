'use strict';
/* ---------- cursor lock (desktop) ----------
   Keeps the mouse inside the game during a match, so scrolling at a screen edge never slides onto another monitor.
   Browsers do this with "pointer lock": the real cursor disappears and only movement is reported. The game draws its
   own cursor, keeps its position, and routes every press to whatever is under it: the battlefield, the minimap or a
   HUD button. Esc (or opening the game menu) frees the cursor; resuming or clicking the battlefield locks it again. */
const PL={want:true,on:false,x:0,y:0,cap:null,press:null,lostAt:0,quiet:false,clk:{t:0,x:0,y:0,n:0},el:null,hov:null};
try{PL.want=localStorage.getItem('cf-lock')!=='0'}catch(e){}
const plCan=()=>!TOUCH&&!!cvs.requestPointerLock;
function plWanted(){return PL.want&&plCan()&&state==='play'&&escEl.hidden&&!(typeof NET!=='undefined'&&NET.ended)}
function plRequest(){if(!plWanted()||document.pointerLockElement)return;try{const r=cvs.requestPointerLock();if(r&&r.catch)r.catch(()=>{})}catch(e){}}
function plRelease(){if(document.pointerLockElement){PL.quiet=true;document.exitPointerLock()}}
/* ---- the cursor shows what a click or an order would do where it points: attack, move, harvest, enter, deploy, no way there ----
   Pictures of 32 x 32: [point that counts, drawing, cursor of the browser that comes closest] */
/* light, middle and dark metal of the faction, for the arrow, the wrench and the coin */
const CUR_COL={v:['#fff8e4','#e0b050','#6d4a14'],s:['#ffe9e0','#e4553a','#5a140c'],h:['#f6ecff','#b98cf4','#43257c']};
const CUR=(()=>{
  const four=(d,o)=>[0,90,180,270].map(a=>`<path d="${d}" transform="rotate(${a} 16 16)" ${o||''}/>`).join(''),ink='stroke="#0a0c0b" stroke-width="1.5" stroke-linejoin="round" paint-order="stroke"';
  const arrow=(x)=>`<path d="M2.5 2 25 14.6l-9 2.2 5.2 9.6-4.6 2.5-5.2-9.6-6.7 6.3z" fill="url(#m)" stroke="#0a0c0b" stroke-width="1.7" stroke-linejoin="round"/><path d="M4.8 5.6 19.6 14l-7 1.7z" fill="#fff" fill-opacity=".45"/>${x||''}`;
  return {
    arrow:[2,2,arrow(),'default'],
    place:[2,2,arrow(`<path d="M20 25h4v-4h3v4h4v3h-4v4h-3v-4h-4z" fill="#7dff95" ${ink}/>`),'copy'],
    turn:[16,16,`<path d="M7.2 19.5A9.4 9.4 0 1 1 24.8 19.5l3.4 1.2-6.6 5.4-2-8.2 2.6.9a6.6 6.6 0 1 0-12.4 0l2.6-.9-2 8.2-6.6-5.4z" fill="#7dff95" ${ink}/>`,'grabbing'],
    select:[16,16,`<g class="cPulse">${four('M5 12V5h7v2.6H7.6V12z',`fill="#d8ffdf" ${ink}`)}</g>`,'pointer'],
    move:[16,16,`<g class="cPulse">${four('M16 1.5l5.2 6-2 1.8L16 5.8l-3.2 3.5-2-1.8z',`fill="#6dff86" ${ink}`)}</g><circle cx="16" cy="16" r="2.1" fill="#d8ffdf" ${ink}/>`,'default'],
    attack:[16,16,`<g class="cTurn">${four('M16 11.6l-3.3-8.4h6.6z',`fill="#ff4b34" ${ink}`)}</g><circle cx="16" cy="16" r="9.6" fill="none" stroke="#0a0c0b" stroke-width="3.4"/><circle cx="16" cy="16" r="9.6" fill="none" stroke="#ff4b34" stroke-width="1.7"/><circle cx="16" cy="16" r="1.7" fill="#ffd9d0" ${ink}/>`,'crosshair'],
    amove:[16,16,`<g class="cTurn">${four('M16 11.4l-3-7.4h6z',`fill="#ffa63a" ${ink}`)}</g><circle cx="16" cy="16" r="9.6" fill="none" stroke="#0a0c0b" stroke-width="3.4"/><circle cx="16" cy="16" r="9.6" fill="none" stroke="#ffa63a" stroke-width="1.7" stroke-dasharray="7.5 7.58"/><circle cx="16" cy="16" r="1.7" fill="#fff0d8" ${ink}/>`,'crosshair'],
    harvest:[16,18,`<path d="M16 2l5.4 7.6-1.8 15-3.6 4.4-3.6-4.4-1.8-15z" fill="#2fd455" ${ink}/><path d="M16 2l5.4 7.6L16 13z" fill="#c9ffd4"/><path d="M16 13v16l-3.6-4.4-1.8-15z" fill="#12792e"/><path d="M6.5 14l2.6 4-.8 7.4-2 2-2-2-.4-7.4z" fill="#2fd455" ${ink}/><path d="M25.5 14l2.6 4-.6 7.4-2 2-2-2-.6-7.4z" fill="#1fae42" ${ink}/>`,'pointer'],
    enter:[16,16,`<path d="M5 20v7h22v-7h-3.4v3.6H8.4V20z" fill="#ffd76a" ${ink}/><g class="cDrop"><path d="M16 19l-6-7h3.8V3h4.4v9H22z" fill="#6dff86" ${ink}/></g>`,'pointer'],
    deploy:[16,16,`<g class="cPulse">${four('M16 1.2l5 5.4h-3.3V11h-3.4V6.6H11z',`fill="#ffd76a" ${ink}`)}</g><rect x="13" y="13" width="6" height="6" fill="#fff3cf" ${ink}/>`,'pointer'],
    no:[16,16,`<circle cx="16" cy="16" r="9.4" fill="none" stroke="#0a0c0b" stroke-width="6.4"/><path d="M9.5 22.5l13-13" stroke="#0a0c0b" stroke-width="6"/><circle cx="16" cy="16" r="9.4" fill="none" stroke="#ff5a42" stroke-width="3.2"/><path d="M9.5 22.5l13-13" stroke="#ff5a42" stroke-width="3"/>`,'not-allowed'],
    repair:[6,6,`<path d="M12.6 3.2a7.4 7.4 0 0 0-9 9l4.2-3.6 3.6 1.2 1 3.4-3.8 3.9a7.4 7.4 0 0 0 7.2-1.6L26 25.8l3-3L18.4 12.2a7.4 7.4 0 0 0-5.8-9z" fill="url(#m)" ${ink}/>`,'pointer'],
    sell:[16,16,`<circle cx="16" cy="16" r="12.6" fill="#0a0c0b"/><circle cx="16" cy="16" r="11" fill="url(#m)"/><circle cx="16" cy="16" r="8.8" fill="none" stroke="#0a0c0b" stroke-opacity=".5"/><path d="M16 8.2v15.6M20 12.2c-.8-1.3-2.2-1.9-4-1.9-2.4 0-4 1.2-4 2.9 0 4 8.2 2.1 8.2 6.1 0 1.8-1.7 3-4.2 3-1.9 0-3.5-.8-4.3-2.1" fill="none" stroke="#0a0c0b" stroke-width="2.2" stroke-linecap="round"/>`,'pointer'],
    rift:[16,16,`<g class="cTurn">${four('M16 2.5c5 .6 8.6 3.6 10 8l-3.2.9c-1-3-3.5-5.1-6.8-5.7z',`fill="#c79bff" ${ink}`)}</g><circle cx="16" cy="16" r="3" fill="#f3e8ff" ${ink}/>`,'crosshair']}})();
const curSvg=(k,f)=>{const [a,b,c]=CUR_COL[f]||CUR_COL.v;return `<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><defs><linearGradient id="m" x1="0" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="${a}"/><stop offset=".5" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient></defs>${CUR[k][2]}</svg>`};
const curUrl={};
function curKind(x,y){
  if(place)return place.turned?'turn':'place';if(mode)return CUR[mode]?mode:'arrow';if(drag&&Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>5)return 'arrow';
  const us=sel.filter(u=>u.k==='u'&&!u.dead&&u.side===ME),px=pxUnit();
  /* only a building near the cursor is worth a closer look */
  const near=b=>{if(b.k==='u')return true;const p=toScreen(b.x,16,b.y);return !p.behind&&Math.hypot(p.x-x,p.y-y)<Math.max(b.w,b.h)*T*1.1*px};
  if(us.length){const e=pickScreen(x,y,e=>e.side!==ME&&!ally(ME,e.side)&&!e.dead&&seenBy0(e)&&near(e));if(e)return e.k==='b'&&us.every(u=>UDEF[u.type].eng)?'enter':us.some(u=>u.type!=='harv')?'attack':'move'}
  const o=pickScreen(x,y,e=>e.side===ME&&!e.dead&&near(e));if(o)return us.includes(o)&&UDEF[o.type]&&UDEF[o.type].deploy?'deploy':'select';
  if(!us.length)return pickScreen(x,y,e=>e.k==='b'&&!e.dead&&(e.side<0||visNow(e))&&near(e))?'select':'arrow';
  const w=screenToWorld(x,y);if(!w||w.x<0||w.y<0||w.x>=WW||w.y>=WH)return 'no';const i=ti(w.x,w.y);
  if(cry[i]>0&&us.some(u=>u.type==='harv'))return 'harvest';return ter[i]&&ter[i]!==5&&vis[i]&&!us.some(u=>u.air)?'no':'move'}
let curT=0,curK='',curF='',curOn=null;
function curTick(){
  if(TOUCH||state!=='play')return;const now=performance.now();if(now-curT<90)return;curT=now;
  const u=PL.on?plUnder():'map',k=u==='map'?curKind(PL.on?PL.x:mouse.x,PL.on?PL.y:mouse.y):'arrow',f='vsh'[sides[ME].fac];if(k===curK&&f===curF&&curOn===PL.on)return;curK=k;curF=f;curOn=PL.on;
  if(PL.on){PL.el.innerHTML=curSvg(k,f);PL.el.style.setProperty('--hx',CUR[k][0]/32);PL.el.style.setProperty('--hy',CUR[k][1]/32)}
  else cvs.style.cursor=curUrl[f+k]||(curUrl[f+k]=`url("data:image/svg+xml,${encodeURIComponent(curSvg(k,f))}") ${CUR[k][0]} ${CUR[k][1]},${CUR[k][3]}`)}
/* the drawn cursor */
PL.el=document.createElement('div');PL.el.id='vcur';PL.el.hidden=true;
$('#stage').appendChild(PL.el);
function plDraw(){PL.el.style.transform=`translate(${PL.x}px,${PL.y}px)`}
/* what is under the drawn cursor: 'map', 'mm' (minimap) or a HUD element */
function plUnder(){const r=cvs.getBoundingClientRect(),el=document.elementFromPoint(r.left+PL.x,r.top+PL.y);
  if(!el||el===cvs||el.id==='ov'||el.id==='wxVeil'||el.id==='stage')return 'map';if(el===mm||mm.contains(el))return 'mm';return el}
function plSend(target,type,src,extra){const r=cvs.getBoundingClientRect();
  target.dispatchEvent(new PointerEvent(type,Object.assign({bubbles:true,cancelable:true,clientX:r.left+PL.x,clientY:r.top+PL.y,pointerId:1,pointerType:'mouse',isPrimary:true,
    button:src.button,buttons:src.buttons,shiftKey:src.shiftKey,ctrlKey:src.ctrlKey,altKey:src.altKey,metaKey:src.metaKey},extra||{})))}
/* hover highlight for HUD buttons (CSS :hover can't follow a drawn cursor) */
function plHover(el){const b=el&&el!=='map'&&el!=='mm'?el.closest('button,.bt,.stb'):null;if(b===PL.hov)return;
  /* hover cards and highlights need enter / leave events, which a locked mouse never produces */
  const pe=(t,type)=>t.dispatchEvent(new PointerEvent(type,{bubbles:false,pointerType:'mouse',pointerId:1}));
  if(PL.hov){PL.hov.classList.remove('plHov');pe(PL.hov,'pointerleave')}PL.hov=b;if(b){b.classList.add('plHov');pe(b,'pointerenter')}}
document.addEventListener('pointerlockchange',()=>{
  const on=document.pointerLockElement===cvs;
  if(on&&!PL.on){PL.on=true;PL.x=Math.max(0,Math.min(W-1,mouse.x||W/2));PL.y=Math.max(0,Math.min(H-1,mouse.y||H/2));mouse.in=true;ptrMouse=true;PL.el.hidden=false;document.body.classList.add('plOn');plDraw()}
  else if(!on&&PL.on){PL.on=false;PL.el.hidden=true;document.body.classList.remove('plOn');PL.cap=null;PL.press=null;plHover(null);PL.lostAt=performance.now();
    /* Esc pressed (the browser frees the cursor itself): show the game menu, like Esc normally does */
    if(!PL.quiet&&state==='play'&&escEl.hidden)openEsc();PL.quiet=false}
});
document.addEventListener('mousemove',e=>{if(!PL.on)return;
  PL.x=Math.max(0,Math.min(W-1,PL.x+e.movementX));PL.y=Math.max(0,Math.min(H-1,PL.y+e.movementY));plDraw();
  const u=plUnder();plHover(PL.cap?null:u);
  if(PL.cap){plSend(PL.cap,'pointermove',e);return}
  /* over the battlefield or radar: a real move there. Over the console / panels: just track the position (no map hover) */
  if(u==='map'||u==='mm')plSend(u==='mm'?mm:cvs,'pointermove',e);else{mouse.x=PL.x;mouse.y=PL.y;mouse.in=true}
});
document.addEventListener('mousedown',e=>{if(!PL.on)return;e.preventDefault();
  const u=plUnder();
  if(u==='map'||u==='mm'){PL.cap=u==='mm'?mm:cvs;plSend(PL.cap,'pointerdown',e);return}
  PL.press={el:u,button:e.button};
},true);
document.addEventListener('mouseup',e=>{if(!PL.on)return;
  if(PL.cap){const c=PL.clk,now=performance.now();c.n=now-c.t<350&&Math.hypot(PL.x-c.x,PL.y-c.y)<6?c.n+1:1;c.t=now;c.x=PL.x;c.y=PL.y;
    plSend(PL.cap,'pointerup',e,{detail:c.n});PL.cap=null;return}
  const p=PL.press;PL.press=null;if(!p)return;const u=plUnder();if(u!==p.el&&!(u instanceof Element&&p.el instanceof Element&&p.el.contains(u)))return;
  /* deliver to the control itself (the press may land on an icon inside it, e.g. an SVG, which has no click()) */
  const t=p.el.closest('button,[role=tab],.bt,.stb,.sbGrp,.sbCard,a,label')||p.el,mods={bubbles:true,cancelable:true,ctrlKey:e.ctrlKey,shiftKey:e.shiftKey,metaKey:e.metaKey,altKey:e.altKey};
  if(p.button===0){if(!t.disabled)t.dispatchEvent(new MouseEvent('click',Object.assign({button:0,detail:1},mods)))}
  else if(p.button===2)t.dispatchEvent(new MouseEvent('contextmenu',Object.assign({button:2},mods)));
},true);
/* the wheel scrolls the build list when the cursor is over it, otherwise it zooms (input.js) */
cvs.addEventListener('wheel',e=>{if(!PL.on)return;const u=plUnder();const tr=u instanceof Element&&u.closest('#tray');if(tr){tr.scrollTop+=e.deltaY;e.preventDefault();e.stopImmediatePropagation()}},{capture:true,passive:false});
/* keep the lock in step with the game: none in menus, none while the game menu is open */
function plFrame(){if(PL.on){if(!plWanted())plRelease();else plDraw()}}
/* game-menu toggle */
function plSync(){const b=$('#escLock');if(b){b.hidden=!plCan();b.textContent='Cursor lock: '+(PL.want?'On':'Off')}}
$('#escLock').addEventListener('click',()=>{PL.want=!PL.want;try{localStorage.setItem('cf-lock',PL.want?'1':'0')}catch(e){}plSync();sfx('click')});
plSync();
