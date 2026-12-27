'use strict';
/* ---------- ground: textures modelled in Blender (blender/ground.py), laid in layers and blended by their height ----------
   Purely cosmetic: nothing here is read by the simulation and nothing here draws from rng(). */
/* G_TW: the width a picture was modelled for, which sets how steep its relief is; G_TILE: the width it is laid at, G_SLAB the same for concrete slabs.
   Smaller than modelled, so that blades, pebbles and slabs have the right size beside a soldier. Roads and the yards of the bases (G_YARD) keep their width */
const G_TW=192,G_TILE=128,G_SLAB=128,G_SL=1.5;
/* average colour (used until the pictures have loaded), height range in game units, how many times finer than G_TILE it is laid */
const G_TEX={grass:[[.32,.38,.16],4.55],dry:[[.46,.42,.24],3.84],dirt:[[.48,.36,.24],3.35],gravel:[[.48,.44,.38],3.36],sand:[[.71,.58,.40],3.76,1.5],crack:[[.60,.47,.33],2.93,1.7],snow:[[.76,.79,.84],4.26,1.2],
  mud:[[.32,.27,.20],2.23],forest:[[.32,.26,.14],3.47,1.6],conc:[[.50,.49,.46],1.7],rock:[[.45,.42,.38],17.5],infest:[[.17,.27,.17],4.69],asphalt:[[.36,.36,.35],1.6],roads:[[.38,.37,.34],2.91]};
/* which ground lies where. a, b, c: the open country (b and c appear where the two numbers of mix are exceeded by slow noise: lower = more);
   g around rocks, m river banks, f under trees, k steep slopes. Each: texture, tint r g b, roughness */
const G_WET={g:['gravel',.9,.9,.88,.9],m:['mud',1.05,1.05,1,.7],f:['forest',1,1,.95,.95],k:['rock',.92,.90,.86,.93]};
/* the yard picture: width it covers, height range (both as printed by blender/ground.py) */
const G_YARD=384,G_YARD_H=3.91;
const GMAPS={
  valley:Object.assign({a:['grass',1,.97,.86,.95],b:['dry',.98,.96,.88,.95],c:['dirt',.94,.95,.95,.95],mix:[.50,.60]},G_WET),
  delta:Object.assign({a:['grass',.84,.95,.80,.95],b:['dry',.80,.90,.76,.95],c:['dirt',.76,.80,.82,.92],mix:[.56,.62]},G_WET),
  cross:Object.assign({a:['dry',1,.96,.84,.95],b:['grass',1.02,.93,.80,.95],c:['dirt',.98,.96,.92,.95],mix:[.50,.58]},G_WET),
  lake:Object.assign({a:['grass',.98,1,.80,.95],b:['dry',.95,.98,.82,.95],c:['dirt',.92,.93,.90,.95],mix:[.55,.63]},G_WET),
  dunes:{a:['sand',.89,.88,.90,.94],b:['crack',.92,.92,.94,.95],c:['dirt',1.10,1.09,1.09,.95],mix:[.50,.62],g:['gravel',1.07,1.0,.91,.93],m:['dirt',.90,.87,.82,.9],f:['dirt',1.20,1.15,1.07,.95],k:['rock',1.16,1.05,.91,.95]},
  bowl:{a:['crack',.96,.90,.86,.95],b:['sand',.92,.86,.82,.94],c:['dirt',1.15,1.10,1.04,.95],mix:[.50,.60],g:['gravel',1.09,.98,.87,.93],m:['dirt',.90,.87,.82,.9],f:['dirt',1.20,1.14,1.05,.95],k:['rock',1.18,1.03,.87,.95]},
  sea:{a:['sand',.92,.88,.86,.94],b:['sand',.83,.78,.75,.94],c:['crack',.95,.90,.88,.95],mix:[.54,.60],g:['gravel',1.07,1.0,.91,.93],m:['dirt',.92,.90,.86,.9],f:['dry',.97,.95,.88,.95],k:['rock',1.18,1.05,.90,.95]},
  frost:{a:['snow',.90,.92,.95,.82],b:['dirt',.98,1.12,1.36,.92],c:['dry',.84,.92,1.12,.95],mix:[.80,.80],g:['gravel',.96,1.02,1.10,.9],m:['gravel',.92,1.02,1.14,.8],f:['snow',.84,.87,.92,.85],k:['rock',.90,.95,1.02,.93]},
  canyon:{a:['dirt',1.0,.90,.84,.95],b:['crack',.83,.77,.74,.95],c:['gravel',.94,.84,.80,.94],mix:[.54,.60],g:['gravel',.97,.82,.75,.94],m:['dirt',.88,.73,.64,.92],f:['dry',.95,.86,.74,.95],k:['rock',1.08,.91,.82,.95]},
  crater:{a:['dirt',.96,.79,.71,.95],b:['crack',.77,.66,.60,.95],c:['gravel',.89,.74,.68,.94],mix:[.50,.62],g:['gravel',.96,.74,.66,.94],m:['gravel',.89,.74,.68,.94],f:['dirt',.91,.76,.66,.95],k:['rock',1.10,.80,.67,.95]},
  oasis:{a:['sand',.91,.89,.87,.94],b:['dry',1.04,1.04,.90,.95],c:['crack',.98,.95,.91,.95],mix:[.54,.60],g:['gravel',1.07,1.0,.90,.93],m:['mud',1.32,1.25,1.08,.75],f:['grass',.98,1.0,.84,.95],k:['rock',1.19,1.06,.90,.95]}
};
const G_DIM=.74;
const G_SLOT=['a','b','c','g','m','f','i','p','k','r','x'];
const G_ALL={i:['infest',.98,.74,.62,.7],p:['conc',.96,.96,.95,.9],r:['roads',1,1,1,.93],x:['asphalt',1,1,1,.9]};
const G_TONE={frost:{p:[.98,1.02,1.08],r:[.92,.98,1.08],x:[1,1.04,1.1]},dunes:{p:[1.04,1,.93],r:[1.10,1.05,.96]},bowl:{p:[1.05,1,.91],r:[1.13,1.04,.91]},sea:{p:[1.04,1,.93],r:[1.13,1.06,.95]},oasis:{p:[1.03,1,.93],r:[1.13,1.06,.95]},canyon:{p:[1.01,.96,.91],r:[1.09,.90,.80]},crater:{p:[.99,.92,.86],r:[1.04,.80,.67]}};
const groundSet=M=>{const D=GMAPS[M.key]||GMAPS.valley,tn=G_TONE[M.key]||{};return G_SLOT.map(k=>{const d=D[k]||G_ALL[k],t=tn[k]||[1,1,1];return {n:d[0],t:[d[1]*t[0]*G_DIM,d[2]*t[1]*G_DIM,d[3]*t[2]*G_DIM,d[4]]}})};
const G2=()=>!!renderer&&renderer.capabilities.isWebGL2;
/* ---- the two texture arrays: colour + height, and slope ---- */
const GU={uGC:{value:null},uGN:{value:null},uGS1:{value:null},uGS2:{value:null},uGRd:{value:null},uGTb:{value:null},uGT:{value:Array.from({length:11},()=>new THREE.Vector4(1,1,1,.95))},uGL:{value:new Array(11).fill(0)},uGZ:{value:new Array(11).fill(1)},uGMx:{value:new THREE.Vector4()},uGPv:{value:0},uGHi:{value:0},uGCh:{value:0},uGNi:{value:0},uGSh:{value:1},uGPc:{value:null},uGPn:{value:null},uGPl:{value:Array.from({length:4},()=>new THREE.Vector3(1e6,1e6,1))},uGPk:{value:0},uGDr:{value:new THREE.Vector2(2,.5)}};
/* finished sets of textures by map: the one in use and at most one being prepared for the next match */
const GR={sets:new Map(),flat:null};
const gArr=(d,w,h,n,rg)=>{const t=new THREE.DataTexture2DArray(d,w,h,n);t.format=rg?THREE.RGFormat:THREE.RGBAFormat;if(rg)t.internalFormat='RG8';t.type=THREE.UnsignedByteType;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.unpackAlignment=1;
  /* no anisotropic filter: seen from this steep it changes nothing one can see, but it doubles the cost. The shader looks up a slightly finer level instead (uGSh) */
  t.needsUpdate=true;return t};
