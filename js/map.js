'use strict';
/* ---------- map ---------- */
/* hand-designed layouts: features are drawn in the bottom-left quarter and mirrored to all four corners
   unless marked once. t: 1 rock, 2 water/ice, 3 forest */
const LAYOUTS={
  valley:{feat:[
    {k:'line',once:1,t:2,w:3.4,gaps:[[.17,.05],[.5,.06],[.83,.05]],pts:[[32,0],[30,9],[33.5,18],[30.5,26],[32,32],[33.5,38],[30.5,46],[33,55],[32,64]]},
    {k:'blob',t:3,x:18,y:41,r:3.6},{k:'blob',t:3,x:25,y:58,r:2.6},{k:'blob',t:3,x:3,y:37,r:3},{k:'blob',t:3,x:13,y:61.5,r:2},
    {k:'blob',t:1,x:23,y:47,r:1.9},{k:'blob',t:1,x:12,y:33,r:1.7},{k:'line',t:1,w:1.6,pts:[[26,36],[27.5,40]]},
    {k:'hill',x:24,y:42,r:2.6,h:20},{k:'ring',t:6,x:24,y:42,r:2.7,w:1.4,gaps:[[.25,.06],[.75,.06]]}],
   fields:[[16,52,3.2],[8,42,2.8],[24,32,2.6],[26.5,48,1.8]],plat:1},
  dunes:{feat:[
    {k:'blob',t:1,x:20,y:44,r:3.4},{k:'blob',t:1,x:27,y:55,r:2.1},{k:'blob',t:1,x:12,y:33,r:2.5},{k:'blob',t:1,once:1,x:31.5,y:31.5,r:3.6},
    {k:'blob',t:2,x:31.5,y:49,r:2.2},{k:'blob',t:3,x:28.3,y:46.6,r:1.1},{k:'blob',t:3,x:5,y:30,r:1.7},{k:'blob',t:3,x:21,y:61,r:1.3},
    {k:'hill',x:25,y:47,r:2.4,h:18},{k:'ring',t:6,x:25,y:47,r:2.5,w:1.4,gaps:[[.1,.07],[.6,.07]]}],
   fields:[[16,52,3.2],[9,42,2.8],[25,38,2.6],[31.5,25,2.2],[25,47,1.5]],plat:1},
  frost:{feat:[
    {k:'blob',t:2,once:1,x:31.5,y:31.5,r:7.2},{k:'blob',t:3,x:3.5,y:31.5,r:3.6},{k:'blob',t:3,x:31.5,y:60.5,r:3.3},{k:'blob',t:3,x:20,y:47,r:2.5},
    {k:'line',t:1,w:2,pts:[[13,38],[19,33.5]]},{k:'blob',t:2,x:25,y:56,r:1.5},{k:'blob',t:1,x:27,y:44,r:1.5},
    {k:'hill',x:22,y:40,r:2.3,h:18},{k:'ring',t:6,x:22,y:40,r:2.4,w:1.4,gaps:[[.0,.07],[.5,.07]]}],
   fields:[[16,52,3.2],[9,42,2.8],[22,31.5,2.4],[31.5,22,2.4],[26,50,1.8]],plat:1},
  /* walled quarters with narrow gaps, a raised overlook in each quarter, a central mesa with four ramps */
  canyon:{feat:[
    {k:'line',t:1,w:3.2,pts:[[31.5,64],[31.5,41]],gaps:[[.5,.085]]},
    {k:'line',t:1,w:3.2,pts:[[-1,31.5],[22.5,31.5]],gaps:[[.56,.085]]},
    {k:'hill',x:21,y:44,r:3.8,h:36},{k:'ring',t:6,x:21,y:44,r:3.95,w:1.5,gaps:[[.41,.06],[.86,.06]]},
    {k:'hill',once:1,x:32,y:32,r:4.8,h:40},{k:'ring',once:1,t:6,x:32,y:32,r:4.95,w:1.5,gaps:[[.125,.05],[.375,.05],[.625,.05],[.875,.05]]},
    {k:'blob',t:1,x:13,y:37,r:1.6},
    {k:'line',t:1,w:1.8,pts:[[25,49],[27.5,46]]},{k:'blob',t:3,x:4,y:60,r:1.6},{k:'blob',t:3,x:28.5,y:38,r:1}],
   fields:[[15,53,3.1],[6.5,39.5,2.5],[25.5,56,2]],spike:[20,43],radars:[[31,31]],radarOnce:1,road:[[8.5,56],[13,50],[14.5,42],[19,37.5],[24,36],[28.5,35.5],[32,32]]},
  /* two rivers split the map into four islands; eight bridges are the only crossings */
  delta:{feat:[
    {k:'line',t:2,w:4.4,pts:[[31.5,65],[31.5,30]]},{k:'line',t:2,w:4.4,pts:[[-1,31.5],[30,31.5]]},
    {k:'bridge',x:32,y:50,dir:0,len:9,w:2.3},{k:'bridge',x:32,y:38.5,dir:0,len:8.5,w:1.7},
    {k:'bridge',x:13,y:32,dir:1,len:9,w:2.3},{k:'bridge',x:25.5,y:32,dir:1,len:8.5,w:1.7},
    {k:'blob',t:2,x:18.5,y:45.5,r:1.7},{k:'blob',t:3,x:3.5,y:40,r:2.8},{k:'blob',t:3,x:23.5,y:60.5,r:2.2},{k:'blob',t:3,x:27.5,y:42.5,r:1.4},
    {k:'blob',t:1,x:12,y:36,r:1.4},{k:'blob',t:1,x:26.5,y:55,r:1.3},
    {k:'hill',x:21,y:39,r:2.1,h:16},{k:'ring',t:6,x:21,y:39,r:2.2,w:1.4,gaps:[[.25,.07],[.75,.07]]}],
   fields:[[15,53,3.1],[7,40,2.6],[22,38,2.3],[24,46.5,2.1]],plat:1,spike:[14,40],radars:[[23,23]],road:[[8.5,56],[14,48],[21,41],[25.5,36],[25.5,28.5]]},
  /* 48x48 duel: two bases on the diagonal, radar outposts in the empty corners, mesas around a central rock */
  bowl:{feat:[
    {k:'blob',t:1,once:1,x:24,y:24,r:2.6},{k:'line',t:1,w:1.8,pts:[[12,26],[15,28.5]]},
    {k:'blob',t:3,x:3,y:45,r:1.5},{k:'blob',t:3,x:22.5,y:44.5,r:1.6},{k:'blob',t:2,x:23,y:38,r:1.4}],
   fields:[[15,38,2.8],[5,27,2.2],[18.5,24.5,1.9]],plat:1,spike:[18,32],radars:[[7,9]],road:[[8.5,40],[12,33],[18,28.5],[24,24]]},
  /* 48x48 for three or four players: a raised centre overlook with four ramps, forests between the bases */
  cross:{feat:[
    {k:'hill',once:1,x:24,y:24,r:3.4,h:28},{k:'ring',once:1,t:6,x:24,y:24,r:3.55,w:1.4,gaps:[[.125,.06],[.375,.06],[.625,.06],[.875,.06]]},
    {k:'blob',t:3,x:2.5,y:27,r:1.8},{k:'blob',t:3,x:20,y:45,r:1.7},{k:'line',t:1,w:1.7,pts:[[12,27],[14.5,29.5]]},{k:'blob',t:1,x:23,y:40,r:1.3}],
   fields:[[15,38,2.8],[6,27.5,2],[17,29,1.7]],plat:1,spike:[18,32],radars:[[23,23]],radarOnce:1,road:[[8.5,40],[12,34],[17,30],[24,24]]},
  /* desert crossroads: four pools round a raised centre, crescent ridges, crystal on raised dirt pads (good forward-base spots) */
  oasis:{feat:[
    {k:'blob',t:2,x:28.2,y:35.8,r:2.2},{k:'blob',t:3,x:26.2,y:38.4,r:1.1},
    {k:'hill',once:1,x:32,y:32,r:2.8,h:16},{k:'ring',once:1,t:6,x:32,y:32,r:2.9,w:1.4,gaps:[[.125,.06],[.375,.06],[.625,.06],[.875,.06]]},
    {k:'line',t:1,w:2,pts:[[12.5,38.5],[15.5,36],[20,35.2]]},{k:'line',t:1,w:2,pts:[[24.5,49],[23.6,53],[24.6,57.5]]},
    {k:'hill',x:20,y:42,r:2.6,h:14},{k:'ring',t:6,x:20,y:42,r:2.7,w:1.4,gaps:[[.15,.07],[.65,.07]]},
    {k:'hill',x:27.5,y:52,r:2.3,h:12},{k:'ring',t:6,x:27.5,y:52,r:2.4,w:1.4,gaps:[[.4,.07],[.9,.07]]},
    {k:'blob',t:3,x:2.5,y:36,r:2.2},{k:'blob',t:3,x:14,y:61.5,r:1.6},{k:'blob',t:1,x:13,y:47,r:1.2}],
   fields:[[16,52,3.2],[8,42,2.8],[20,42,1.7],[27.5,52,1.5],[30,40.5,1.5]],plat:1,spike:[22,35],radars:[[31,31]],radarOnce:1},
  /* a high central mesa ringed by a bottomless chasm, crossed by four bridges; walled quarters with gaps */
  crater:{feat:[
    {k:'hill',once:1,x:32,y:32,r:4.6,h:40},{k:'ring',once:1,t:6,x:32,y:32,r:4.75,w:1.5,gaps:[[0,.05],[.25,.05],[.5,.05],[.75,.05]]},
    {k:'ring',once:1,t:2,x:32,y:32,r:8.4,w:5},
    {k:'bridge',x:32,y:37.4,dir:1,len:8,w:2.4},{k:'bridge',x:26.6,y:32,dir:0,len:8,w:2.4},
    {k:'line',t:1,w:2.6,pts:[[31.5,64],[31.5,49]],gaps:[[.55,.16]]},{k:'line',t:1,w:2.6,pts:[[-1,31.5],[15,31.5]],gaps:[[.45,.16]]},
    {k:'line',t:1,w:2.2,pts:[[23,43],[18,48]]},{k:'blob',t:1,x:12,y:36,r:1.5},{k:'blob',t:3,x:4,y:60,r:1.5}],
   fields:[[15,53,3.1],[7,40,2.6],[21,38,2.2],[27,47,2],[32,32,1.6]],plat:1,spike:[22,46],radars:[[31,24]],road:[[8.5,56],[14,48],[21,43],[26.6,37.4],[32,32]]},
  /* a big lake with a bridged island in the middle; rivers to the map edges split the four bases */
  lake:{feat:[
    {k:'blob',t:2,once:1,x:32,y:32,r:8.6},{k:'blob',t:0,once:1,x:32,y:32,r:3.4},
    {k:'bridge',x:32,y:36,dir:1,len:13,w:2.2},
    {k:'line',t:2,w:3.6,pts:[[32,38],[33,46],[31,55],[32,65]]},{k:'line',t:2,w:3.6,pts:[[26,32],[18,31],[9,33],[-1,32]]},
    {k:'bridge',x:32,y:53,dir:0,len:8,w:2.3},{k:'bridge',x:13,y:32,dir:1,len:8,w:2.3},
    {k:'blob',t:3,x:3.5,y:40,r:2.4},{k:'blob',t:3,x:24,y:60.5,r:2},{k:'blob',t:3,x:26,y:40,r:1.3},{k:'blob',t:1,x:13,y:37,r:1.3},{k:'blob',t:1,x:27,y:56,r:1.2},
    {k:'hill',x:22,y:44,r:2.3,h:16},{k:'ring',t:6,x:22,y:44,r:2.4,w:1.4,gaps:[[.3,.07],[.8,.07]]}],
   fields:[[15,53,3.1],[7,41,2.6],[21,38,2.2],[26.5,49,2],[32,32,1.5]],plat:1,spike:[22,44],radars:[[31,31]],radarOnce:1,road:[[8.5,56],[14,48],[21,41],[27,37],[32,34]]},
  /* two-player desert: lakes on the flanks, raised crystal plazas, a broken rock spine through the middle */
  sea:{feat:[
    {k:'blob',t:2,x:5,y:31.5,r:4.2},{k:'blob',t:3,x:9.5,y:35.5,r:1.2},
    {k:'hill',x:23,y:43,r:3.4,h:12},{k:'ring',t:6,x:23,y:43,r:3.5,w:1.4,gaps:[[.05,.07],[.55,.07],[.8,.06]]},
    {k:'line',once:1,t:1,w:2.2,pts:[[25,32],[39,32]],gaps:[[.5,.2]]},
    {k:'line',t:1,w:2,pts:[[10,41],[14,37.5],[19,36.5]]},{k:'line',t:1,w:1.8,pts:[[28,54],[27,58]]},
    {k:'blob',t:1,x:30,y:47,r:1.3},{k:'blob',t:3,x:21,y:61.5,r:1.4}],
   fields:[[16,52,3.2],[8,42,2.8],[23,43,2.2],[30.5,52,1.7],[31.5,38,1.5]],plat:1,spike:[17,35],radars:[[31,31]],radarOnce:1}
};
/* maps were laid out on a 64-tile grid (48 for the small ones). On today's bigger maps everything within K0 tiles of an edge
   keeps its place (bases, their home crystal fields, the start yard) and the middle stretches, so the battlefield between
   the bases grows while every base keeps the spacing it was balanced for. */
