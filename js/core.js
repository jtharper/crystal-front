'use strict';
const $=s=>document.querySelector(s);
/* browser game first: touch-specific hints and fullscreen only on phones and tablets */
const TOUCH=matchMedia('(hover:none) and (pointer:coarse)').matches;
/* desktop layout: any window with a mouse, unless it is as small as a phone. UIS and MIS enlarge the interface of a match and the
   menus with the window, so that they cover the same share of a small laptop and of a 4K monitor (all three set in resize) */
let DESK=false,UIS=1,MIS=1;
/* the command sidebar is 314 interface pixels wide (--sw in style.css) */
const sideW=()=>DESK?Math.round(314*UIS):0;
/* camera distance: closest, farthest, at the start of a match. 325 shows about as much of the battlefield as Kane's Wrath does */
const ZMIN=140,zMax=()=>DESK?950:760,zDef=()=>DESK?325:380;
if(TOUCH)document.body.classList.add('touch');
/* how hints call selecting and giving an order */
const PRESS1=TOUCH?'Tap':'Click',PRESS2=TOUCH?'Tap':'Right-click';
const T=32;
/* map size is per map (112 or 84 tiles square); set by setMapSize before a world is generated */
let MW=64, MH=64, WW=MW*T, WH=MH*T;
/* original factions: same stats, different look */
const FACTIONS=[
  {key:'vanguard',name:'Vanguard Coalition',short:'Vanguard',col:'#4da3ff',hex:0x4da3ff,em:0x0a2a50,dark:0x22446e,gl:0x9fd4ff,ge:0x3aa0ff,style:0,color:3,tag:'Rounded armor'},
  {key:'syndicate',name:'Iron Syndicate',short:'Syndicate',col:'#ff5b44',hex:0xff5b44,em:0x501208,dark:0x6a1f17,gl:0xff8a6a,ge:0xff2a08,style:1,color:0,tag:'Spiked steel'},
  {key:'helix',name:'Helix Collective',short:'Helix',col:'#3fe0a0',hex:0x3fe0a0,em:0x0a4030,dark:0x145a48,gl:0x9fffd8,ge:0x18e0a0,style:2,color:2,tag:'Sculpted armor'}
];
const MAPS=[
  {key:'valley',short:'Valley',name:'Verdant Valley',tag:'River crossings',ga:[82,90,50],gb:[112,108,66],dirt:[126,106,78],moss:[60,72,40],grav:[104,98,86],floor:[50,56,34],mud:[64,64,52],
   road:'rgba(112,96,70,.85)',edge:'rgba(60,50,35,.5)',blade:[110,125,60],blades:9000,rock:[.40,.36,.31],rockTh:.64,waterTh:.29,forestTh:.70,ruins:5,
   water:0x2c6670,waterOp:.82,ice:false,tree:'broad',tuft:[[.34,.44,.2],[.12,.14,.06]],sky:0x0a0f0d,hemi:[0xcfe0ff,0x3a3a28,.8],sun:[0xfff0d2,.95],fogT:[1,1.02,1.05,.5],
   mm:['#4b4d35','#2a2d2b','#2c5a63','#2b4426','#55544c','#8a7a5c'],swatch:['#5d6b38','#2b4426','#2c6670']},
  {key:'dunes',dry:1,short:'Dunes',name:'Ash Dunes',tag:'Open desert, mesas',ga:[168,140,96],gb:[190,164,116],dirt:[140,108,74],moss:[152,130,92],grav:[120,104,86],floor:[124,100,72],mud:[96,82,62],
   road:'rgba(88,78,68,.8)',edge:'rgba(60,50,40,.45)',blade:[150,130,80],blades:2600,rock:[.50,.40,.30],rockTh:.62,waterTh:.12,forestTh:.80,ruins:12,
   water:0x3a7f86,waterOp:.85,ice:false,tree:'dead',tuft:[[.55,.47,.3],[.1,.1,.06]],sky:0x14100b,hemi:[0xffe6c4,0x5a4630,.85],sun:[0xffe0b0,1.05],fogT:[1.05,1,.94,.44],
   mm:['#9c8459','#5c4a36','#3a7f86','#6d5a3c','#7d7466','#8a7a5c'],swatch:['#c9a86f','#9c7a4c','#6d5a3c']},
  {key:'frost',short:'Frost',name:'Frostline',tag:'Frozen central lake',ga:[166,175,188],gb:[188,196,208],dirt:[150,156,164],moss:[184,194,206],grav:[118,124,132],floor:[176,184,190],mud:[150,170,186],
   road:'rgba(120,124,130,.8)',edge:'rgba(80,84,90,.45)',blade:[150,156,160],blades:2200,rock:[.42,.45,.5],rockTh:.66,waterTh:.31,forestTh:.64,ruins:5,
   water:0xbfe6f2,waterOp:.93,ice:true,tree:'pine',tuft:[[.76,.79,.82],[.08,.08,.08]],sky:0x0c1116,hemi:[0xdde8f5,0x56626e,.8],sun:[0xf2f6ff,.85],fogT:[.9,.98,1.1,.3],
   mm:['#b8c0c8','#5d646c','#9fd2e2','#3f5a4c','#7a8088','#8a8478'],swatch:['#e6ecf2','#9fd2e2','#3f5a4c']},
  {key:'canyon',dry:1,short:'Canyon',name:'Iron Pass',tag:'Ridges, chokepoints, high ground',ga:[150,98,66],gb:[174,122,84],dirt:[128,84,58],moss:[118,90,62],grav:[112,86,72],floor:[102,72,52],mud:[90,66,50],
   road:'rgba(82,62,50,.8)',edge:'rgba(50,36,28,.45)',blade:[150,112,72],blades:1600,rock:[.54,.34,.24],ridgeH:16,cliff:[104,60,40],ruins:6,
   water:0x3a6f78,waterOp:.85,ice:false,tree:'dead',tuft:[[.55,.41,.27],[.1,.08,.05]],sky:0x150c08,hemi:[0xffdcc0,0x5a3a28,.85],sun:[0xffd4a8,1.05],fogT:[1.06,.98,.9,.44],
   mm:['#94603f','#4e3426','#3a6f78','#5b4632','#7a6a5e','#8a7a60','#5a3826'],swatch:['#b07a52','#6e4630','#4e3426']},
  {key:'delta',short:'Rivers',name:'Twin Rivers',tag:'Four islands, eight bridges',ga:[72,94,58],gb:[100,118,70],dirt:[112,98,72],moss:[50,74,44],grav:[98,96,86],floor:[42,58,34],mud:[58,62,50],
   road:'rgba(106,94,74,.85)',edge:'rgba(60,50,35,.5)',blade:[92,130,60],blades:9500,rock:[.38,.37,.34],ruins:4,
   water:0x2a5f72,waterOp:.84,ice:false,tree:'broad',tuft:[[.32,.44,.2],[.12,.14,.06]],sky:0x0a0f0d,hemi:[0xd0e4ff,0x34402a,.82],sun:[0xfff2d8,.95],fogT:[.98,1.02,1.06,.5],
   mm:['#47553a','#2a2d2b','#2a5f72','#29422a','#55544c','#9a8a68'],swatch:['#58743f','#2a5f72','#8a7a5c']},
  {key:'bowl',dry:1,short:'Bowl',name:'Dust Bowl',tag:'Duel map',size:84,base:48,players:2,storm:'sand',ga:[176,136,92],gb:[198,160,112],dirt:[140,108,74],moss:[152,130,92],grav:[120,104,86],floor:[124,100,72],mud:[96,82,62],
   road:'rgba(88,78,68,.8)',edge:'rgba(60,50,40,.45)',blade:[150,130,80],blades:2600,rock:[.50,.40,.30],rockTh:.62,waterTh:.12,forestTh:.80,ruins:5,
   water:0x3a7f86,waterOp:.85,ice:false,tree:'dead',tuft:[[.55,.47,.3],[.1,.1,.06]],sky:0x14100b,hemi:[0xffe6c4,0x5a4630,.85],sun:[0xffe0b0,1.05],fogT:[1.05,1,.94,.44],
   mm:['#9c8459','#5c4a36','#3a7f86','#6d5a3c','#7d7466','#8a7a5c'],swatch:['#c9a86f','#9c7a4c','#6d5a3c']},
  {key:'cross',short:'Cross',name:'Crossroads',tag:'3-4 player map',size:84,base:48,ga:[82,90,50],gb:[112,108,66],dirt:[126,106,78],moss:[60,72,40],grav:[104,98,86],floor:[50,56,34],mud:[64,64,52],
   road:'rgba(112,96,70,.85)',edge:'rgba(60,50,35,.5)',blade:[110,125,60],blades:5200,rock:[.40,.36,.31],rockTh:.64,waterTh:.29,forestTh:.70,ruins:3,
   water:0x2c6670,waterOp:.82,ice:false,tree:'broad',tuft:[[.34,.44,.2],[.12,.14,.06]],sky:0x0a0f0d,hemi:[0xcfe0ff,0x3a3a28,.8],sun:[0xfff0d2,.95],fogT:[1,1.02,1.05,.5],
   mm:['#4b4d35','#2a2d2b','#2c5a63','#2b4426','#55544c','#8a7a5c'],swatch:['#5d6b38','#2b4426','#2c6670']}
,
  {key:'oasis',dry:1,short:'Oasis',name:'Sandstone Oasis',tag:'Raised expansions, central pools',ga:[176,146,100],gb:[198,170,120],dirt:[146,112,76],moss:[120,128,70],grav:[124,106,86],floor:[70,90,48],mud:[90,96,70],
   road:'rgba(96,84,70,.82)',edge:'rgba(60,50,40,.45)',blade:[140,140,70],blades:3400,rock:[.52,.42,.31],cliff:[132,100,70],ruins:10,
   water:0x2f8a86,waterOp:.84,ice:false,tree:'broad',tuft:[[.5,.5,.28],[.1,.1,.06]],sky:0x14100b,hemi:[0xffe8c8,0x5a4630,.86],sun:[0xffe2b4,1.05],fogT:[1.05,1,.94,.44],
   mm:['#a28a5c','#5c4a36','#2f8a86','#4d5f30','#7d7466','#8a7a5c','#6a5034'],swatch:['#cfae74','#4d5f30','#2f8a86']},
  {key:'crater',dry:1,short:'Crater',name:'Crater Rim',tag:'Central mesa over a chasm',ga:[150,96,64],gb:[176,122,84],dirt:[128,84,58],moss:[118,90,62],grav:[112,86,72],floor:[102,72,52],mud:[40,30,26],
   road:'rgba(82,62,50,.8)',edge:'rgba(50,36,28,.45)',blade:[150,112,72],blades:1600,rock:[.54,.34,.24],ridgeH:14,cliff:[100,58,40],ruins:7,
   water:0x1a1412,waterOp:.97,chasm:true,ice:false,tree:'dead',tuft:[[.55,.41,.27],[.1,.08,.05]],sky:0x150c08,hemi:[0xffdcc0,0x5a3a28,.85],sun:[0xffd4a8,1.05],fogT:[1.06,.98,.9,.44],
   mm:['#94603f','#4e3426','#1c1614','#5b4632','#7a6a5e','#8a7a60','#5a3826'],swatch:['#b07a52','#1c1614','#4e3426']},
  {key:'lake',short:'Lake',name:'Sapphire Lake',tag:'Island lake, river bridges',ga:[96,104,58],gb:[126,120,74],dirt:[128,108,76],moss:[66,80,44],grav:[106,100,88],floor:[48,58,34],mud:[64,66,52],
   road:'rgba(116,100,74,.85)',edge:'rgba(60,50,35,.5)',blade:[112,128,62],blades:8000,rock:[.42,.38,.32],ruins:5,
   water:0x24607a,waterOp:.85,ice:false,tree:'broad',tuft:[[.36,.45,.21],[.12,.14,.06]],sky:0x0a0f0d,hemi:[0xd0e4ff,0x3a3a28,.82],sun:[0xfff0d2,.98],fogT:[1,1.02,1.05,.5],
   mm:['#5a5c3c','#2a2d2b','#24607a','#2b4426','#55544c','#9a8a68','#4a4030'],swatch:['#6b7a42','#24607a','#2b4426']},
  {key:'sea',dry:1,short:'Dune Sea',name:'Dune Sea',tag:'Two-player, crystal plazas',players:2,storm:'sand',ga:[168,140,96],gb:[190,164,116],dirt:[140,108,74],moss:[152,130,92],grav:[120,104,86],floor:[124,100,72],mud:[96,82,62],
   road:'rgba(88,78,68,.8)',edge:'rgba(60,50,40,.45)',blade:[150,130,80],blades:2600,rock:[.50,.40,.30],rockTh:.62,waterTh:.12,forestTh:.80,ruins:12,
   water:0x3a7f86,waterOp:.85,ice:false,tree:'dead',tuft:[[.55,.47,.3],[.1,.1,.06]],sky:0x14100b,hemi:[0xffe6c4,0x5a4630,.85],sun:[0xffe0b0,1.05],fogT:[1.05,1,.94,.44],
   mm:['#9c8459','#5c4a36','#3a7f86','#6d5a3c','#7d7466','#8a7a5c','#5c4a36'],swatch:['#c9a86f','#9c7a4c','#6d5a3c']}
];
const WEATHER=[['clear','Clear'],['night','Night'],['storm','Storm']];
/* player colours are separate from faction style, so 4 players never clash */
const COLORS=[
  {key:'red',name:'Red',col:'#ff4a36',hex:0xff4a36,em:0x501208,dark:0xc0281a,gl:0xff8a6a,ge:0xff2a08},
  {key:'yellow',name:'Yellow',col:'#ffd23a',hex:0xffd23a,em:0x4a3a06,dark:0xd2a210,gl:0xfff09a,ge:0xffd010},
  {key:'green',name:'Green',col:'#2fe08a',hex:0x2fe08a,em:0x0a4030,dark:0x14a868,gl:0x9fffcf,ge:0x10e080},
  {key:'blue',name:'Blue',col:'#3d8bff',hex:0x3d8bff,em:0x0a2a60,dark:0x1f5fd0,gl:0x9fd0ff,ge:0x2a8aff},
  {key:'purple',name:'Purple',col:'#a866ff',hex:0xa866ff,em:0x2a0a50,dark:0x6a2ad0,gl:0xd6b0ff,ge:0x9a40ff},
  {key:'pink',name:'Pink',col:'#ff5fb8',hex:0xff5fb8,em:0x501030,dark:0xd02a88,gl:0xffb0dc,ge:0xff3aa8},
  {key:'orange',name:'Orange',col:'#ff8a1e',hex:0xff8a1e,em:0x4a2006,dark:0xd86a10,gl:0xffc08a,ge:0xff7a10},
  {key:'black',name:'Black',col:'#4b5058',ui:0x9aa4ae,hex:0x2a2d32,em:0x000000,dark:0x17191c,gl:0xb8c2cc,ge:0x7c8894},
  {key:'white',name:'White',col:'#eef1f4',hex:0xeef1f4,em:0x2c2f33,dark:0xc4c9d0,gl:0xffffff,ge:0xdde6ef}];