const gFlat=names=>{const c=new Uint8Array(names.length*4),n=new Uint8Array(names.length*2).fill(128);names.forEach((k,i)=>{const m=G_TEX[k][0];c.set([m[0]*255,m[1]*255,m[2]*255,128],i*4)});return [gArr(c,1,1,names.length),gArr(n,1,1,names.length,true)]};
const GVER={};
async function gPixels(f,R){const u='tex/ground/'+f+'.webp'+(GVER[f]?'?v='+GVER[f]:''),r=await artGet(u);const b=await r.blob();let im;
  if(typeof createImageBitmap==='function')im=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'});else im=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=URL.createObjectURL(b)});
  const c=document.createElement('canvas');c.width=c.height=R;const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(im,0,0,R,R);if(im.close)im.close();return x.getImageData(0,0,R,R).data}
/* slopes from a height picture: how fast the surface climbs to the right and downwards */
function gSlope(h,R,rng_,out,o,A,ao,w){const k=rng_/255*R/(w||G_TW)/8/G_SL*127;
  for(let y=0;y<R;y++){const u=((y+R-1)%R)*R,d=((y+1)%R)*R,m=y*R;for(let x=0;x<R;x++){const l=(x+R-1)%R,r=(x+1)%R,i=o+(m+x)*2;
    const a=h[(u+l)*4],b=h[(u+x)*4],c=h[(u+r)*4],e=h[(m+l)*4],g=h[(m+r)*4],p=h[(d+l)*4],q=h[(d+x)*4],s=h[(d+r)*4];
    const dx=(c+2*g+s-a-2*e-p)*k,dy=(p+2*q+s-a-2*b-c)*k;out[i]=128-Math.max(-127,Math.min(127,dx));out[i+1]=128-Math.max(-127,Math.min(127,dy));if(A){const q=ao+(m+x)*4,v=A[q+3];if(v<255){if(v<90){const f=v/90,d=x*3>R&&x*3<R*2?GSOIL[1]:GSOIL[0];for(let j=0;j<3;j++)A[q+j]=d[j]+(A[q+j]-d[j])*f}A[q+3]=h[(m+x)*4]*v/255}else A[q+3]=h[(m+x)*4]}}}}
const GSOIL=[[104,93,76],[118,100,74]]
const gNames=M=>[...new Set(groundSet(M).map(s=>s.n))].sort(),gRes=()=>TOUCH||GFX!=='high'?512:1024,gKey=M=>gNames(M).join()+'|'+gRes();
const groundReady=M=>{if(!G2())return true;const s=GR.sets.get(gKey(M||curMap));return !!s&&(!!s.c||s.bad)};
/* k: a set with the grounds of map M, in whatever size */
const gSame=(k,M)=>k.startsWith(gNames(M).join()+'|'),gDrop=k=>{const s=GR.sets.get(k);GR.sets.delete(k);if(s.c){s.c.dispose();s.n.dispose()}};
/* how many of a map's grounds are in place */
const groundAt=M=>{const s=GR.sets.get(gKey(M));return !s?0:s.c||s.bad?99:Math.min(s.at,gNames(M).length-1)};
/* fetch and assemble the grounds of a map; safe to call again and again. The promise ends with true once they are in place */
function groundNeed(M){
  if(!G2())return Promise.resolve(true);
  const key=gKey(M),had=GR.sets.get(key);if(had&&!had.bad)return had.p;
  for(const [k,s] of GR.sets)if(s.c&&!(curMap&&gSame(k,curMap)))gDrop(k);
  const names=gNames(M),R=gRes(),n=names.length,S={c:null,n:null,bad:false,p:null,at:0};GR.sets.set(key,S);
  return S.p=(async()=>{const C=new Uint8Array(R*R*4*n),N=new Uint8Array(R*R*2*n),px=names.map(f=>[gPixels(f+'_c',R),gPixels(f+'_h',R)]);px.forEach(p=>p.forEach(q=>q.catch(()=>{})));
    for(let i=0;i<n;i++){C.set(await px[i][0],R*R*4*i);gSlope(await px[i][1],R,G_TEX[names[i]][1],N,R*R*2*i,C,R*R*4*i);px[i]=null;S.at=i+1;await new Promise(r=>setTimeout(r,0))}
    S.c=gArr(C,R,R,n);S.n=gArr(N,R,R,n,true);S.c.onUpdate=()=>{S.c.image.data=null};S.n.onUpdate=()=>{S.n.image.data=null};
    if(curMap)groundUse(curMap);return true})().catch(e=>{console.warn('ground textures',e);S.bad=true;return false})}
/* ---- the yard of a base: one large picture (blender/ground.py plaza), so nothing in it repeats: slabs, cracks, worn paint, oil, tyre marks ---- */
const YARD={c:null,n:null,p:null,r:0};
function yardLoad(){const R=TOUCH||GFX!=='high'?1024:2048;if(!G2())return Promise.resolve();if(YARD.p&&YARD.r>=R)return YARD.p;YARD.r=R;
  const tex=(d,f)=>{const t=new THREE.DataTexture(d,R,R,f||THREE.RGBAFormat);if(f)t.internalFormat='RG8';t.unpackAlignment=1;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;t.onUpdate=()=>{t.image.data=null};return t};
  return YARD.p=Promise.all([gPixels('plaza_c',R),gPixels('plaza_h',R)]).then(([c,h])=>{const A=new Uint8Array(c.buffer.slice(0)),n=new Uint8Array(R*R*2);gSlope(h,R,G_YARD_H,n,0,A,0,G_YARD);
    if(YARD.c){YARD.c.dispose();YARD.n.dispose()}GU.uGPc.value=YARD.c=tex(A);GU.uGPn.value=YARD.n=tex(n,THREE.RGFormat);GU.uGPk.value=1}).catch(e=>{console.warn('yard',e);if(!YARD.c)YARD.p=null})}
/* point the shader at the layers of this map (flat colours until its textures are there) */
function groundUse(M,only){if(!G2())return;const L=groundSet(M),names=gNames(M),key=gKey(M),fk=names.join();
  /* after a change of graphics quality the old size stays in use until the new one is there */
  let S=GR.sets.get(key);const fit=!!(S&&S.c);if(!fit)S=[...GR.sets].filter(([k,s])=>s.c&&gSame(k,M)).map(a=>a[1])[0];
  if(S){GU.uGC.value=S.c;GU.uGN.value=S.n}else{if(!GR.flat||GR.flat.k!==fk){if(GR.flat)GR.flat.t.forEach(t=>t.dispose());GR.flat={k:fk,t:gFlat(names)}}GU.uGC.value=GR.flat.t[0];GU.uGN.value=GR.flat.t[1]}
  for(const [k,s] of GR.sets)if(k!==key&&(s.c||s.bad)&&(gSame(k,M)?fit:only))gDrop(k);
  L.forEach((s,i)=>{GU.uGL.value[i]=names.indexOf(s.n);GU.uGZ.value[i]=G_TEX[s.n][2]||1;GU.uGT.value[i].set(...s.t)});const D=GMAPS[M.key]||GMAPS.valley;GU.uGMx.value.set(D.mix[0],D.mix[1],0,0);GU.uGPv.value=M.dry||M.ice?0:1;GU.uGHi.value=GFX==='high'?2:GFX==='low'?0:1;GU.uGSh.value=gRes()>512?.86:.78;GU.uGCh.value=M.chasm?1:0;
  /* what drifts over the slabs of a base: snow, sand or earth */
  GU.uGDr.value.set(M.dry||M.ice?0:2,M.ice?.66:M.dry?.60:.52)}
/* ---- where things lie: painted once per map from the tiles ---- */
const gRound=(x,z,p,r)=>{const cx=(p[0]+p[2])/2*T,cz=(p[1]+p[3])/2*T,qx=Math.abs(x-cx)-(p[2]-p[0])/2*T+r,qz=Math.abs(z-cz)-(p[3]-p[1])/2*T+r;return Math.hypot(Math.max(qx,0),Math.max(qz,0))+Math.min(Math.max(qx,qz),0)-r};
/* ---- roads: from every base to the middle. They keep close to the layout of the map but go round whatever blocks the way, over the
   bridges and up the ramps; where the middle itself is a mountain or a lake they end on a road around it ---- */