let curLayout=null,FIELDS=[],BLOCKS=[],HOUSES=[];
/* what genMap() scatters over a map (towns, copses, rocks, ruins) follows from this number. After a change: node tools/map-photos.mjs */
const MAP_SEED={valley:21,dunes:48,frost:19,canyon:7,delta:42,bowl:34,cross:14,oasis:10,crater:31,lake:12,sea:40};
function layoutOf(M){
  const B=M.base||64,K0=B>=64?20:16,H=B/2,k=(MW/2-K0)/(H-K0);
  const c=v=>{const d=Math.min(v,B-v),dn=d<=K0?d:K0+(d-K0)*k;return v<=H?dn:MW-dn};
  const rs=(x,y)=>Math.min(x,B-x,y,B-y)>K0?1+(k-1)*.45:1,P=([x,y])=>[c(x),c(y)],box2=([x,y])=>[Math.round(c(x+1)-1),Math.round(c(y+1)-1)];
  /* every base sits on a raised plateau; ramps lead down toward the middle (north, north-east and east for the bottom-left base) */
  const L0=LAYOUTS[M.key],pr=B>=64?12:11,L=L0.plat?Object.assign({},L0,{feat:[...L0.feat,{k:'hill',x:8.5,y:B-11,r:pr,h:28,base:1},
    {k:'ring',t:6,x:8.5,y:B-11,r:pr+.15,w:1.6,gaps:[[.04,.04],[.875,.045],[.71,.04]]}]}):L0,feat=L.feat.map(F=>{const G=Object.assign({},F);
    if('x' in F){G.x=c(F.x);G.y=c(F.y);if(F.r&&F.k!=='bridge')G.r=F.r*rs(F.x,F.y)}
    if(F.pts)G.pts=F.pts.map(P);return G});
  return {feat,fields:L.fields.map(([x,y,r])=>[c(x),c(y),r*rs(x,y)]),spike:L.spike&&box2(L.spike),radars:L.radars&&L.radars.map(box2),radarOnce:L.radarOnce,
    road:(L.road||[[8.5,56],[14,47],[22,40],[32,32]].map(([x,y])=>[x*B/64,y*B/64])).map(P)};
}
function genMap(noPaint){
  const M=curMap,L=curLayout=layoutOf(M),AREA=MW*MH/((M.base||64)**2);
  ter=new Uint8Array(MW*MH);cry=new Float32Array(MW*MH);occ=new Uint8Array(MW*MH);corners.clear();
  const nE=makeNoise(14);
  const set=(x,y,t)=>{if(x<1||y<1||x>=MW-1||y>=MH-1)return;const i=y*MW+x;ter[i]=t;occ[i]=t?1:0};
  const blob=(cx,cy,r,t)=>{for(let y=Math.floor(cy-r-2);y<=cy+r+2;y++)for(let x=Math.floor(cx-r-2);x<=cx+r+2;x++){
    if(x<0||y<0||x>=MW||y>=MH)continue;if(Math.hypot(x+.5-cx,y+.5-cy)<r*(.78+nE(x,y)*.44))set(x,y,t)}};
  const line=(pts,w,t,gaps)=>{let Ltot=0;const seg=[];for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);seg.push(l);Ltot+=l}
    let acc=0;for(let i=1;i<pts.length;i++){const [ax,ay]=pts[i-1],[bx,by]=pts[i],l=seg[i-1];
      for(let d=0;d<=l;d+=.3){const fr=(acc+d)/Ltot;if(gaps&&gaps.some(([g,gw])=>Math.abs(fr-g)<gw))continue;
        const px=ax+(bx-ax)*d/l,py=ay+(by-ay)*d/l,rr=w/2*(.85+nE(Math.max(0,Math.min(MW-1,px)),Math.max(0,Math.min(MH-1,py)))*.35);
        for(let y=Math.floor(py-rr);y<=py+rr;y++)for(let x=Math.floor(px-rr);x<=px+rr;x++)if(Math.hypot(x+.5-px,y+.5-py)<=rr)set(x,y,t)}
      acc+=l}};
  HILLS=[];BRIDGES=[];const pendB=[];
  for(const F of L.feat){
    const copies=F.once?[0]:[0,1,2,3];
    for(const c of copies){
      const tr=(x,y)=>F.once?[x,y]:cornerXY(c,x,y),trc=(x,y)=>F.once?[x,y]:[CORNERS[c][0]?MW-x:x,CORNERS[c][1]?MH-y:y];
      if(F.k==='blob'){const [x,y]=tr(F.x,F.y);blob(x,y,F.r,F.t)}
      else if(F.k==='hill'){const [x,y]=trc(F.x,F.y);if(!HILLS.some(h=>Math.hypot(h[0]-x,h[1]-y)<1))HILLS.push([x,y,F.r,F.h])}
      else if(F.k==='ring'){const [hx,hy]=trc(F.x,F.y),H=HILLS.find(h=>Math.hypot(h[0]-hx,h[1]-hy)<1);if(H&&!H[4])H[4]=(F.gaps||[]).map(([g])=>{const [px,py]=trc(F.x+Math.cos(g*Math.PI*2),F.y+Math.sin(g*Math.PI*2));return [px-hx,py-hy]});const pts=[];for(let k=0;k<=48;k++){const a=k/48*Math.PI*2;pts.push(trc(F.x+Math.cos(a)*F.r,F.y+Math.sin(a)*F.r))}line(pts,F.w,F.t,F.gaps)}
      else if(F.k==='bridge'){const h=F.len/2,a=trc(F.x-(F.dir?0:h),F.y-(F.dir?h:0)),b=trc(F.x+(F.dir?0:h),F.y+(F.dir?h:0)),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
        if(!pendB.some(p=>Math.hypot(p.mx-mx,p.my-my)<1.5))pendB.push({a,b,mx,my,w:F.w})}
      else line(F.pts.map(p=>tr(p[0],p[1])),F.w,F.t,F.gaps);
    }
  }
  /* distance to a line of points, in tiles */
  const segD=(x,y,P)=>{let m=1e9;for(let i=1;i<P.length;i++){const [ax,ay]=P[i-1],[bx,by]=P[i],dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));m=Math.min(m,Math.hypot(x-ax-dx*t,y-ay-dy*t))}return m};
  /* what stays open: the bases, the crystal fields and the hills */
  const fields=[];
  for(const [x,y,r] of L.fields)for(let c=0;c<4;c++){const [a,b]=cornerXY(c,x,y);if(!fields.some(f=>Math.hypot(f[0]-a,f[1]-b)<1))fields.push([a,b,r])}
  FIELDS=fields;
  const clear=[...BASES.map(b=>[b[0],b[1],10]),...fields.map(f=>[f[0],f[1],f[2]+1.8]),...HILLS.map(h=>[h[0]-.5,h[1]-.5,h[2]-1.1])];
  const inZone=(x,y,pad)=>clear.some(c=>Math.hypot(x-c[0],y-c[1])<c[2]+pad);
  const open=(x,y,w,h,g)=>{for(let b=y-g;b<y+h+g;b++)for(let a=x-g;a<x+w+g;a++)if(a<1||b<1||a>=MW-1||b>=MH-1||ter[b*MW+a])return false;return true};
  /* ruined towns: large buildings of three by two or two by two tiles, two and two together, the first pair beside the road, with room for a
     column of tanks on every side (BLOCKS: first tile and size). Like everything else they are mirrored to all four corners */
  BLOCKS=[];
  for(let n=0,t=0,p=null,since=0;n<(MW>100?4:2)&&t<1500;t++,since++){
    const w=2+(rng()*2|0),h=w===3?2:2+(rng()*2|0),pair=n&1&&since<200,u=rng(),v=rng(),k=.25+rng()*.75;let x,y;
    if(pair){x=p[0]+(u*17|0)-8;y=p[1]+(v*17|0)-8}
    else if(n<2&&t<700){const q=k*(L.road.length-1),i=Math.min(L.road.length-2,q|0),[ax,ay]=L.road[i],[bx,by]=L.road[i+1],a=u*6.283,r=3.6+v*4.4;x=Math.round(ax+(bx-ax)*(q-i)+Math.cos(a)*r-w/2);y=Math.round(ay+(by-ay)*(q-i)+Math.sin(a)*r-h/2)}
    else{x=3+(u*(MW/2-8)|0);y=MH/2+3+(v*(MH/2-8)|0);if(n>1&&BLOCKS.some(b=>Math.hypot(b[0]-x,b[1]-y)<14))continue}
    if(x<3||x+w>MW/2-3||y<MH/2+3||y+h>MH-3||segD(x+w/2,y+h/2,L.road)<3.4)continue;
    const Q=[0,1,2,3].map(c=>cornerBox(c,x,y,w,h));if(Q.some(([a,b])=>!open(a,b,w,h,2)||inZone(a+w/2,b+h/2,5)||pendB.some(q=>segD(a+w/2,b+h/2,[q.a,q.b])<5.5)))continue;
    for(const [a,b] of Q){BLOCKS.push([a,b,w,h]);for(let j=0;j<h;j++)for(let i=0;i<w;i++)set(a+i,b+j,4)}n++;p=[x,y];since=0}
  /* the houses of a town stand on plots of two by two tiles in rows round its large buildings, with streets of two tiles between (HOUSES: first tile) */
  HOUSES=[];
  /* no house may close a passage: whatever a column of tanks, three tiles wide, could reach from the bases stays within its reach */
  const lane=i=>{for(let b=-MW;b<=MW;b+=MW)if(ter[i+b-1]||ter[i+b]||ter[i+b+1])return false;return true};
  const reach=()=>{const S=new Uint8Array(MW*MH),q=[];for(const b of BASES){const i=Math.round(b[1])*MW+Math.round(b[0]);S[i]=1;q.push(i)}
    while(q.length){const i=q.pop();for(const d of [1,-1,MW,-MW]){const j=i+d,x=j%MW;if(S[j]||x<2||x>MW-3||j<2*MW||j>=MW*(MH-2)||!lane(j))continue;S[j]=1;q.push(j)}}return S};
  let R0=reach();
  for(let k=0,m=BLOCKS.length;k<m;k+=4){const [x,y,w,h]=BLOCKS[k];
    for(let n=0,t=0;n<4&&t<18;t++){const sd=rng()*4|0,u=(rng()*3|0)*3-3,a=sd===0?x-4:sd===1?x+w+2:x+u,b=sd===2?y-4:sd===3?y+h+2:y+u;if(segD(a+1,b+1,L.road)<2.7)continue;
      const Q=[0,1,2,3].map(c=>cornerBox(c,a,b,2,2));if(Q.some(([a,b])=>!open(a,b,2,2,1)||inZone(a+1,b+1,3.6)||pendB.some(q=>segD(a+1,b+1,[q.a,q.b])<4.5)))continue;
      const put=t=>{for(const [a,b] of Q)for(let i=0;i<4;i++)set(a+(i&1),b+(i>>1),t)};put(4);const R=reach();let cut=0;for(let i=0;i<R.length;i++)if(R0[i]&&!R[i]&&lane(i))cut++;
      if(cut){put(0);continue}
      R0=R;HOUSES.push(...Q.map(q=>[q[0],q[1]]));n++}}
  const inTown=(x,y,g)=>BLOCKS.some(([a,b,w,h])=>x>=a-g&&y>=b-g&&x<a+w+g&&y<b+h+g)||HOUSES.some(([a,b])=>x>=a-g&&y>=b-g&&x<a+2+g&&y<b+2+g);
  /* filler for the stretched middle: mirrored copses and rock outcrops, kept off roads, fields, bases, hills and bridges */
  {const B=M.base||64,K0=B>=64?20:16,dry=!!M.dry,N=Math.round((B>=64?7:3)*(MW/B-1)/.25);
   const busy=(x,y,r)=>BASES.some(b=>Math.hypot(x-b[0],y-b[1])<13+r)||fields.some(f=>Math.hypot(x-f[0],y-f[1])<f[2]+3+r)||HILLS.some(h=>Math.hypot(x-h[0],y-h[1])<h[2]+2+r)||
     pendB.some(p=>Math.hypot(x-p.mx,y-p.my)<6+r)||segD(x,y,L.road)<2.6+r||inTown(x,y,r+2)||Math.hypot(x-MW/2,y-MH/2)<5+r||openNot(x,y,r+2.5);
   const openNot=(x,y,R)=>{for(let j=Math.floor(y-R);j<=y+R;j++)for(let i=Math.floor(x-R);i<=x+R;i++){if(i<0||j<0||i>=MW||j>=MH)return true;if(ter[j*MW+i]&&Math.hypot(i+.5-x,j+.5-y)<=R)return true}return false};
   for(let n=0,t=0;n<N&&t<300;t++){const x=2+rng()*(MW/2-3),y=MH/2+1+rng()*(MH/2-3),r=1+rng()*1.4;
     if(Math.min(x,MH-y)<K0-4||[0,1,2,3].some(c=>busy(...cornerXY(c,x,y),r)))continue;n++;const tp=dry?(rng()<.75?1:3):(rng()<.6?3:1);
     for(let c=0;c<4;c++){const [a,b]=cornerXY(c,x,y);blob(a,b,r,tp)}}}
  for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(x<1||y<1||x>=MW-1||y>=MH-1){ter[y*MW+x]=1;occ[y*MW+x]=1}
  for(let i=0;i<MW*MH;i++){const x=i%MW,y=(i/MW)|0;if(!ter[i]&&rng()<.0035&&!inTown(x,y,2)){set(x,y,1)}}
  for(let y=1;y<MH-1;y++)for(let x=1;x<MW-1;x++)if(inZone(x,y,0))set(x,y,0);
  /* bridges: water under the deck becomes tile 5 (walkable, not buildable); anything blocking the approaches is cleared */
  for(const p of pendB){const [ax,ay]=p.a,[bx,by]=p.b,len=Math.hypot(bx-ax,by-ay),dx=(bx-ax)/len,dy=(by-ay)/len;
    for(let d=-1.6;d<=len+1.6;d+=.2)for(let o=-p.w/2;o<=p.w/2;o+=.2){const x=Math.floor(ax+dx*d-dy*o),y=Math.floor(ay+dy*d+dx*o);if(x<1||y<1||x>=MW-1||y>=MH-1)continue;
      const i=y*MW+x;if(d>=0&&d<=len&&ter[i]===2){ter[i]=5;occ[i]=0}else if(ter[i]!==2&&ter[i]!==5){ter[i]=0;occ[i]=0}}
    BRIDGES.push({ax:ax*T,az:ay*T,bx:bx*T,bz:by*T,len:len*T,dx,dz:dy,hw:p.w/2*T,w:p.w*T})}
  /* bunkers, wrecks, tanks and remains of one tile: a few of them in the towns, the others anywhere */
  for(let n=0,tries=0;n<Math.round(M.ruins*AREA)&&tries<800;tries++){
    const B=BLOCKS.length&&rng()<.3?BLOCKS[(rng()*BLOCKS.length)|0]:null,x=B?B[0]+(rng()*15|0)-6:2+(rng()*(MW-4)|0),y=B?B[1]+(rng()*15|0)-6:2+(rng()*(MH-4)|0),pts=[0,1,2,3].map(c=>cornerXY(c,x,y));
    if(pts.some(([a,b])=>!open(a,b,1,1,1)||inZone(a,b,4)||segD(a,b,L.road)<1.6))continue;
    for(const [a,b] of pts){ter[b*MW+a]=4;occ[b*MW+a]=1}n++;
  }
  for(const [fx,fy,r] of fields)for(let y=Math.floor(fy-r-1);y<=fy+r+1;y++)for(let x=Math.floor(fx-r-1);x<=fx+r+1;x++){
    if(x<1||y<1||x>=MW-1||y>=MH-1)continue;
    if(Math.hypot(x-fx,y-fy)<r*(0.75+rng()*.35)&&!occ[y*MW+x])cry[y*MW+x]=(450+rng()*350)*CRY_RICH;
  }
  const B0=BASES,ent=B0.map(([bx,by])=>[bx+(bx<MW/2?4:-4),by+(by<MH/2?-3:3)]),seen=new Uint8Array(MW*MH),q=[ent[0][1]*MW+ent[0][0]];seen[q[0]]=1;
  while(q.length){const c=q.pop(),cx=c%MW,cy=(c/MW)|0;for(let k=0;k<4;k++){const nx=cx+DX[k],ny=cy+DY[k];if(nx<0||ny<0||nx>=MW||ny>=MH)continue;const ni=ny*MW+nx;if(!occ[ni]&&!seen[ni]){seen[ni]=1;q.push(ni)}}}
  if(!ent.slice(1).every(([a,b])=>seen[b*MW+a])){for(const [bx,by] of ent)for(let t=0;t<=1;t+=.005){const cx=Math.round(bx+(MW/2-bx)*t),cy=Math.round(by+(MH/2-by)*t);
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const x=cx+dx,y=cy+dy;if(x<1||y<1||x>=MW-1||y>=MH-1)continue;ter[y*MW+x]=0;occ[y*MW+x]=0}}}
  /* a pond lies in a hollow, not at the bottom of a shaft. One that ended up on a hill would be an obstacle that nobody can see */
  const ponds=[];if(!M.chasm){const seen=new Uint8Array(MW*MH);for(let i=0;i<MW*MH;i++){if(ter[i]!==2||seen[i])continue;const L=[i];seen[i]=1;let X=0,Y=0;
    for(let n=0;n<L.length;n++){const c=L[n];X+=c%MW+.5;Y+=(c/MW|0)+.5;for(const e of [1,-1,MW,-MW]){const k=c+e;if((ter[k]===2||ter[k]===5)&&!seen[k]&&Math.abs(k%MW-c%MW)<2){seen[k]=1;L.push(k)}}}
    X/=L.length;Y/=L.length;if(HILLS.some(h=>Math.hypot(X-h[0],Y-h[1])<h[2]+3)){for(const c of L){ter[c]=0;occ[c]=0}continue}
    const r=Math.max(...L.map(c=>Math.hypot(c%MW+.5-X,(c/MW|0)+.5-Y)));if(r<5.5)ponds.push([X,Y,r+1])}}
  genHeights([...clear,...ponds,...BLOCKS.map(([x,y,w,h])=>[x+w/2,y+h/2,3]),...HOUSES.map(([x,y])=>[x+1,y+1,2.2]),...BRIDGES.flatMap(b=>[[b.ax/T,b.az/T,1.2],[b.bx/T,b.bz/T,1.2]])]);
  /* how high the road lies on a bridge (looks only). Where the far end lies in the water and land only beside it, a landing stage fills the gap
     (b.quay, scenery.js) and the bridge proper stops before it, or at the bank before that: b.vis is the length of the bridge as drawn */
  for(const b of BRIDGES){const at=u=>hAt(b.ax+b.dx*u,b.az+b.dz*u);b.hA=Math.max(at(0),0);b.hB=Math.max(at(b.len),0);b.vis=b.len;b.quay=!curMap.chasm&&at(b.len+T)<-3;
    if(b.quay){b.vis=b.len-QUAY[1];b.hB=.5;let u=b.vis;while(u>b.len-6*T&&at(u)<1.5)u-=4;if(at(u)>=1.5){while(u>b.len-8*T&&at(u-4)>=1.5)u-=4;b.vis=u;b.hB=at(u)}}
    b.yAt=t=>{const q=t*b.len/b.vis;return q>1?QUAY[3]:b.hA+(b.hB-b.hA)*q+5*Math.min(1,Math.min(q,1-q)/.17)}}
  if(!noPaint)renderTerrain();
}
/* the picture of a map for the lobby and the loading screen: the battlefield photographed from above (tools/map-photos.mjs) */
const mapImage=mi=>'tex/maps/'+MAPS[mi].key+'.webp';