/* AI players take the most contrasting colours left after the player's pick */
const COL_ORDER=[3,0,2,1,4,6,5,8,7];
let pickCol=-1;try{const c=localStorage.getItem('cf-col');if(c!==null&&c!=='')pickCol=Math.min(COLORS.length-1,Math.max(-1,+c|0))}catch(e){}
/* alliances: sides on the same team (1-4) are allies; team 0 means everyone for themselves */
const teamOf=i=>(typeof sides!=='undefined'&&sides&&sides[i]&&sides[i].team)||100+i;
const enemy=(a,b)=>a>=0&&b>=0&&a!==b&&teamOf(a)!==teamOf(b),ally=(a,b)=>a===b||(a>=0&&b>=0&&teamOf(a)===teamOf(b));
const playerCol=()=>pickCol>=0?pickCol:FACTIONS[pickFac].color;
let pickWx='clear',pickFac=0,pickMap=0,pickPlayers=2,pickDiff='normal',pickMode='skirmish',SANDBOX=false,curMap=MAPS[0];
try{pickPlayers=(+localStorage.getItem('cf-pl'))||2;pickDiff=localStorage.getItem('cf-df')||'normal';pickMode=localStorage.getItem('cf-mode')==='sandbox'?'sandbox':'skirmish'}catch(e){}
pickPlayers=Math.min(4,Math.max(2,pickPlayers|0));if(!['easy','normal','hard'].includes(pickDiff))pickDiff='normal';
try{pickFac=(+localStorage.getItem('cf-fac'))||0;pickMap=(+localStorage.getItem('cf-map'))||0;pickWx=localStorage.getItem('cf-wx')||'clear'}catch(e){}
if(!WEATHER.some(w=>w[0]===pickWx))pickWx='clear';
pickFac=Math.min(2,Math.max(0,pickFac|0));pickMap=Math.min(MAPS.length-1,Math.max(0,pickMap|0));
const facOf=side=>(typeof sides!=='undefined'&&sides&&sides[side])?sides[side].fac:side;
const TCOL=side=>side<0?'#a7aaa2':(typeof sides!=='undefined'&&sides&&sides[side])?COLORS[sides[side].col].col:COLORS[COL_ORDER[side%COL_ORDER.length]].col;
const skinOf=side=>(typeof sides!=='undefined'&&sides&&sides[side])?sides[side].fac*16+sides[side].col:(side<0?-16:side*16+COL_ORDER[side%COL_ORDER.length]);
/* base corners: [flipX, flipY]; bottom-left is always the human player */
const CORNERS=[[0,0],[1,1],[0,1],[1,0]],basesFor=n=>[[8,n-11],[n-9,10],[8,10],[n-9,n-11]];let BASES=basesFor(64);
const mapSize=M=>M.size||112,mapPlayers=M=>M.players||4,mapCorners=M=>mapPlayers(M)===2?[0,1]:[0,1,2,3];
function setMapSize(n){if(n===MW)return;MW=MH=n;WW=WH=n*T;BASES=basesFor(n);if(typeof visResize==='function')visResize()}
const cornerXY=(c,x,y)=>[CORNERS[c][0]?MW-1-x:x,CORNERS[c][1]?MH-1-y:y];
const cornerBox=(c,tx,ty,w,h)=>[CORNERS[c][0]?MW-tx-w:tx,CORNERS[c][1]?MH-ty-h:ty];
const DX=[1,-1,0,0,1,1,-1,-1], DY=[0,0,1,-1,1,-1,1,-1];