let ROADS=[],ROAD_D=null;
/* cheapest way over the tiles from s to a tile where goal(i) holds; cost(i) of a tile, Infinity where nothing can pass */
function roadWay(s,goal,cost){
  const n=MW*MH,D=new Float64Array(n).fill(Infinity),from=new Int32Array(n).fill(-1),Q=[],K=[];
  const push=(i,k)=>{let c=Q.length;Q.push(i);K.push(k);while(c){const p=(c-1)>>1;if(K[p]<=k)break;Q[c]=Q[p];K[c]=K[p];c=p}Q[c]=i;K[c]=k};
  const pop=()=>{const r=Q[0],i=Q.pop(),k=K.pop(),m=Q.length;if(m){let c=0;for(;;){let e=2*c+1;if(e>=m)break;if(e+1<m&&K[e+1]<K[e])e++;if(K[e]>=k)break;Q[c]=Q[e];K[c]=K[e];c=e}Q[c]=i;K[c]=k}return r};
  D[s]=0;push(s,0);const done=new Uint8Array(n);
  while(Q.length){const i=pop();if(done[i])continue;done[i]=1;if(goal(i)){const L=[];for(let k=i;k>=0;k=from[k])L.push(k);return L.reverse()}
    const x=i%MW,y=i/MW|0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){if(!a&&!b||x+a<0||y+b<0||x+a>=MW||y+b>=MH)continue;const u=i+b*MW+a;if(done[u])continue;const c=cost(u);if(c===Infinity||a&&b&&(cost(i+a)===Infinity||cost(i+b*MW)===Infinity))continue;
      const k=D[i]+c*(a&&b?1.4142:1);if(k<D[u]){D[u]=k;from[u]=i;push(u,k)}}}
  return null}
/* a line of points about one tile apart becomes a smooth curve that keeps clear of what blocks the way (F: distance to it) */
function roadSmooth(P,F,loop){
  const n=P.length,at=i=>P[loop?(i+2*n)%n:Math.max(0,Math.min(n-1,i))],R=46;
  for(let k=0;k<90;k++)for(let i=loop?0:1;i<(loop?n:n-1);i++){const p=P[i],a=at(i-1),b=at(i+1),c=at(i-2),e=at(i+2);
    for(let q=0;q<2;q++)p[q]+=((a[q]+b[q])*.25+(4*a[q]+4*b[q]-c[q]-e[q])/12-p[q])*.5;
    const d=gridD(F,p[0],p[1]);if(d<R){const gx=gridD(F,p[0]+8,p[1])-gridD(F,p[0]-8,p[1]),gz=gridD(F,p[0],p[1]+8)-gridD(F,p[0],p[1]-8),l=Math.hypot(gx,gz);if(l>1){const s=(R-d)*.3/l;p[0]+=gx*s;p[1]+=gz*s}}
    /* on a bridge and close to its ends in the middle of the lane */
    for(const b of BRIDGES){const x=p[0]-b.ax,z=p[1]-b.az,t=x*b.dx+z*b.dz,u=x*b.dz-z*b.dx;if(t>-44&&t<b.len+44&&Math.abs(u)<b.hw+16){p[0]-=u*b.dz;p[1]+=u*b.dx}}}
  /* points every few units with the distance travelled */
  const q=[],add=(x,z)=>{const l=q[q.length-1];if(!l){q.push([x,z,0]);return}const d=Math.hypot(x-l[0],z-l[1]);if(d>5)q.push([x,z,l[2]+d])};
  for(let i=0;i<(loop?n:n-1);i++){const a=at(i-1),b=at(i),c=at(i+1),e=at(i+2);for(let k=0;k<8;k++){const t=k/8,f=q=>.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-e[q])*t*t+(3*b[q]-a[q]-3*c[q]+e[q])*t*t*t);add(f(0),f(1))}}
  const l=at(loop?0:n-1);q.push([l[0],l[1],q[q.length-1][2]+Math.hypot(l[0]-q[q.length-1][0],l[1]-q[q.length-1][1])]);return q}
function roadLines(){
  const n=MW*MH,W=MW*4,H=MH*4,N=W*H,big=1e12,bad=i=>ter[i]!==0&&ter[i]!==5,A=new Float64Array(N),B=new Float64Array(N),d=new Float32Array(N);
  for(let o=0;o<N;o++){const c=bad(((o/W|0)>>2)*MW+((o%W)>>2));A[o]=c?big:0;B[o]=c?0:big}gDist(A,W,H);gDist(B,W,H);for(let o=0;o<N;o++)d[o]=(A[o]>0?.5-Math.sqrt(A[o]):Math.sqrt(B[o])-.5)*8;
  const F={d,W,H},X=i=>(i%MW+.5)*T,Z=i=>((i/MW|0)+.5)*T,room=new Float32Array(n);for(let i=0;i<n;i++)room[i]=bad(i)?-1:gridD(F,X(i),Z(i));
  const open=(i,g)=>room[i]<0?Infinity:1+Math.max(0,60-room[i])*.045+(cry[i]>0?1.2:0)+g,used=new Float32Array(n);
  /* the middle, or what lies in the way there */
  const mid=(MH>>1)*MW+(MW>>1);let hub=-1,far=null;for(let r=0;r<3&&hub<0;r++)for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++){const i=mid+b*MW+a;if(room[i]>36&&(hub<0||Math.hypot(a,b)<Math.hypot(hub%MW-(MW>>1),(hub/MW|0)-(MH>>1))))hub=i}
  if(hub<0){const S=[mid],m=new Uint8Array(n);m[mid]=1;for(let i=0;i<S.length;i++)for(const e of [1,-1,MW,-MW]){const u=S[i]+e;if(u>=0&&u<n&&!m[u]&&bad(u)){m[u]=1;S.push(u)}}far=new Float64Array(n);for(let i=0;i<n;i++)far[i]=m[i]?0:big;gDist(far,MW,MH);for(let i=0;i<n;i++)far[i]=Math.sqrt(far[i])}
  const R=[],mids=hub>=0&&Math.hypot(hub%MW+.5-MW/2,(hub/MW|0)+.5-MH/2)<1.5,pts=L=>L.map(i=>mids&&i===hub?[WW/2,WH/2]:[X(i),Z(i)]);
  for(let c=0;c<4;c++){const p=curLayout.road.map(([x,y])=>cornerXY(c,x,y)),e=p[p.length-1],G=new Float64Array(n).fill(big);
    for(let i=1;i<p.length;i++)for(let t=0;t<=1;t+=.01)G[ti((p[i-1][0]+(p[i][0]-p[i-1][0])*t)*T,(p[i-1][1]+(p[i][1]-p[i-1][1])*t)*T)]=0;gDist(G,MW,MH);
    const end=Math.hypot(e[0]-MW/2,e[1]-MH/2)<6?hub:ti(e[0]*T,e[1]*T),L=roadWay(ti(p[0][0]*T,p[0][1]*T),i=>end>=0?i===end:far[i]>=2&&far[i]<3,i=>open(i,Math.sqrt(G[i])*.09+used[i]));if(!L)continue;
    for(const i of L)if(ter[i]===5)for(let a=-2;a<3;a++)for(const u of [i+a,i+a*MW])if(ter[u]===5)used[u]=1.6;
    /* it ends where it meets a road that is there already; two that meet at their ends become one */
    let hit=null;for(let a=4;a<L.length&&!hit;a++)for(const r of R){const b=r.L.findIndex(u=>Math.abs(u%MW-L[a]%MW)<2&&Math.abs((u/MW|0)-(L[a]/MW|0))<2);if(b>=0){hit=[a,r,b];break}}
    const ring=end<0;if(hit&&ring&&hit[0]>L.length-5)hit=null;if(!hit){R.push({L,ring});continue}
    const [a,r,b]=hit;if(!ring&&!r.to&&!r.one&&b>=r.L.length-4){r.L=r.L.slice(0,b+1).concat(L.slice(0,a+1).reverse());r.one=true}else R.push({L:L.slice(0,a+1),to:r})}
  /* and a street from every town: it starts between its two buildings (BLOCKS holds them by fours, one for each corner) and takes the shortest way to a road */
  const near=(x,y)=>{let b=-1,m=1e9;for(let j=-5;j<6;j++)for(let i=-5;i<6;i++){const X=(x|0)+i,Y=(y|0)+j,u=Y*MW+X,k=Math.hypot(i,j);if(X>0&&Y>0&&X<MW-1&&Y<MH-1&&room[u]>22&&k<m){m=k;b=u}}return b};
  const on=new Uint8Array(n);for(const r of R)for(const i of r.L)on[i]=1;
  for(let k=0;k+8<=BLOCKS.length;k+=8)for(let c=0;c<4;c++){const [a,b]=[BLOCKS[k+c],BLOCKS[k+4+c]].map(q=>[q[0]+q[2]/2,q[1]+q[3]/2]),two=Math.hypot(a[0]-b[0],a[1]-b[1])<13;
    for(const [x,y] of two?[[(a[0]+b[0])/2,(a[1]+b[1])/2]]:[[a[0],a[1]+2.5],[b[0],b[1]+2.5]]){const s=near(x,y),L=s<0?null:roadWay(s,i=>on[i],i=>open(i,0));if(!L||L.length<4||L.length>45)continue;R.push({L,to:R.find(r=>r.L.includes(L[L.length-1])),open:true});for(const i of L)on[i]=1}}
  const out=[],meet=(P,line)=>{const q=P[P.length-1],m=line.reduce((a,b)=>Math.hypot(b[0]-q[0],b[1]-q[1])<Math.hypot(a[0]-q[0],a[1]-q[1])?b:a);P.push([m[0],m[1]]);return P};let circle=null;
  const E=R.filter(r=>r.ring);if(E.length>2){const q=r=>r.L[r.L.length-1],ang=r=>Math.atan2(Z(q(r))-WH/2,X(q(r))-WW/2),O=E.slice().sort((a,b)=>ang(a)-ang(b)),L=[];let ok=true;
    O.forEach((r,k)=>{const g=q(O[(k+1)%O.length]),w=roadWay(q(r),i=>i===g,i=>open(i,Math.abs(far[i]-2.4)*.8));if(w)L.push(...pts(w).slice(0,-1));else ok=false});if(ok)out.push(circle=roadSmooth(L,F,true))}
  for(const r of R){const P=pts(r.L);r.line=roadSmooth(r.to?meet(P,r.to.line):r.ring&&circle?meet(P,circle):P,F);r.line.open=!!r.open;out.push(r.line)}return out}