/* ---------- data ---------- */
const BDEF={
  yard:{name:'Command Yard',w:3,h:3,hp:1600,vis:8,power:0},
  power:{name:'Power Plant',w:2,h:2,hp:600,cost:300,time:8,power:100,vis:5,req:['yard']},
  refinery:{name:'Refinery',w:3,h:2,hp:900,cost:600,time:14,power:-30,vis:6,req:['power']},
  barracks:{name:'Barracks',w:2,h:2,hp:700,cost:400,time:10,power:-20,vis:6,req:['power']},
  factory:{name:'War Factory',w:3,h:3,hp:1100,cost:900,time:16,power:-30,vis:6,req:['refinery']},
  turret:{name:'Cannon Turret',w:1,h:1,hp:520,cost:350,time:9,power:-15,vis:9,req:['barracks'],range:7.5,dmg:30,rof:1.1,wt:'tcannon',psp:520},
  guard:{name:'Guard Tower',w:1,h:1,hp:420,cost:250,time:7,power:-10,vis:8,req:['barracks'],range:6.5,dmg:10,rof:.45,wt:'bullet',psp:900},
  tech:{name:'Tech Center',w:3,h:3,hp:800,cost:1200,time:18,power:-40,vis:6,req:['factory'],max:1},
  repair:{name:'Repair Bay',w:2,h:2,hp:700,cost:600,time:12,power:-20,vis:6,req:['factory'],max:1},
  shield:{name:'Shield Generator',w:2,h:2,hp:900,cost:900,time:14,power:-40,vis:7,req:['tech'],fac:0},
  spike:{name:'Crystal Spike',w:2,h:2,hp:3000,vis:5,power:0,cap:true},
  radar:{name:'Radar Tower',w:2,h:2,hp:3000,vis:16,power:0,cap:true},
  missile:{name:'Missile Tower',w:1,h:1,hp:500,cost:600,time:12,power:-25,vis:9,req:['tech'],range:8.5,dmg:40,rof:2,wt:'rocket',psp:360},
  /* research lab for unit upgrades (UPG); revealed once a Tech Center stands */
  shrine:{name:'Secret Shrine',w:2,h:2,hp:900,cost:1500,time:20,power:-30,vis:6,req:['tech'],max:1},
  /* deployed by an Outpost Crawler; extends where you may build (zone tiles around it) */
  outpost:{name:'Forward Base',w:3,h:3,hp:1300,cost:1800,vis:9,power:20,zone:8},
  airfield:{name:'Airfield',w:3,h:3,hp:1000,cost:1000,time:16,power:-40,vis:7,req:['factory']}
};
/* roles: gunmen beat infantry; rockets beat vehicles and buildings but barely scratch infantry;
   heavy units are slow and hit hard, light units are fast, cheap and fragile */
/* Proportions follow Kane's Wrath: a rifleman reaches to the fenders of a tank, and four tanks in a row are as long as a Command Yard.
   One world unit is about 0.36 m, a tile 11.5 m. sz: size of the unit compared with its model file, r: its radius in world units,
   n: soldiers in a squad (all of them together are one unit for the game; they fall one by one as it loses health) */
const UDEF={
  rifle:{name:'Rifleman',cost:100,time:5,hp:100,speed:46,range:5,dmg:10,rof:.7,wt:'bullet',psp:900,vis:6,armor:'inf',r:8,sz:.48,n:6,turn:9},
  rocket:{name:'Rocketeer',cost:250,time:8,hp:90,speed:39,range:6.5,dmg:30,rof:2,wt:'rocket',psp:330,vis:6,armor:'inf',r:7,sz:.48,n:3,turn:9},
  gren:{name:'Grenadier',cost:300,time:8,hp:150,speed:32,range:5.5,dmg:38,rof:1.8,wt:'grenade',psp:300,vis:6,armor:'inf',r:7.5,sz:.48,n:4,turn:8},
  sniper:{name:'Marksman',cost:400,time:10,hp:70,speed:41,range:10,dmg:70,rof:2.8,wt:'snipe',psp:1400,vis:10,armor:'inf',r:6,sz:.48,n:2,turn:9,req:['tech']},
  eng:{name:'Engineer',cost:500,time:10,hp:80,speed:44,range:0,dmg:0,rof:1,wt:'bullet',psp:900,vis:6,armor:'inf',r:5,sz:.5,n:1,turn:9,eng:true},
  rift:{name:'Rift Walker',cost:700,time:12,hp:150,speed:45,range:5,dmg:12,rof:.8,wt:'bullet',psp:900,vis:7,armor:'inf',r:5,sz:.54,n:1,turn:9,fac:2},
  tank:{name:'Light Tank',cost:600,time:11,hp:340,speed:67,range:6,dmg:32,rof:1.3,wt:'cannon',psp:560,vis:7,armor:'veh',r:8,sz:.7,turn:6},
  htank:{name:'Heavy Tank',cost:1500,time:20,hp:650,speed:29,range:7,dmg:84,rof:2.1,wt:'cannon',psp:520,vis:7,armor:'veh',r:10.5,sz:.75,turn:3,req:['tech']},
  stank:{name:'Phantom Stealth Tank',cost:1000,time:14,hp:300,speed:65,range:6,dmg:36,rof:1.4,wt:'cannon',psp:520,vis:7,armor:'veh',r:8,sz:.68,turn:6,stealth:true,fac:1},
  mlrs:{name:'Missile Carrier',cost:900,time:14,hp:220,speed:51,range:9,dmg:60,rof:3,wt:'rocket',psp:330,vis:8,armor:'veh',r:8,sz:.72,turn:5},
  buggy:{name:'Raider Buggy',cost:400,time:7,hp:180,speed:93,range:5.5,dmg:8,rof:.35,wt:'bullet',psp:900,vis:8,armor:'veh',r:6.5,sz:.66,turn:7},
  arty:{name:'Siege Artillery',cost:1000,time:16,hp:240,speed:31,range:11,dmg:80,rof:3.6,wt:'shell',psp:380,vis:7,armor:'veh',r:9,sz:.72,turn:3,req:['tech']},
  harv:{name:'Harvester',cost:600,time:12,hp:320,speed:52,vis:5,armor:'veh',r:9.5,sz:.85,turn:5,cap:600},
  mcv:{name:'Outpost Crawler',cost:1800,time:20,hp:700,speed:31,range:0,dmg:0,vis:8,armor:'veh',r:12.5,sz:.76,turn:2.6,deploy:'outpost'},
  /* aircraft fly over everything. Only rocket weapons (rocket infantry, missile carriers, missile towers) can hit them
     while they are in the air; on the pad they can be hit like a vehicle */
  gunship:{name:'Gunship',cost:1100,time:16,hp:300,speed:88,range:5.5,dmg:13,rof:.36,wt:'chain',psp:1100,vis:8,armor:'air',r:10,sz:.64,turn:3.2,air:true,alt:62},
  bomber:{name:'Bomber',cost:1400,time:20,hp:260,speed:152,range:1,dmg:160,rof:1,wt:'bomb',psp:0,vis:8,armor:'air',r:12.5,sz:.76,turn:1.9,air:true,alt:92,ammo:2,rearm:9}
};
/* damage multipliers: weapon vs armor */
const MUL={snipe:{inf:2,veh:.1,bld:.08,air:0},shell:{inf:.9,veh:.6,bld:1.6,air:0},bullet:{inf:1.4,veh:.12,bld:.1,air:0},rocket:{inf:.22,veh:1.6,bld:1.3,air:1.25},grenade:{inf:1.25,veh:.35,bld:1.2,air:0},cannon:{inf:.3,veh:1.15,bld:1.5,air:0},tcannon:{inf:.8,veh:1,bld:0,air:0},
  chain:{inf:1.35,veh:.6,bld:.35,air:0},bomb:{inf:.7,veh:1.15,bld:1.5,air:0}};