function renderTerrain(){
  const M=curMap,K=4,W=MW*K,H=MH*K,N=W*H,S1=new Uint8Array(N*4),S2=new Uint8Array(N*4),RD=new Uint8Array(N*4),sm=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)};
  chasmInit();mesaInit();PLAZAS=[];for(const [bx,by] of BASES){const dx=bx<MW/2?1:-1,dy=by<MH/2?1:-1,cx=(bx+.5+dx*.6)*T,cy=(by+.5+dy*-.4)*T;const i=PLAZAS.length;PLAZAS.push([cx/T-5.6,cy/T-5,cx/T+5.6,cy/T+5]);if(i<4)GU.uGPl.value[i].set(cx,cy,dx/G_YARD)}
  for(let i=PLAZAS.length;i<4;i++)GU.uGPl.value[i].set(1e6,1e6,1);
  /* cracked yards around the large buildings of the towns */
  ruinPlan();const yards=BLOCKS.map(([x,y,w,h])=>[x-1,y-1,x+w+1,y+h+1]);for(const [,k,x,z] of RUINS)if(/^n_(shops|flats|corner|gas)/.test(k))yards.push([x/T-1.35,z/T-1.35,x/T+1.35,z/T+1.35]);PLAZAS.push(...yards);
  const mask=f=>{const a=new Float32Array(N);for(let y=0;y<H;y++)for(let x=0;x<W;x++)a[y*W+x]=+f((y/K|0)*MW+(x/K|0));return a};
  const blur=(a,r,n)=>{const b=new Float32Array(N);for(let k=0;k<n;k++){
    for(let y=0;y<H;y++){let s=0;const o=y*W;for(let x=-r;x<=r;x++)s+=a[o+Math.max(0,Math.min(W-1,x))];for(let x=0;x<W;x++){b[o+x]=s/(2*r+1);s+=a[o+Math.min(W-1,x+r+1)]-a[o+Math.max(0,x-r)]}}
    for(let x=0;x<W;x++){let s=0;for(let y=-r;y<=r;y++)s+=b[Math.max(0,Math.min(H-1,y))*W+x];for(let y=0;y<H;y++){a[y*W+x]=s/(2*r+1);s+=b[Math.min(H-1,y+r+1)*W+x]-b[Math.max(0,y-r)*W+x]}}}return a};
  const rk=blur(mask(i=>ter[i]===1?1:ter[i]===6?.42:0),3,2),wt=blur(mask(i=>ter[i]===2||ter[i]===5),4,2),fo=blur(mask(i=>ter[i]===3),3,2),ru=blur(mask(i=>ter[i]===4),4,2),cr=blur(mask(i=>cry[i]>0),6,2),oc=blur(mask(i=>ter[i]===1||ter[i]===3||ter[i]===4?1:ter[i]===6?.35:0),2,2);
  /* roads: distance from the middle of the nearest one, and how far along it (as a point on a circle, one turn per texture length) */
  ROADS=roadLines();const D1=new Float32Array(N).fill(1e3),D2=new Float32Array(N).fill(1e3),Us=new Float32Array(N),Vs=new Float32Array(N),q=T/K,rr=72;
  ROADS.forEach(P=>{const d=new Float32Array(N).fill(1e3),u=new Float32Array(N),v=new Float32Array(N);
    for(let i=1;i<P.length;i++){const [ax,az,s0]=P[i-1],[bx,bz]=P[i],l=Math.hypot(bx-ax,bz-az)||1,ex=(bx-ax)/l,ez=(bz-az)/l;
      for(let y=Math.max(0,((Math.min(az,bz)-rr)/q)|0);y<Math.min(H,(Math.max(az,bz)+rr)/q);y++)for(let x=Math.max(0,((Math.min(ax,bx)-rr)/q)|0);x<Math.min(W,(Math.max(ax,bx)+rr)/q);x++){
        const X=(x+.5)*q-ax,Z=(y+.5)*q-az,t=Math.max(0,Math.min(l,X*ex+Z*ez)),dd=Math.hypot(X-ex*t,Z-ez*t),o=y*W+x;if(dd<d[o]){d[o]=dd;u[o]=(X*ez-Z*ex)<0?-dd:dd;v[o]=s0+t}}}
    /* a street breaks off at its open end */
    if(P.open)for(let o=0;o<N;o++)if(d[o]<rr&&v[o]<70){const e=22*NZN((o%W+.5)*q/90,((o/W|0)+.5)*q/90)+26*NZN((o%W+.5)*q/31,((o/W|0)+.5)*q/31);d[o]+=90*sm(34+e,16+e,v[o])}
    for(let o=0;o<N;o++)if(d[o]<D1[o]){D2[o]=D1[o];D1[o]=d[o];Us[o]=u[o];Vs[o]=v[o]}else if(d[o]<D2[o])D2[o]=d[o]});
  /* no road under the foot of a table mountain */
  if(MESA)for(let o=0;o<N;o++){const f=sm(-44,-22,MESA.d[o])*150;D1[o]+=f;D2[o]+=f}
  const by=v=>Math.max(0,Math.min(255,Math.round(v*255))),dirt=M.dry||M.ice;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const o=y*W+x,i=o*4,X=(x+.5)*q,Z=(y+.5)*q,n=NZN(X/430,Z/430),n2=NZN(Z/170+.3,X/170);
    let bd=1e9;for(const [bx,bz] of BASES)bd=Math.min(bd,Math.hypot(X/T-bx,Z/T-bz));let pl=0;for(const p of PLAZAS){if(X<p[0]*T-8||Z<p[1]*T-8||X>p[2]*T+8||Z>p[3]*T+8)continue;pl=Math.max(pl,yards.includes(p)?sm(6,-18,gRound(X,Z,p,18))*(.3+.62*sm(.26,.46,n2)):sm(6,-20,gRound(X,Z,p,34)))}
    const up=MESA?sm(-12,0,MESA.d[o]):0,ds=D1[o],di=Math.max(sm(13,5,bd+(n-.5)*9)*.86,sm(64,26,ds+(n2-.5)*38)*.7,Math.min(1,cr[o]*1.9)*.85,Math.min(1,ru[o]*2.2)*.8);
    S1[i]=by(dirt?Math.max(di,sm(66,26,D2[o])):di);S1[i+1]=by(Math.min(1,rk[o]*1.75)*(.62+n2*.6)*(1-up*.62));S1[i+2]=by(sm(.06,.52,wt[o]));S1[i+3]=by(sm(.05,.6,fo[o]));
    S2[i]=by(Math.min(1,cr[o]*1.4));S2[i+1]=by(pl);S2[i+2]=by(Math.min(1,oc[o]*1.25)*(1-up));S2[i+3]=by(sm(58,36,D2[o]));
    const a=Vs[o]/G_TW*Math.PI*2;RD[i]=Math.max(0,Math.min(255,Math.round(128+Us[o]*2)));RD[i+1]=by(Math.cos(a)*.5+.5);RD[i+2]=by(Math.sin(a)*.5+.5);RD[i+3]=Math.max(0,Math.min(255,Math.round(ds*2)))}
  const tex=(d,w,h,f)=>{const t=new THREE.DataTexture(d,w,h,f||THREE.RGBAFormat);t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;return t};
  if(renderer){for(const k of ['uGS1','uGS2','uGRd','uGTb'])if(GU[k].value)GU[k].value.dispose();GU.uGS1.value=tex(S1,W,H);GU.uGS2.value=tex(S2,W,H);GU.uGRd.value=tex(RD,W,H);
    GU.uGTb.value=tex(new Uint8Array(MW*MH*16),MW*2,MH*2);for(let i=0;i<MW*MH;i++)if(cry[i]>0)groundTib(i,1);CFX.uCfTb.value=GU.uGTb.value}
  ROAD_D=D1;miniTerrain(D1)}