/* aircraft: flying = off the ground (a parked aircraft counts as a vehicle); only weapons with an air multiplier hit fliers */
const isAirT=t=>!!(UDEF[t]&&UDEF[t].air);
const flying=e=>e.k==='u'&&(e.alt||0)>8;
const armorOf=e=>e.k==='b'?'bld':flying(e)?'air':UDEF[e.type].armor==='air'?'veh':UDEF[e.type].armor;
const wpnOf=e=>(e.k==='b'?BDEF[e.type]:UDEF[e.type]).wt;
function canHit(a,t){const w=wpnOf(a);if(!w||!MUL[w])return false;return flying(t)?MUL[w].air>0:true}
const CAT={power:'b',refinery:'b',barracks:'b',factory:'b',turret:'d',guard:'d',tech:'b',repair:'b',missile:'d',rifle:'i',rocket:'i',sniper:'i',eng:'i',rift:'i',stank:'v',airfield:'b',shrine:'b',mcv:'v',gunship:'a',bomber:'a',shield:'d',tank:'v',gren:'i',htank:'v',mlrs:'v',harv:'v',buggy:'v',arty:'v'};
const LISTS={b:['power','refinery','barracks','factory','airfield','tech','shrine'],d:['turret','guard','missile','shield'],i:['rifle','rocket','gren','sniper','eng','rift'],v:['tank','htank','mlrs','buggy','arty','stank','mcv','harv'],a:['gunship','bomber']};
const TITLES={b:'Structures',d:'Defenses',i:'Infantry',v:'Vehicles',a:'Aircraft'};
const def=t=>BDEF[t]||UDEF[t];
/* Secret Shrine research: each upgrade is bought once and applies to every unit you own (infantry, vehicles, aircraft) */
const UPG={
  wpn:{name:'Crystal-Forged Weapons',short:'+20% damage',desc:'All your units deal 20% more damage.',cost:1500,time:45,mul:1.2},
  arm:{name:'Warded Armor',short:'-20% damage taken',desc:'All your units take 20% less damage.',cost:1500,time:45,mul:.8},
  spd:{name:'Spirit Drives',short:'+15% speed',desc:'All your units move 15% faster.',cost:1200,time:35,mul:1.15}};