/* true where the edge of plateau h is a cliff in direction a, false at its ramps */
function hillWall(h,a){const c=Math.cos(a),s=Math.sin(a);for(const q of [.15,.5,-.2]){const t=ter[Math.max(0,Math.min(MH-1,Math.floor(h[1]+s*(h[2]+q))))*MW+Math.max(0,Math.min(MW-1,Math.floor(h[0]+c*(h[2]+q))))];if(t===6||t===1)return true}return false}
/* the ground as drawn: a plateau ends in a sheer drop at its cliffs, where the simulation has a slope that nobody can enter */
function cG(x,z){for(const h of HILLS){const dx=x-h[0]*T,dz=z-h[1]*T,d=Math.hypot(dx,dz),R=(h[2]+.22)*T;if(d>R-20&&d<R+14&&hillWall(h,Math.atan2(dz,dx))){const q=(d<R?R-20:R+14)/d;return hAt(h[0]*T+dx*q,h[1]*T+dz*q)}}
  return hAt(x,z)}
/* the same with the table mountains on it */
function cH(x,z){if(MESA){const d=mesaD(x,z);if(d>0)return mesaTop(x,z,d)}return cG(x,z)}
/* Table mountains: rock areas at least 4 x 4 tiles large rise as one block with steep walls and a flat top, the largest in two steps;
   smaller ones are heaps of boulders (scenery.js). Only their looks: for the game they are blocked tiles like all rock.
   d: how far a point lies inside the upper edge, negative outside, on a grid of 8 units; b: height of the ground around, per tile */
let MESA=null;const MS_IN=17,MS_R=26,MS_H=44,MS_2=66,MS_H2=24;
/* squared distance of every cell to the nearest cell that holds 0 (the others hold a large number) */
function gDist(f,W,H){const n=Math.max(W,H),v=new Int32Array(n),z=new Float64Array(n+1),g=new Float64Array(n);
  const run=(o,st,m)=>{for(let i=0;i<m;i++)g[i]=f[o+i*st];let k=0;v[0]=0;z[0]=-1e30;z[1]=1e30;
    for(let q=1;q<m;q++){let s;while((s=(g[q]+q*q-g[v[k]]-v[k]*v[k])/(2*(q-v[k])))<=z[k])k--;v[++k]=q;z[k]=s;z[k+1]=1e30}
    k=0;for(let q=0;q<m;q++){while(z[k+1]<q)k++;const e=q-v[k];f[o+q*st]=e*e+g[v[k]]}};
  for(let x=0;x<W;x++)run(x,W,H);for(let y=0;y<H;y++)run(y*W,1,W);return f}
function mesaInit(){
  MESA=null;const core=new Uint8Array(MW*MH),b=new Float32Array(MW*MH);let any=false;
  for(let y=1;y<MH-4;y++)for(let x=1;x<MW-4;x++){let ok=true;for(let k=0;k<16&&ok;k++)ok=ter[(y+(k>>2))*MW+x+(k&3)]===1;if(ok){any=true;for(let k=0;k<16;k++)core[(y+(k>>2))*MW+x+(k&3)]=1}}
  if(!any)return;const W=MW*4,H=MH*4,N=W*H,A=new Float64Array(N),B=new Float64Array(N),d=new Float32Array(N),far=1e12;
  for(let o=0;o<N;o++)A[o]=core[((o/W|0)>>2)*MW+((o%W)>>2)]?far:0;gDist(A,W,H);
  /* shrunk and grown again: that rounds the corners */
  for(let o=0;o<N;o++){A[o]=Math.sqrt(A[o])*8-4-MS_IN;B[o]=A[o]>=MS_R?0:far}gDist(B,W,H);
  for(let o=0;o<N;o++){const x=(o%W+.5)*8,z=((o/W|0)+.5)*8,q=B[o]>0?MS_R-Math.sqrt(B[o])*8:A[o];d[o]=q<-60?q:q+((NZN(x/210,z/210)-.5)*17+(NZN(x/66+.4,z/66)-.5)*7)*Math.min(1,(q+60)/50)}
  /* one height for each block of connected tiles: that of the open ground around it */
  const id=new Int32Array(MW*MH);for(let s=0,n=0;s<core.length;s++){if(!core[s]||id[s])continue;const L=[s];id[s]=++n;let h=0,c=0;
    for(let i=0;i<L.length;i++){const t=L[i];for(const e of [1,-1,MW,-MW]){const u=t+e;if(core[u]){if(!id[u]){id[u]=n;L.push(u)}}else if(u>=0&&u<core.length){const w=ter[u]===1?.02:1;h+=w*hAt((u%MW+.5)*T,((u/MW|0)+.5)*T);c+=w}}}for(const t of L)b[t]=h/c}
  for(let t=MW+1;t<core.length-MW-1;t++)if(!core[t])for(const e of [1,-1,MW,-MW,MW+1,MW-1,-MW+1,-MW-1])if(core[t+e]){b[t]=b[t+e];break}
  /* a second step only where there is room for it */
  const S=new Uint8Array(N);const lo=MS_2-4;for(let s=0;s<N;s++){if(d[s]<=lo||S[s])continue;const L=[s];S[s]=1;let n=0;for(let i=0;i<L.length;i++){if(d[L[i]]>MS_2)n++;for(const e of [1,-1,W,-W]){const u=L[i]+e;if(d[u]>lo&&!S[u]){S[u]=1;L.push(u)}}}if(n<460)for(const u of L)d[u]=lo}
  /* how high aircraft must stay (corner points of the tiles) */
  const M=MW+1;let up=new Float32Array(M*(MH+1)).fill(-60);MESA={d,b,core,W,H,up};
  for(let j=1;j<MH;j++)for(let i=1;i<MW;i++){const q=mesaD(i*T,j*T);if(q>0)up[j*M+i]=mesaTop(i*T,j*T,q)}
  for(let k=0;k<2;k++){const o=up.slice();for(let j=1;j<MH;j++)for(let i=1;i<MW;i++){let s=0;for(let a=-1;a<2;a++)for(let e=-1;e<2;e++)s+=up[(j+a)*M+i+e];o[j*M+i]=s/9}up=o}MESA.up=up}
/* value of such a grid at a point */
function gridD(F,x,z){const W=F.W,H=F.H,fx=Math.max(0,Math.min(W-1.001,x/8-.5)),fz=Math.max(0,Math.min(H-1.001,z/8-.5)),i=fx|0,j=fz|0,a=fx-i,b=fz-j,o=j*W+i,D=F.d;return (D[o]*(1-a)+D[o+1]*a)*(1-b)+(D[o+W]*(1-a)+D[o+W+1]*a)*b}
const mesaD=(x,z)=>gridD(MESA,x,z),chasmD=(x,z)=>gridD(CHW,x,z);
function mesaTop(x,z,d){return MESA.b[ti(x,z)]+MS_H+(NZN(x/250+.2,z/250)-.5)*9+(d>MS_2?MS_H2:0)}
function mesaUp(x,z){const fx=Math.max(0,Math.min(MW-.001,x/T)),fz=Math.max(0,Math.min(MH-.001,z/T)),i=fx|0,j=fz|0,a=fx-i,b=fz-j,M=MW+1,o=j*M+i,U=MESA.up;return (U[o]*(1-a)+U[o+1]*a)*(1-b)+(U[o+M]*(1-a)+U[o+M+1]*a)*b}
/* the ground as the player sees it: table mountains, the bottom of a chasm, or what units stand on */
const gV=(x,z)=>{if(MESA){const d=mesaD(x,z);if(d>0)return mesaTop(x,z,d)}if(CHW&&chasmD(x,z)<-4&&deckAt(x,z)<-1e8)return -CH_D;return gH(x,z)};
/* a chasm (maps with chasm:true): how far a point lies from its edge, positive on the land, and its depth as drawn */
let CHW=null;const CH_D=86;
function chasmInit(){
  CHW=null;if(!curMap.chasm)return;const W=MW*4,H=MH*4,N=W*H,A=new Float64Array(N),B=new Float64Array(N),d=new Float32Array(N),r=3;
  for(let o=0;o<N;o++){const t=ter[((o/W|0)>>2)*MW+((o%W)>>2)],c=t===2||t===5;A[o]=c?1e12:0;B[o]=c?0:1e12}gDist(A,W,H);gDist(B,W,H);
  for(let o=0;o<N;o++)d[o]=Math.max(-90,Math.min(90,(A[o]>0?.5-Math.sqrt(A[o]):Math.sqrt(B[o])-.5)*8));
  /* averaged, so that the steps of the tiles become a line */
  const e=new Float32Array(N);for(let k=0;k<2;k++){for(let y=0;y<H;y++)for(let x=0;x<W;x++){let s=0;for(let i=-r;i<=r;i++)s+=d[y*W+Math.max(0,Math.min(W-1,x+i))];e[y*W+x]=s/(2*r+1)}for(let y=0;y<H;y++)for(let x=0;x<W;x++){let s=0;for(let i=-r;i<=r;i++)s+=e[Math.max(0,Math.min(H-1,y+i))*W+x];d[y*W+x]=s/(2*r+1)}}
  for(let o=0;o<N;o++)d[o]+=5+(NZN((o%W)/14,(o/W|0)/14)-.5)*9;CHW={d,W,H}}
/* height of the ground as drawn (the mesh is made of flat triangles between points 16 units apart) */
function mH(x,z){x=Math.max(0,Math.min(WW-.01,x))/16;z=Math.max(0,Math.min(WH-.01,z))/16;const i=x|0,j=z|0,f=x-i,g=z-j,h=(a,b)=>cG((i+a)*16,(j+b)*16),b=h(0,1),d=h(1,0);if(f+g<=1){const a=h(0,0);return a+(d-a)*f+(b-a)*g}const c=h(1,1);return c+(b-c)*(1-f)+(d-c)*(1-g)}
/* the noise texture, read on the main thread */
function NZN(x,y){const D=NZ_TEX.image.data;x=(x-Math.floor(x))*256;y=(y-Math.floor(y))*256;const a=x|0,b=y|0,f=x-a,g=y-b,p=(i,j)=>D[((j&255)*256+(i&255))*4];return ((p(a,b)*(1-f)+p(a+1,b)*f)*(1-g)+(p(a,b+1)*(1-f)+p(a+1,b+1)*f)*g)/255}
/* small shaded relief map for the corner of the screen */
function miniTerrain(D1){
  const M=curMap,Q=TOUCH?3:5,W=MW*Q,H=MH*Q,S=groundSet(M),col=k=>{const s=S[G_SLOT.indexOf(k)],m=G_TEX[s.n][0];return m.map((v,i)=>v*s.t[i]*300)},A=col('a'),B=col('b'),C=col('c'),R=col('k'),F=M.ice?[92,112,104]:M.dry?col('f').map(v=>v*.7):[44,62,30],X=M.dry||M.ice?col('c').map(v=>v*.78):[92,92,90],WA=new THREE.Color(M.water),w=[WA.r*255,WA.g*255,WA.b*255];
  mmTerrain=document.createElement('canvas');mmTerrain.width=W;mmTerrain.height=H;const g=mmTerrain.getContext('2d'),im=g.createImageData(W,H),D=im.data,D_=GMAPS[M.key]||GMAPS.valley;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const u=(x+.5)/Q,v=(y+.5)/Q,X0=u*T,Z0=v*T,t=ter[(v|0)*MW+(u|0)],n=NZN(X0/1500,Z0/1500)*.62+NZN(X0/430,Z0/430)*.38,n2=NZN(Z0/430+.4,X0/430);let c=n2>D_.mix[1]?C:n>D_.mix[0]?B:A;
    if(t===1||t===6)c=R.map(k=>k*(.8+NZN(X0/60,Z0/60)*.45));else if(t===2||t===5)c=w;else if(t===3)c=F.map(k=>k*(.7+NZN(X0/50,Z0/50)*.7));else if(t===4)c=X.map(k=>k*.8);else if(D1[((y+.5)*4/Q|0)*MW*4+((x+.5)*4/Q|0)]<20)c=X;
    let sh=t===2||t===5?1:1+(hAt(X0-12,Z0-12)-hAt(X0+12,Z0+12))*.026+Math.max(0,hAt(X0,Z0))*.004;sh=Math.max(.45,Math.min(1.5,sh));const o=(y*W+x)*4;D[o]=c[0]*sh;D[o+1]=c[1]*sh;D[o+2]=c[2]*sh;D[o+3]=255}
  g.putImageData(im,0,0)}
/* what changes on the ground during a match, two points per tile: r = crystal glow (fades as a field is mined), g = slabs under buildings, b = burnt earth, a = lamp light at night */
function gPut(x0,y0,x1,y1,c,f){const t=GU.uGTb.value;if(!t)return;const d=t.image.data,W=MW*2,H=MH*2;let ch=false;for(let y=Math.max(0,y0);y<Math.min(H,y1);y++)for(let x=Math.max(0,x0);x<Math.min(W,x1);x++){const i=(y*W+x)*4+c,v=Math.max(0,Math.min(255,f(x,y,d[i])|0));if(d[i]!==v){d[i]=v;ch=true}}if(ch)t.needsUpdate=true}
const groundTib=(i,a)=>{const x=i%MW*2,y=(i/MW|0)*2;gPut(x,y,x+2,y+2,0,()=>a*255)};
const groundPad=e=>{if(skew(e.rot)){const q=boxB(e),R=Math.hypot(q.hw,q.hh);gPut(Math.floor((q.x-R)/T*2),Math.floor((q.y-R)/T*2),Math.ceil((q.x+R)/T*2),Math.ceil((q.y+R)/T*2),1,(i,j,o)=>{const [x,z]=boxLoc(q,(i+.5)*T/2,(j+.5)*T/2);return Math.max(o,255*Math.min(1,.5+Math.min(q.hw-Math.abs(x),q.hh-Math.abs(z))/(T/2)))})}
  else gPut(e.tx*2,e.ty*2,(e.tx+e.w)*2,(e.ty+e.h)*2,1,()=>255);groundGlow(e.x,e.y+e.h*6,Math.max(e.w,e.h)*16+34,.62)};