const UPG_KEYS=['wpn','arm','spd'];
const upOf=(side,k)=>{const sd=typeof sides!=='undefined'&&sides&&sides[side];return !!(sd&&sd.up&&sd.up[k])};
const spdK=u=>upOf(u.side,'spd')?UPG.spd.mul:1;
const riftReady=us=>us.some(e=>e.type==='rift')&&us.every(e=>e.k==='u'&&UDEF[e.type].armor==='inf');
const UNAMES=[
  {gren:'Breacher',htank:'Citadel Heavy Tank',mlrs:'Javelin Carrier',shield:'Aegis Shield Generator',rifle:'Trooper',rocket:'Lancer',eng:'Field Engineer',sniper:'Ranger',tank:'Bulwark Tank',buggy:'Pathfinder Rover',arty:'Longbow Artillery',harv:'Crystal Hauler',gunship:'Kestrel Gunship',bomber:'Albatross Bomber',airfield:'Airbase',mcv:'Frontier Crawler',outpost:'Frontier Post'},
  {gren:'Bombardier',htank:'Juggernaut Heavy Tank',mlrs:'Hellstorm Launcher',stank:'Phantom Stealth Tank',rifle:'Conscript',rocket:'Breaker',eng:'Saboteur',sniper:'Deadeye',tank:'Ironclad Tank',buggy:'Marauder Buggy',arty:'Hellfire Howitzer',harv:'Reaper Harvester',gunship:'Vulture Gunship',bomber:'Warhammer Bomber',airfield:'Airstrip',mcv:'Bastion Rig',outpost:'Iron Bastion'},
  {gren:'Arc Grenadier',htank:'Monolith Heavy Tank',mlrs:'Lance Battery',rift:'Rift Walker',rifle:'Warden',rocket:'Striker',eng:'Technician',sniper:'Spectre',tank:'Viper Tank',buggy:'Hornet Buggy',arty:'Prism Artillery',harv:'Gleaner',gunship:'Dragonfly Gunship',bomber:'Manta Bomber',airfield:'Skyport',mcv:'Seed Crawler',outpost:'Outpost Node'}];
const nm=(t,side)=>{const fc=(typeof sides!=='undefined'&&sides&&sides[side||0])?sides[side||0].fac:pickFac;return (UNAMES[fc]&&UNAMES[fc][t])||def(t).name};
const RD=c=>c==='d'?'readyD':'ready',isStruct=c=>c==='b'||c==='d',isUnitCat=c=>c==='i'||c==='v'||c==='a';
/* the building that trains each unit category */
const PRODB={i:'barracks',v:'factory',a:'airfield'};
/* crystal tiles start regrowing after CRY_WAIT seconds untouched and take CRY_REGROW seconds to refill */
const CRY_WAIT=25,CRY_REGROW=240;
/* crystal per field tile is multiplied by CRY_RICH: harvesting speed and income stay the same, fields last longer */
const CRY_RICH=2.5;
const PLACE_R=6,SPIKE_INC=14,SHIELD_R=7*T,RIFT_R=13*T,RIFT_CD=40;
const DIFF={easy:{wave:8,speed:.7,inc:.8,first:140},normal:{wave:6,speed:1,inc:1,first:100},hard:{wave:5,speed:1.25,inc:1.2,first:75}};

/* ---------- state ---------- */
let rng,ter,cry,occ,vis,mmTerrain;
let alerts=[],units,blds,projs,fxs,sides,sel,groups,nid,time,paused,state='menu',lastAlert=-99,alertPos=null,diffKey='normal';
let cam={x:0,y:0},W=800,H=600,dpr=1,mode=null,place=null,drag=null,mouse={x:0,y:0,in:false};
/* the campaign mission being played (campaign.js), null in every other match */
let OP=null;
let PLAZAS=[],ai,fogT=0,winT=0,fogC,fogX,fogImg,cryMem=null,cryMax=null,cryIdle=null,regT=0;
const memB=new Map(),memG=new Map();
const keys={};