const groundBurn=(x,z,r,a)=>{const X=x/T*2,Y=z/T*2,q=r/T*2;gPut(Math.floor(X-q),Math.floor(Y-q),Math.ceil(X+q)+1,Math.ceil(Y+q)+1,2,(i,j,o)=>Math.max(o,a*255*Math.min(1,1.6*(1-Math.hypot(i+.5-X,j+.5-Y)/q))))};
/* light on the ground around a lamp or a building, seen at night; v = 0 takes it away */
const groundGlow=(x,z,r,v)=>{const X=x/T*2,Y=z/T*2,q=r/T*2;gPut(Math.floor(X-q),Math.floor(Y-q),Math.ceil(X+q)+1,Math.ceil(Y+q)+1,3,(i,j,o)=>{const k=Math.max(0,1-Math.hypot(i+.5-X,j+.5-Y)/q);return v?Math.max(o,v*255*k*k*(3-2*k)):k>0?0:o})};
/* ---- the shader ---- */
const G_PARS=`precision highp sampler2DArray;
uniform sampler2DArray uGC,uGN;uniform sampler2D uGS1,uGS2,uGRd,uGTb;uniform vec4 uGT[11];uniform float uGL[11],uGZ[11];uniform vec4 uGMx;uniform float uGPv,uGHi,uGIn,uGCh,uGNi,uGSh,uGPk;uniform sampler2D uGPc,uGPn;uniform vec3 uGPl[4];uniform vec2 uGDr;varying vec3 vGN;
vec3 gC,gB,gE;float gH,gR;
float gMix(float w,float hn){return smoothstep(-.28,.28,w*2.-1.+(hn-gH)*.72);}
/* lay one more ground over what is there: its high parts come through first (so a weight under .12 never shows). uGHi: 2 High, 1 Medium, 0 Low */
void gLay(float w,int i,vec2 uv,vec2 dx,vec2 dy){if(w<.12)return;float l=uGL[i],z=uGZ[i];vec4 t=uGT[i];uv*=z;dx*=z;dy*=z;vec4 c=textureGrad(uGC,vec3(uv,l),dx,dy);float k=gMix(w,c.a);if(k<.02)return;
  gC=mix(gC,c.rgb*t.rgb,k);gH=mix(gH,c.a,k);gR=mix(gR,t.a,k);if(uGHi>.5){vec2 n=textureGrad(uGN,vec3(uv,l),dx,dy).rg*2.-1.;gB=mix(gB,vec3(n.x,0.,n.y),k);}else gB*=1.-k;}
`;
const G_MAIN=`
 vec2 gp=vCfW.xz,gu=gp/${G_TILE}.,gx=dFdx(gu)*uGSh,gy=dFdy(gu)*uGSh,ax=gx*${(G_TILE/G_TW).toFixed(4)},ay=gy*${(G_TILE/G_TW).toFixed(4)};vec4 nA=texture2D(uNz,gp/1500.),nB=texture2D(uNz,gp.yx/430.+.21),nC=texture2D(uNz,gp/97.+.5);vec3 gn=normalize(vGN);
 float cfWt=0.,cfPud=0.,cfRgh=roughness,cfSub=0.,od=length(max(vec2(0.),max(-gp,gp-uCfSize)));
 vec2 su=(gp+(nC.rg-.5)*30.+(nB.rg-.5)*14.)/uCfSize;vec4 s1=texture2D(uGS1,su)*uGIn,s2=texture2D(uGS2,su)*uGIn;if(uGIn<.5)s1.g=smoothstep(150.,0.,od+(nB.g-.5)*160.)*.9;
 gC=vec3(.2);gB=vec3(0.);gE=vec3(0.);gH=.5;gR=.9;
 vec4 tb=texture2D(uGTb,(gp+(nC.rg-.5)*34.)/uCfSize)*uGIn;float tp=texture2D(uGTb,(gp+(nC.rg-.5)*7.+(nB.rg-.5)*4.)/uCfSize).g*uGIn;
 /* roads: strips of the road sheet, plain asphalt or bare earth where two meet, overgrown by crystal. Looked up first, because nothing under a road needs to be painted */
 float rW=0.;vec4 rC=vec4(0.);vec2 rN=vec2(0.);
 {vec4 rd=texture2D(uGRd,gp/uCfSize)*uGIn+vec4(0.,0.,0.,1.-uGIn);float ad=rd.a*127.5;if(ad<40.){float ru=(rd.r*255.-128.)*.5,wob=(nC.r-.5)*9.+(nB.g-.5)*6.,w=smoothstep(31.,mix(15.,24.,uGPv),ad+wob)*smoothstep(-2.6,-.9,vCfW.y);
   if(w>.01){float an=atan(rd.b*2.-1.,rd.g*2.-1.)/6.2831853;vec2 v=vec2((clamp(ru,-31.2,31.2)+mix(96.,32.,uGPv))/192.,an);float dx=dFdx(ru)/192.,dy=dFdy(ru)/192.;vec2 gX=vec2(dx,sqrt(max(0.,dot(ax,ax)-dx*dx))),gY=vec2(dy,sqrt(max(0.,dot(ay,ay)-dy*dy)));gX=clamp(gX,-.06,.06);gY=clamp(gY,-.06,.06);
    float jx=smoothstep(.25,.7,s2.a);vec4 c=textureGrad(uGC,vec3(v,uGL[9]),gX,gY);vec2 n=textureGrad(uGN,vec3(v,uGL[9]),gX,gY).rg*2.-1.;
    if(jx>.01&&uGPv>.5){float j=jx*smoothstep(23.6,22.,ad+wob*.35);vec4 e=textureGrad(uGC,vec3(gp/192.,uGL[10]),ax,ay);vec2 m=textureGrad(uGN,vec3(gp/192.,uGL[10]),ax,ay).rg*2.-1.;c=mix(c,e,j);n=mix(n,m,j);}else if(uGPv<.5)w*=1.-jx*.5;
    w*=smoothstep(.03,.30,c.a)*(1.-smoothstep(.35,.75,s2.g+(nC.g-.5)*.3))*(1.-.92*smoothstep(.22,.62,tb.r*(.62+nC.g*.8)));rW=w;rC=c;rN=n;}}}
 /* the yard of a base: its picture, and how much of the concrete is left at this point */
 float pW=0.,pI=0.;vec4 pC=vec4(0.);vec2 pN=vec2(0.);
 if(s2.g>.01&&uGPk>.5)for(int i=0;i<4;i++){vec2 q=(gp-uGPl[i].xy)*uGPl[i].z;if(abs(q.x)<.5&&abs(q.y)<.5){vec2 a=gx*${G_TILE}.*uGPl[i].z,b=gy*${G_TILE}.*uGPl[i].z;q+=.5;pC=textureGrad(uGPc,q,a,b);pN=(textureGrad(uGPn,q,a,b).rg*2.-1.)*sign(uGPl[i].z);pI=1.;pW=smoothstep(.02,.40,s2.g)*smoothstep(.05,.24,pC.a);break;}}
 float sW=clamp(max((s2.g*1.5-(1.-nC.g)*.55*(1.-s2.g))*(1.-pI),smoothstep(.30,.62,tp)),0.,1.);
 if(max(max(sW,rW),pW)<.999){
 /* open country: two grounds and bare earth, in patches set by slow noise. What another covers completely is not looked up */
 float wb=smoothstep(uGMx.x-.09,uGMx.x+.09,nA.r*.6+nB.g*.32+nC.r*.08),wc=smoothstep(uGMx.y-.08,uGMx.y+.08,nB.r*.5+nA.g*.36+nC.g*.14);wc=max(wc,s1.r*(.55+nC.g*.9));
 if(wb<1.&&wc<1.){vec4 c=vec4(0.);vec2 n=vec2(0.);
  /* the same ground twice, the second time turned, in patches: hides that the picture repeats */
  float t=uGHi>1.5?(nB.b*.5+nC.g+nA.g-1.25)*3.6:-1.;vec2 g0=gu*uGZ[0],x0=gx*uGZ[0],y0=gy*uGZ[0];if(t<.8){c=textureGrad(uGC,vec3(g0,uGL[0]),x0,y0);n=textureGrad(uGN,vec3(g0,uGL[0]),x0,y0).rg*2.-1.;}
  if(t>-.8){mat2 r=mat2(.766,-.643,.643,.766);vec2 v=r*g0*.83+.37,rx=r*x0*.83,ry=r*y0*.83;vec4 c2=textureGrad(uGC,vec3(v,uGL[0]),rx,ry);vec2 n2=(textureGrad(uGN,vec3(v,uGL[0]),rx,ry).rg*2.-1.)*r;float k=t<.8?smoothstep(-.2,.2,t+(c2.a-c.a)*.6):1.;c=mix(c,c2,k);n=mix(n,n2,k);}
  gC=c.rgb*uGT[0].rgb;gH=c.a;gB=vec3(n.x,0.,n.y);gR=uGT[0].a;}
 if(wc<1.)gLay(wb,1,gu*.91+.13,gx*.91,gy*.91);gLay(min(wc,1.),2,gu.yx*1.07+.41,gx.yx*1.07,gy.yx*1.07);
 gLay(s1.a*(.75+nC.r*.5),5,gu,gx,gy);gLay(min(1.,s1.g*(.7+nC.g*.7)),3,gu*1.1,gx*1.1,gy*1.1);gLay(s1.b,4,gu,gx,gy);
 /* ground eaten by crystal, glowing while the crystal stands; the earth around it is already dying */
 {gC*=mix(vec3(1.),vec3(.44,.47,.38),smoothstep(.0,.40,tb.r*(.72+nC.g*.6))*.85);float w=smoothstep(.16,.8,tb.r*(.62+nC.g*.8));if(w>.12){vec4 c=textureGrad(uGC,vec3(gu,uGL[6]),gx,gy);float k=gMix(w,c.a);gLay(w,6,gu,gx,gy);gE=vec3(.06,.72,.10)*max(0.,c.g-max(c.r,c.b)*1.35)*k*.62;}}
 /* worn slabs under a base */
 }
 if(rW<.999)gLay(sW,7,gp/${G_SLAB}.,gx*${(G_TILE/G_SLAB).toFixed(4)},gy*${(G_TILE/G_SLAB).toFixed(4)});
 if(pW>.01&&rW<.999){float k=gMix(pW,pC.a);gC=mix(gC,pC.rgb*uGT[7].rgb,k);gB=mix(gB,vec3(pN.x,0.,pN.y)*step(.5,uGHi),k);gH=mix(gH,pC.a,k);gR=mix(gR,uGT[7].a,k);gE*=1.-k;
  /* snow, sand or earth has blown over it: into joints, cracks and holes first */
  gLay(smoothstep(.44,.86,nB.r*.50+nC.g*.30+nA.g*.12+(1.-s2.g)*.62)*uGDr.y+.10,int(uGDr.x),gu*1.03+.3,gx,gy);}
 /* bare rock on steep ground, laid on from the sides and from above. fn: how the surface really lies; gn is smoothed across the
    edge of a cliff, and going by gn alone would smear the picture there */
 {float st=smoothstep(.10,.24,1.-gn.y+(nB.g-.5)*.10);if(st>.12&&rW<.999){vec3 px=dFdx(vCfW)/${G_TILE}.,py=dFdy(vCfW)/${G_TILE}.,q=vCfW/${G_TILE}.,fn=abs(normalize(cross(px,py))),a=(pow(abs(gn),vec3(4.))+.02)*smoothstep(.2,.55,fn);a/=a.x+a.y+a.z+1e-4;
   vec4 c=vec4(0.);vec3 b=vec3(0.);
   if(a.x>.04){c+=textureGrad(uGC,vec3(q.z,-q.y,uGL[8]),vec2(px.z,-px.y),vec2(py.z,-py.y))*a.x;vec2 n=textureGrad(uGN,vec3(q.z,-q.y,uGL[8]),vec2(px.z,-px.y),vec2(py.z,-py.y)).rg*2.-1.;b+=vec3(0.,-n.y,n.x)*a.x;}
   if(a.z>.04){c+=textureGrad(uGC,vec3(q.x,-q.y,uGL[8]),vec2(px.x,-px.y),vec2(py.x,-py.y))*a.z;vec2 n=textureGrad(uGN,vec3(q.x,-q.y,uGL[8]),vec2(px.x,-px.y),vec2(py.x,-py.y)).rg*2.-1.;b+=vec3(n.x,-n.y,0.)*a.z;}
   if(a.y>.04){c+=textureGrad(uGC,vec3(q.xz,uGL[8]),px.xz,py.xz)*a.y;vec2 n=textureGrad(uGN,vec3(q.xz,uGL[8]),px.xz,py.xz).rg*2.-1.;b+=vec3(n.x,0.,n.y)*a.y;}
   float k=gMix(st,c.a);gC=mix(gC,c.rgb*uGT[8].rgb,k);gB=mix(gB,b*.8,k);gH=mix(gH,c.a,k);gR=mix(gR,uGT[8].a,k);}}
 if(rW>.01){float k=gMix(rW,rC.a);gC=mix(gC,rC.rgb*uGT[9].rgb,k);gB=mix(gB,vec3(rN.x,0.,rN.y)*.8,k);gH=mix(gH,rC.a,k);gR=mix(gR,uGT[9].a,k);gE*=1.-k;}
 /* slow changes of tone and colour over the land; darker, damper ground close to rocks and trees */
 {float b=smoothstep(.12,.85,tb.b*(.55+nC.r*.5+nB.b*.35));gC*=mix(vec3(1.),vec3(.20,.185,.17)*(.7+nC.g*.7),b*.93);gR=mix(gR,.98,b);gE*=1.-b;}
 gC*=1.+(nA.r-.5)*.30+(nB.g-.5)*.24;gC*=mix(vec3(1.05,1.,.92),vec3(.95,1.,1.05),nB.r);gC*=1.-s2.b*.26;gC*=.80+.32*smoothstep(.05,.62,gH);
 {float fl=smoothstep(.965,.995,gn.y);cfPud=uCfWet*fl*smoothstep(.52,.62,nB.g*.55+nA.g*.25+(1.-gH)*.24);
  float bank=uGIn*(1.-uGCh)*smoothstep(1.2,-1.6,vCfW.y+(nB.g-.5)*2.)*step(.02,s1.b);cfSub=uGIn*(1.-uGCh)*step(vCfW.y,-2.6);gC*=mix(1.,.07,uGCh*smoothstep(-8.,-72.,vCfW.y));cfWt=max(uCfWet*(.55+cfPud*.45),bank*.8);gC*=1.-cfWt*.48;
  cfRgh=mix(clamp(gR+(gH-.5)*-.16+(nB.r-.5)*.1,.35,1.),mix(.42,.07,cfPud),cfWt);}
 if(uGNi>0.)gE+=gC*vec3(1.,.70,.40)*texture2D(uGTb,gp/uCfSize).a*uGIn*uGNi*1.7;
 diffuseColor.rgb=gC;`;