/* rng() is the GAME random stream: only the simulation may use it (both players' games must draw the same numbers in the same order).
   Anything cosmetic (effects, scenery, menus) uses vr(). SIMIN>0 while simulation code runs; RNG_GUARD (tests) reports any other use. */
let SIMIN=0,RNG_GUARD=null;
/* ME: which side this browser plays (0 offline; 0 or 1 online). Only presentation and input may depend on it, never game rules. */
let ME=0;
const vr=()=>Math.random();
/* the simulation advances in fixed steps of TICK seconds, independent of the screen's frame rate */
const TICK=1/60;
function seed(s){let a=s>>>0;rng=()=>{if(RNG_GUARD&&!SIMIN)RNG_GUARD(new Error().stack);a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const ti=(x,y)=>(Math.max(0,Math.min(MH-1,(y/T)|0)))*MW+Math.max(0,Math.min(MW-1,(x/T)|0));
const tc=i=>({x:(i%MW+.5)*T,y:(((i/MW)|0)+.5)*T});
const angd=(a,b)=>{let d=(b-a)%(Math.PI*2);if(d>Math.PI)d-=Math.PI*2;if(d<-Math.PI)d+=Math.PI*2;return d};
const turn=(a,b,m)=>{const d=angd(a,b);return Math.abs(d)<=m?b:a+Math.sign(d)*m};