function groundCompile(inside){return sh=>{cfCompile(sh);Object.assign(sh.uniforms,GU);sh.uniforms.uGIn={value:inside};
  sh.vertexShader='varying vec3 vGN;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vGN=normal;');
  sh.fragmentShader=G_PARS+sh.fragmentShader.replace('#include <map_fragment>',G_MAIN).replace('texture2D(uCfTb,vCfW.xz/uCfSize).r','tb.r')
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=cfRgh;')
    .replace('#include <normal_fragment_maps>','{vec3 b=gB*'+G_SL.toFixed(1)+'*(1.-cfPud*.92);normal=normalize(normal+(viewMatrix*vec4(b,0.)).xyz);}')
    .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gE;')
    .replace('#include <aomap_fragment>',`#include <aomap_fragment>
 {float ao=(.62+.38*smoothstep(.0,.55,gH))*(1.-s2.b*.42);reflectedLight.indirectDiffuse*=ao;}
#if NUM_DIR_LIGHTS > 0
 if(cfPud>.01){vec3 up=cfToView(vec3(0.,1.,0.));float f=.06+.94*pow(1.-clamp(dot(up,geometry.viewDir),0.,1.),3.);reflectedLight.indirectSpecular+=irradiance*.32*(f*2.+.26)*cfPud;}
 /* sunlight focused by the ripples above: two drifting webs, brightest where they cross, fading with depth */
 if(cfSub>.5&&uCfCaus>0.){float dp=-2.6-vCfW.y;vec2 q=vCfW.xz/112.;float a=texture2D(uNz,q+vec2(uCfT*.011,uCfT*.007)).b,b=texture2D(uNz,q.yx*1.23-vec2(uCfT*.009,-uCfT*.012)+.4).b;
  float w=pow(min(a,b)*1.6+a*b,1.2);reflectedLight.directDiffuse+=directLight.color*vec3(.75,1.,.9)*w*.55*uCfCaus*smoothstep(.5,3.,dp)*exp(-dp*.2);
  reflectedLight.directDiffuse*=mix(vec3(1.),vec3(.55,.85,.88),min(1.,dp*.16));}
#endif`)}}
/* inside: 1 = the battlefield, 0 = the country around it */
function groundMat(inside){
  const m=new THREE.MeshStandardMaterial({roughness:.95,metalness:0,envMapIntensity:.12,vertexColors:!G2()});
  if(G2()){m.onBeforeCompile=groundCompile(inside);m.customProgramCacheKey=()=>'ground'}else m.onBeforeCompile=cfCompile;return m}
/* old graphics cards without texture arrays: plain colours from the vertices */
function groundPlain(geo){if(G2())return;const M=curMap,S=groundSet(M),c=S.map(s=>G_TEX[s.n][0].map((v,i)=>v*s.t[i])),p=geo.attributes.position,n=geo.attributes.normal,o=new Float32Array(p.count*3),D=GMAPS[M.key]||GMAPS.valley;
  for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),k=n.getY(i)<.85?8:NZN(z/430,x/430)>D.mix[1]?2:NZN(x/1500,z/1500)*.6+NZN(x/430,z/430)*.4>D.mix[0]?1:0;for(let j=0;j<3;j++)o[i*3+j]=c[k][j]}geo.setAttribute('color',new THREE.BufferAttribute(o,3))}
