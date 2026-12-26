'use strict';
/* ---------- scenery: rocks, cliffs, trees, grass, ruins and wrecks made in Blender (blender/models/rocks.py, neutral.py, blender/trees.py) ----------
   Purely cosmetic: the tiles decide what blocks, this file only dresses them. Placement uses its own random numbers, never rng(). */
let _sr=1;const srSeed=n=>{_sr=n|0};
const sr=()=>{let t=_sr=(_sr+0x6D2B79F5)|0;t=Math.imul(t^t>>>15,1|t);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296};
const srPick=a=>a[Math.min(a.length-1,(sr()*a.length)|0)];
/* trees of each map: kind and share, colour of the leaves, bushes per 64x64 tiles; ground cover: colour and density */
const SCN_MAPS={valley:{t:[['broad',.84],['pine',.16]],leaf:[.74,.86,.72],grass:[.92,.98,.72,1]},delta:{t:[['broad',.68],['pine',.32]],leaf:[.62,.80,.66],grass:[.78,.94,.68,1.15]},
  cross:{t:[['broad',1]],leaf:[.98,.82,.56],grass:[1.05,.98,.66,.9]},lake:{t:[['broad',.62],['pine',.38]],leaf:[.70,.84,.66],grass:[.88,1,.66,1.05]},
  dunes:{t:[['dead',1]],leaf:[1.05,.98,.86],grass:[1.25,1.05,.70,.16]},bowl:{t:[['dead',1]],leaf:[1.05,.95,.82],grass:[1.25,1.02,.66,.14]},sea:{t:[['dead',.6],['palm',.4]],leaf:[1.05,1,.84],grass:[1.22,1.06,.70,.18]},
  canyon:{t:[['dead',1]],leaf:[1.05,.88,.74],grass:[1.2,.92,.60,.16]},crater:{t:[['dead',1]],leaf:[.9,.76,.66],grass:[1.05,.8,.56,.10]},frost:{t:[['snow',1]],leaf:[1,1,1],grass:[1.2,1.12,.98,.22]},oasis:{t:[['palm',.86],['broad',.14]],leaf:[1.02,1.04,.84],grass:[1.12,1.12,.70,.40]}};
const scnMap=M=>SCN_MAPS[M.key]||SCN_MAPS.valley;
/* what stands on blocked tiles. One tile: bunkers, wrecks, remains; two by two: the houses of a town (green country, desert, snow); three by two: tall blocks */
const SCN_RUIN=[['p_remains',.24],['p_pillbox',.13],['p_fuel_depot',.10],['p_water_tower',.10],['p_traps',.09],['p_container',.10],['p_wreck_tank',.10],['p_wreck_truck',.08]],SCN_SMALL=['p_drums','p_crates','p_barrier'];
const SCN_HOUSE={green:[['n_villa',.22],['n_house',.22],['n_shops',.16],['n_flats',.15],['n_corner',.13],['n_gas',.06],['n_barn',.06]],dry:[['n_adobe',.32],['n_adobe2',.28],['n_corner',.12],['n_shops',.10],['n_flats',.10],['n_gas',.08]],ice:[['n_villa',.26],['n_house',.24],['n_barn',.14],['n_corner',.14],['n_shops',.12],['n_flats',.10]]};
const SCN_BLOCK=[['c_ruin',.32],['c_flats',.28],['c_office',.22],['c_works',.18]],SCN_CITY=[['c_ruin',.26],['c_flats',.24],['c_tower',.22],['c_office',.16],['c_works',.12]];
const scnHouses=M=>SCN_HOUSE[M.dry?'dry':M.ice?'ice':'green'];
/* how large a model is set down, so that it fits the tanks and soldiers */
const SCN_SIZE={p_pillbox:.86,p_traps:.76,p_container:.92,p_wreck_tank:.70,p_wreck_truck:.94,p_wreck_cars:1.22,p_lamp:1.2,p_pole:1.25};
const srWeigh=L=>{let r=sr()*L.reduce((a,b)=>a+b[1],0);for(const [k,w] of L)if((r-=w)<=0)return k;return L[0][0]};
/* ---- plants: leaf cards cut out of a picture ---- */
const PLANT={m:{},p:{}};
function plantLoad(k){if(PLANT.p[k])return PLANT.p[k];
  return PLANT.p[k]=Promise.all([artGet(artURL(k+'.glb')).then(r=>r.arrayBuffer()).then(b=>new Promise((ok,no)=>new THREE.GLTFLoader().parse(b,'',ok,no))),artTex(k+'_c.webp',TOUCH)]).then(([g,t])=>{
    const V={};g.scene.traverse(o=>{if(o.isMesh){o.geometry.computeBoundingSphere();V[o.name]=o.geometry}});t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;return PLANT.m[k]={tex:t,V}}).catch(e=>{PLANT.m[k]={bad:1};console.warn('plants',k,e);return null})}
const PLANT_CUT='#include <map_fragment>',PLANT_MAP=`
 vec4 tC=texture2D(map,vUv);{vec2 q=vUv*uTexR,a=dFdx(q),b=dFdy(q);float lod=max(0.,.5*log2(max(dot(a,a),dot(b,b))));if(tC.a*(1.+lod*.20)<.40)discard;}
 diffuseColor.rgb*=tC.rgb*1.45;`;
function plantMat(P,tint,grass){
  const m=new THREE.MeshStandardMaterial({map:P.tex,color:new THREE.Color(tint[0],tint[1],tint[2]),vertexColors:true,side:THREE.DoubleSide,roughness:.86,metalness:0,envMapIntensity:.16});const R=P.tex.size;
  m.onBeforeCompile=sh=>{cfCompile(sh);sh.uniforms.uTexR={value:R};sh.uniforms.uWind=CFX.uCfT;
    sh.vertexShader='uniform float uWind;\n'+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
#ifdef USE_INSTANCING
 {float w=uWind*1.15+instanceMatrix[3].x*.021+instanceMatrix[3].z*.017,h=max(position.y,0.);transformed.x+=(sin(w)+sin(w*2.3+position.z*.4)*.35)*h*h*${grass?'.02':'.00085'};transformed.z+=cos(w*.83)*h*h*${grass?'.014':'.0006'};}
#endif`);
    sh.fragmentShader='uniform float uTexR;\n'+sh.fragmentShader.replace(PLANT_CUT,PLANT_MAP)
      .replace('#include <normal_fragment_begin>','float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 geometryNormal=normal;')
      .replace('#include <aomap_fragment>',`#include <aomap_fragment>
#if NUM_DIR_LIGHTS > 0
 if(uCfQ>.5)reflectedLight.directDiffuse+=cfSSS(directionalLights[0].direction,geometry.viewDir,geometry.normal,mix(directionalLights[0].color,directLight.color,.7),diffuseColor.rgb*vec3(1.05,1.1,.45)*${grass?'.35':'.8'});
#endif`)};
  m.customProgramCacheKey=()=>grass?'grassy':'leafy';
  if(!P.depth)P.depth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:P.tex,alphaTest:.4,side:THREE.DoubleSide});
  return m}
/* by: {kind: {variant: [{m,col}]}}; returns the instanced meshes */
function plantPut(by,o){const out=[];for(const k in by){const P=PLANT.m[k];if(!P||P.bad)continue;const m=plantMat(P,o.tint||[1,1,1],!!o.grass);for(const v in by[k]){const L=by[k][v];if(!L.length||!P.V[v])continue;const c=instBatch(P.V[v],m,L,o);if(o.cast)for(const im of c.meshes)im.customDepthMaterial=P.depth;out.push([c,L])}}return out}
const plantAdd=(by,k,v,it)=>{const a=by[k]||(by[k]={});(a[v]||(a[v]=[])).push(it)};
/* ---- stone ---- */
const SCU={uStone:{value:new THREE.Vector3(1,1,1)}};
/* the ground of the open country (a and b of GMAPS), so that ledges and cliff tops carry the same grass, sand or snow as the land */
const STONE_GC=`precision highp sampler2DArray;uniform sampler2DArray uGC,uGN;uniform vec4 uGT[11];uniform float uGL[11],uGZ[11];uniform vec4 uGMx;
vec3 cfLand(vec2 p,vec3 n1){float w=smoothstep(uGMx.x-.09,uGMx.x+.09,texture2D(uNz,p/1500.).r*.6+texture2D(uNz,p.yx/430.+.21).g*.32+n1.r*.08);vec2 u=p/${G_TILE}.;
 return mix(texture(uGC,vec3(u*uGZ[0],uGL[0])).rgb*uGT[0].rgb,texture(uGC,vec3((u*.91+.13)*uGZ[1],uGL[1])).rgb*uGT[1].rgb,w);}
/* the picture of the cliff face (layer 8), laid on from three sides: sharp breaks and joints finer than the model. Returns colour and depth, b = slope */
vec4 cfRock(vec3 q,vec3 n,out vec3 b){vec3 w=pow(abs(n),vec3(4.));w/=w.x+w.y+w.z;float l=uGL[8];vec4 c=vec4(0.);b=vec3(0.);
 if(w.x>.05){vec3 u=vec3(q.z,-q.y,l);c+=texture(uGC,u)*w.x;vec2 g=texture(uGN,u).rg*2.-1.;b+=vec3(0.,-g.y,g.x)*w.x;}
 if(w.z>.05){vec3 u=vec3(q.x,-q.y,l);c+=texture(uGC,u)*w.z;vec2 g=texture(uGN,u).rg*2.-1.;b+=vec3(g.x,-g.y,0.)*w.z;}
 if(w.y>.05){vec3 u=vec3(q.xz,l);c+=texture(uGC,u)*w.y;vec2 g=texture(uGN,u).rg*2.-1.;b+=vec3(g.x,0.,g.y)*w.y;}
 return c;}
`;
function stoneMat(A,lip){
  const m=new THREE.MeshStandardMaterial({map:A.c,normalMap:A.n,normalScale:new THREE.Vector2(1.15,1.15),roughness:1,metalness:0,envMapIntensity:.2});
  m.onBeforeCompile=sh=>{cfCompile(sh);if(G2())Object.assign(sh.uniforms,GU);sh.uniforms.uStone=SCU.uStone;sh.uniforms.uLip={value:lip?1:0};
    sh.vertexShader='attribute float hgt;varying float vHg;varying vec3 vSN;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vHg=hgt;\n#ifdef USE_INSTANCING\n vSN=mat3(instanceMatrix)*normal;\n#else\n vSN=normal;\n#endif');
    sh.fragmentShader=(G2()?'#define CF_LAND\n':'')+'uniform vec3 uStone;uniform float uLip;varying float vHg;varying vec3 vSN;\n'+sh.fragmentShader.replace('#include <map_fragment>',`
 vec3 aNr=texture2D(normalMap,vUv).xyz,aB=texture2D(map,vUv).rgb*uStone,aD=vec3(0.);float aRg=aNr.b;
#ifdef CF_LAND
 if(uCfQ>.5){vec4 c=cfRock(vCfW/62.,normalize(vSN),aD);float d=dot(c.rgb,vec3(.8));aB*=(.34+.72*d)*(.72+.48*c.a);aB=mix(aB,aB*c.rgb*2.35,.40);}
#endif
 {vec4 n1=texture2D(uNz,vCfW.xz/64.),n2=texture2D(uNz,vCfW.zy/37.+.3);float up=normalize(vSN).y+(aNr.y-.5)*.5;
  float cov=smoothstep(mix(.60,.66,uLip),.98,up+(n1.g-.5)*.8+(n2.r-.5)*.4)*mix(uCfCov.a,1.,uLip);vec3 cc=uCfCov.rgb*(.62+n2.r*.6);
#ifdef CF_LAND
  if(cov>.01)cc=cfLand(vCfW.xz,n1.rgb)*(.80+n2.r*.35);
#endif
  aB=mix(aB,cc,cov);
  aB=mix(aB,uCfDirt*(.62+n2.g*.6),(1.-smoothstep(-1.,8.,vHg+(n1.r-.5)*7.))*.62);aB*=(1.-uCfWet*.34)*mix(1.,.08,smoothstep(-8.,-72.,vCfW.y));aRg=mix(aRg,.32,uCfWet*.7);}
 diffuseColor.rgb*=aB;`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=aRg;')
      .replace('#include <normal_fragment_maps>','vec3 mapN;mapN.xy=(aNr.xy*2.-1.)*normalScale;mapN.z=sqrt(max(0.,1.-dot(mapN.xy,mapN.xy)));normal=perturbNormal2Arb(-vViewPosition,normal,mapN,faceDirection);normal=normalize(normal+(viewMatrix*vec4(aD*1.05,0.)).xyz);')};
  if(G2()){const f=m.onBeforeCompile;m.onBeforeCompile=sh=>{f(sh);sh.fragmentShader=sh.fragmentShader.replace('void main() {',STONE_GC+'void main() {')}}
  m.customProgramCacheKey=()=>'stone';return m}
/* lists of placements by part name -> instanced meshes */
function stonePut(key,by,o){const A=ART.m[key];if(!A)return [];const m=stoneMat(A,key!=='m_rocks'),out=[];for(const p of A.parts)if(by[p.name]&&by[p.name].length)out.push([instBatch(p.geo,m,by[p.name],o),by[p.name]]);return out}
const scAt=(x,y,z,ry,sx,sy,sz,rx,rz)=>new THREE.Matrix4().compose(_p.set(x,y,z),_q.setFromEuler(_e.set(rx||0,ry,rz||0)),_s.set(sx,sy==null?sx:sy,sz==null?sx:sz));
const scTone=(a,b)=>{const v=a+sr()*(b-a),w=(sr()-.5)*.05;return new THREE.Color(v*(1+w),v,v*(1-w))};
/* the same for grass: some tufts are green, others dry as straw */
const scStraw=(a,b)=>{const v=a+sr()*(b-a),q=sr();const w=curMap.ice?.35:1;return new THREE.Color(v*(1+.20*q*w),v*(1-(.10-.04*q)*w),v*(1-(.18+.10*q)*w))};
const lowG=(x,z,r)=>{let h=1e9;for(const [a,b] of [[0,0],[-r,-r],[r,-r],[-r,r],[r,r]]){const X=x+a,Z=z+b;h=Math.min(h,outDist(X,Z)>.01?outH(X,Z):hAt(X,Z))}return h};
/* put a finished model on the ground many times; parts keep their place inside the model */
function artScatter(key,list,o){const A=ART.m[key],out=[];if(!A||!list.length)return out;const m=artMat(key,-1);for(const p of A.parts){const L=p.at.lengthSq()<1e-6?list:list.map(i=>({m:i.m.clone().multiply(new THREE.Matrix4().makeTranslation(p.at.x,p.at.y,p.at.z))}));out.push(instBatch(p.geo,m,L,Object.assign({cast:true},o)))}return out}
/* one model in several parts: by = lists of places by part name */
function artParts(key,by,o){const A=ART.m[key];if(!A)return false;const m=artMat(key,-1);for(const p of A.parts)if(by[p.name]&&by[p.name].length)instBatch(p.geo,m,by[p.name],Object.assign({cast:true},o));return true}
/* bridges: steel trusses along the middle, plain rails near the banks, piers below, an abutment at each end */
function artBridges(){
  if(!ART.m.p_bridge)return false;const by={seg:[],low:[],post:[],pier:[],end:[]},qy=[],E=new THREE.Euler(0,0,0,'YZX'),mt=(p,yaw,pit,sx,sy,sz)=>new THREE.Matrix4().compose(new THREE.Vector3(...p),new THREE.Quaternion().setFromEuler(E.set(0,yaw,pit)),new THREE.Vector3(sx,sy,sz));
  for(const b of BRIDGES){const yaw=-Math.atan2(b.dz,b.dx),n=Math.max(4,Math.round(b.vis/32)),l=b.vis/n,w=b.w/72,P=t=>[b.ax+b.dx*b.vis*t,b.yAt(t*b.vis/b.len),b.az+b.dz*b.vis*t],k0=n>6?2:1;
    for(let i=0;i<n;i++){const a=P(i/n),c=P((i+1)/n),pit=Math.atan2(c[1]-a[1],l),L=Math.hypot(l,c[1]-a[1])+.3,mid=i>=k0&&i<n-k0;by[mid?'seg':'low'].push({m:mt([(a[0]+c[0])/2,(a[1]+c[1])/2+.06,(a[2]+c[2])/2],yaw+(i&1)*Math.PI,i&1?-pit:pit,L/32,1,w)});
      if(i===k0-1)by.post.push({m:mt([a[0]+b.dx*l*.5,(a[1]+c[1])/2,a[2]+b.dz*l*.5],yaw,pit,l*.5/16,1,w)});if(i===n-k0)by.post.push({m:mt([a[0]+b.dx*l*.5,(a[1]+c[1])/2,a[2]+b.dz*l*.5],yaw+Math.PI,-pit,l*.5/16,1,w)});
      if(i>=k0&&i<=n-k0&&((i-k0)%2===0||i===n-k0))by.pier.push({m:mt(a,yaw,0,1,curMap.chasm?3.4:1,w)})}
    by.end.push({m:mt(P(0),yaw,0,1,1,w)});by.end.push({m:mt(P(1),yaw+Math.PI,0,1,1,w)});
    if(b.quay)qy.push({m:mt([b.bx,QUAY[3],b.bz],yaw+Math.PI,0,1,1,1)})}
  artScatter('p_quay',qy);return artParts('p_bridge',by)}
/* ---- loading ---- */
const scnKeys=M=>['m_rocks','m_mesa',...SCN_RUIN.map(a=>a[0]),...scnHouses(M).map(a=>a[0]),...SCN_SMALL,'p_wreck_cars','p_fence',...SCN_CITY.map(a=>a[0]),M.dry||M.ice?'p_pole':'p_lamp','p_bridge',...(M.key==='lake'?['p_quay']:[])].filter(k=>ART_SET.has(k)),scnPlants=M=>[...scnMap(M).t.map(a=>'t_'+a[0]),'t_grass'];
const scnReady=M=>{M=M||curMap;return (DCL.c||DCL.bad)&&scnKeys(M).every(k=>ART.m[k]||ART.failed[k])&&scnPlants(M).every(k=>PLANT.m[k])};
let scnMiss=false;
function scnNeed(M){return Promise.all([...scnKeys(M).map(k=>artLoad(k)),...scnPlants(M).map(plantLoad),decalLoad(),yardLoad()]).then(()=>{if(scnMiss&&world&&curMap===M)build3D()})}
/* ---- rocks and cliffs ---- */
/* closed lines at distance lv inside the edge of the table mountains or of a chasm (F); the high ground lies on the right-hand side */
function edgeLines(F,lv){
  const {d,W,H}=F,next=new Map(),E=[[],[[0,3]],[[1,0]],[[1,3]],[[2,1]],[[0,3],[2,1]],[[2,0]],[[2,3]],[[3,2]],[[0,2]],[[1,0],[3,2]],[[1,2]],[[3,1]],[[0,1]],[[3,0]],[]];
  const key=(i,j,e)=>e===0?(j*W+i)*2:e===2?((j+1)*W+i)*2:e===3?(j*W+i)*2+1:(j*W+i+1)*2+1;
  for(let j=0;j<H-1;j++)for(let i=0;i<W-1;i++){const o=j*W+i,m=(d[o]>lv?1:0)|(d[o+1]>lv?2:0)|(d[o+W+1]>lv?4:0)|(d[o+W]>lv?8:0);if(m&&m<15)for(const [a,b] of E[m])next.set(key(i,j,a),key(i,j,b))}
  const at=k=>{const o=k>>1,i=o%W,j=o/W|0,v=k&1,p=o+(v?W:1),t=(lv-d[o])/(d[p]-d[o]);return [(i+.5+(v?0:t))*8,(j+.5+(v?t:0))*8]},out=[];
  while(next.size){const L=[];let k=next.keys().next().value;while(next.has(k)){const n=next.get(k);next.delete(k);L.push(at(k));k=n}if(L.length>7)out.push(L)}return out}
/* pieces of wall along a closed line, one every 50 units, shorter ones where it turns. put(x, z, outward direction, length) */
function wallLine(P,put){
  const n=P.length,A=P.map((p,i)=>{const a=P[(i+n-3)%n],b=P[(i+3)%n];return Math.atan2(b[1]-a[1],b[0]-a[0])}),C=[0];
  for(let i=0;i<n;i++){const p=P[i],q=P[(i+1)%n];C.push(C[i]+Math.hypot(q[0]-p[0],q[1]-p[1])/50+Math.abs(angd(A[i],A[(i+1)%n]))/.8)}
  const N=Math.max(4,Math.round(C[n]));let i=0;const at=c=>{while(i<n-1&&C[i+1]<c)i++;const t=(c-C[i])/(C[i+1]-C[i]||1),p=P[i],q=P[(i+1)%n];return [p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]};
  let a=at(0);for(let k=0;k<N;k++){const m=at((k+.5)/N*C[n]),b=k===N-1?P[0]:at((k+1)/N*C[n]),dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1;put((a[0]+b[0])*.2+m[0]*.6,(a[1]+b[1])*.2+m[1]*.6,dz/l,-dx/l,l);a=b}}
function buildRocks(){
  const M=curMap,k=groundSet(M)[G_SLOT.indexOf('k')].t;SCU.uStone.value.set(k[0]*1.14,k[1]*1.14,k[2]*1.14);srSeed(7001+MW*31+M.key.length*977);
  if(!ART.m.m_rocks||!ART.m.m_mesa)return;
  const R={},W={},WALL=['t1','t2','t3'],add=(B,n,m,a,b)=>{(B[n]||(B[n]=[])).push({m,col:scTone(a||.86,b||1.12)})},isR=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&ter[y*MW+x]===1,edge=(x,y)=>x<1||y<1||x>=MW-1||y>=MH-1;
  /* rock tiles: the largest formation that fits, then smaller ones */
  const used=new Uint8Array(MW*MH),T0=[];for(let y=1;y<MH-1;y++)for(let x=1;x<MW-1;x++)if(ter[y*MW+x]===1)T0.push([x,y]);for(let i=T0.length-1;i>0;i--){const j=(sr()*(i+1))|0,t=T0[i];T0[i]=T0[j];T0[j]=t}
  /* large areas are table mountains (ground.js): walls along their edge, a few boulders on top and at the foot */
  if(MESA){for(let i=0;i<used.length;i++)if(MESA.core[i])used[i]=1;
    for(const lv of [0,MS_2])for(const P of edgeLines(MESA,lv))wallLine(P,(x,z,nx,nz,l)=>{
      const top=mesaTop(x-nx*7,z-nz*7,lv+7),bot=lv?mesaTop(x+nx*12,z+nz*12,lv-12)-1:Math.min(hAt(x+nx*17-nz*l*.35,z+nz*17+nx*l*.35),hAt(x+nx*17+nz*l*.35,z+nz*17-nx*l*.35),hAt(x+nx*17,z+nz*17))-1,hh=top-bot;if(hh<4)return;
      /* of the upper step only the band above the ledge shows, the rest is below the ground */
      add(W,srPick(WALL),scAt(x,lv?top-48:bot,z,-Math.atan2(nz,nx)+(sr()-.5)*.06,.96+sr()*.14,lv?1:hh/48,Math.max(.42,Math.min(1.2,(l+17)/66))),.92,1.08);
      if(sr()<.34){const s=.42+sr()*.42,o=(lv?12:17)+sr()*7,a=(sr()-.5)*l;add(R,srPick(['r1','r2','r3']),scAt(x+nx*o-nz*a,bot-1,z+nz*o+nx*a,sr()*6.283,s))}});
    for(let i=0;i<used.length;i++)if(MESA.core[i]&&sr()<.34){const x=(i%MW+sr())*T,z=((i/MW|0)+sr())*T,d=mesaD(x,z);if(d<16||Math.abs(d-MS_2)<24)continue;const s=.28+sr()*sr()*.55;add(R,srPick(['r1','r2','r3']),scAt(x,mesaTop(x,z,d)-2*s,z,sr()*6.283,s,s*(.7+sr()*.5)))}}
  const fits=(x,y,n)=>{for(let j=0;j<n;j++)for(let i=0;i<n;i++)if(!isR(x+i,y+j)||edge(x+i,y+j)||used[(y+j)*MW+x+i])return false;return true},take=(x,y,n)=>{for(let j=0;j<n;j++)for(let i=0;i<n;i++)used[(y+j)*MW+x+i]=1};
  for(const [n,pl] of [[3,['m1','m2']],[2,['b1','b2']],[1,['r1','r2','r3']]])for(const [x,y] of T0){if(!fits(x,y,n))continue;take(x,y,n);const c=n/2*T,j=n>1?6:4,X=x*T+c+(sr()-.5)*j,Z=y*T+c+(sr()-.5)*j,s=n===1?.92+sr()*.34:.94+sr()*.16;add(R,srPick(pl),scAt(X,lowG(X,Z,n*T*.3)-1.5,Z,sr()*6.283,s,s*(.82+sr()*.42)))}
  /* the rim of the map: a broken ridge that carries on outside */
  for(let sd=0;sd<4;sd++){const L=sd<2?MW:MH;for(let i=0;i<L;){const r=sr(),n=r<.2?3:r<.62?2:1,out=n===3?-24:n===2?-7:12,a=(i+n/2)*T+(sr()-.5)*8,o=out+(sr()-.5)*8,X=sd===0||sd===1?a:sd===2?o:WW-o,Z=sd===0?o:sd===1?WH-o:a,s=.92+sr()*.24;
    add(R,srPick(n===3?['m1','m2']:n===2?['b1','b2']:['r1','r2','r3']),scAt(X,lowG(X,Z,n*T*.3)-2,Z,sr()*6.283,s,s*(sd===1?.6+sr()*.25:.8+sr()*.5)));i+=n*.92}}
  /* cliffs: wall pieces around every plateau, open where the ramps are */
  for(const L of HILLS){const [cx,cy,r]=L,R0=(r+.22)*T,n=Math.max(5,Math.round(6.2832*R0/48)),a0=sr()*6.28,wall=a=>hillWall(L,a);
    for(let i=0;i<n;i++){let a=a0+i/n*6.2832,w=1;const h=26/R0,l=wall(a-h),q=wall(a+h);if(!wall(a)&&!(l&&q))continue;if(!l&&!q)w=.5;else if(!l){a+=h*.42;w=.66}else if(!q){a-=h*.42;w=.66}
      const c=Math.cos(a),s=Math.sin(a),top=hAt(cx*T+c*(R0-20),cy*T+s*(R0-20)),bot=hAt(cx*T+c*(R0+14),cy*T+s*(R0+14)),hh=top-bot;if(hh<4)continue;
      const u=(sr()-.5)*2,k=Math.max(1,hh/46);add(W,srPick(WALL),scAt(cx*T+c*(R0+u),top-48*k,cy*T+s*(R0+u),-a+(sr()-.5)*.07,.96+sr()*.12,k,w*(.99+sr()*.08)),.92,1.08)}}
  /* a chasm: two rows of the same walls lead down from its edge into the dark */
  if(CHW)for(const P of edgeLines(CHW,0))wallLine(P,(x,z,nx,nz,l)=>{const y=hAt(x-nx*3,z-nz*3)+(BRIDGES.length&&deckAt(x,z)>-1e8?-4:.3),a=-Math.atan2(nz,nx);
    for(const [o,h] of [[0,48],[17,95]])add(W,srPick(WALL),scAt(x+nx*o,y-h,z+nz*o,a+(sr()-.5)*.08,1+sr()*.12,1,Math.max(.42,Math.min(1.2,(l+17)/66))),.92,1.08)});
  /* tiles of a cliff ring that lie away from the plateau edge still need something in the way */
  for(let y=1;y<MH-1;y++)for(let x=1;x<MW-1;x++)if(ter[y*MW+x]===6&&!HILLS.some(h=>Math.abs(Math.hypot(x+.5-h[0],y+.5-h[1])-h[2]-.2)<1)){const X=(x+.5)*T,Z=(y+.5)*T;add(R,srPick(['r1','r2','r3']),scAt(X,lowG(X,Z,10)-1.5,Z,sr()*6.28,1.05))}
  /* boulders in the country beyond */
  for(let i=0;i<170;i++){const x=-760+sr()*(WW+1520),z=-760+sr()*(WH+1520),d=outDist(x,z);if(d<40||d>760||sr()>Math.exp(-d/420)+.15)continue;const n=sr()<.35?['m1','m2']:['b1','b2','r1','r2','r3'],s=1+sr()*(.4+d/600);add(R,srPick(n),scAt(x,outH(x,z)-3*s,z,sr()*6.28,s,s*(.8+sr()*.5)))}
  stonePut('m_rocks',R,{cast:true});stonePut('m_mesa',W,{cast:true})}
/* ---- trees ---- */
/* bare trees are grey and weathered, or they would vanish in front of the sand */
const DEADWOOD=new THREE.Color(.56,.57,.62);
function treeAt(by,x,y,z,s){const S=scnMap(curMap).t,k='t_'+srWeigh(S),v='v'+(1+((sr()*3)|0)),c=scTone(.84,1.14);if(k==='t_dead')c.multiply(DEADWOOD);plantAdd(by,k,v,{m:scAt(x,y,z,sr()*6.283,s,s*(.92+sr()*.2)),col:c})}
function buildTrees(){
  srSeed(8101+MW);const by={},sc=curMap.tree==='dead'?1.25:1.62;
  for(let i=0;i<MW*MH;i++){if(ter[i]!==3)continue;const tx=i%MW,ty=(i/MW)|0,n=sr()<.28?2:1;for(let k=0;k<n;k++){const x=(tx+.16+sr()*.68)*T,z=(ty+.16+sr()*.68)*T;treeAt(by,x,hAt(x,z)-.6,z,sc*(.78+sr()*.5))}}
  /* gardens: a tree in front of a villa, at the corner of many another house */
  for(const R of RUINS){if(R[1][0]!=='n'||sr()<(R[1]==='n_villa'?.1:curMap.dry?.7:.5))continue;const [x,z]=R[1]==='n_villa'?plotAt(R,-21,21):plotAt(R,sr()<.5?-29:29,sr()<.6?-29:27);treeAt(by,x,hAt(x,z)-.6,z,sc*(.50+sr()*.24))}
  if(MESA)for(let i=0;i<MW*MH;i++)if(MESA.core[i]&&sr()<(curMap.dry?.10:.24)){const x=(i%MW+sr())*T,z=((i/MW|0)+sr())*T,d=mesaD(x,z);if(d>18&&Math.abs(d-MS_2)>24)treeAt(by,x,cH(x,z)-.6,z,sc*(.55+sr()*.4))}
  const L={},dead=curMap.dry,nC=Math.round((dead?26:64)*(GFX==='low'||TOUCH?.45:1));
  for(let c=0;c<nC;c++){let cx=0,cz=0,d=0,ok=false;for(let q=0;q<40&&!ok;q++){cx=-620+sr()*(WW+1240);cz=-620+sr()*(WH+1240);d=outDist(cx,cz);ok=d>30&&d<620&&sr()<Math.exp(-d/330)+.08}if(!ok)continue;
    const n=dead?2+(sr()*4|0):6+(sr()*11|0),w=dead?90:70+n*7;for(let k=0;k<n;k++){const x=cx+(sr()-.5)*w,z=cz+(sr()-.5)*w;if(outDist(x,z)<16)continue;treeAt(L,x,outH(x,z)-1,z,sc*(.85+sr()*.6))}}
  plantPut(by,{cast:true,tint:scnMap(curMap).leaf});plantPut(L,{cast:true,tint:scnMap(curMap).leaf})}
/* ---- crystals: bundles of slanted, pointed columns that burst out of the ground, and splinters in between ----
   cr: distance to the left and right edge of the face and to the shoulder where the point begins, and a random number per face;
   crh: how far up its own column a point lies. CBIG bundles and the rest splinters per tile; the bundles come in CVAR shapes */
const CBIG=3,CPER=CBIG+7,CVAR=3;
function shardMaker(sd){const pos=[],nor=[],cr=[],hh=[],A=new THREE.Vector3(),B=new THREE.Vector3(),N=new THREE.Vector3(),rn=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
  const tri=(P,C,r,h)=>{A.subVectors(P[1],P[0]);B.subVectors(P[2],P[0]);N.crossVectors(A,B).normalize();for(let k=0;k<3;k++){pos.push(P[k].x,P[k].y,P[k].z);nor.push(N.x,N.y,N.z);cr.push(C[k][0],C[k][1],C[k][2],r);hh.push(h?Math.max(0,P[k].y/h):.5)}};
  /* place, radius, height, lean, number of sides, turn, how slanted the point is */
  const shard=(ox,oz,r,h,lx,lz,n,ph,tx)=>{const sh=.70+rn()*.15,at=(a,rr,y)=>new THREE.Vector3(ox+lx*y+Math.cos(a)*rr,y,oz+lz*y+Math.sin(a)*rr),an=[],top=[],bot=[];for(let i=0;i<n;i++){const a=ph+(i+(rn()-.5)*.45)/n*6.2832,w=r*(.86+rn()*.28);an.push(a);bot.push(at(a,w*.90,0));top.push(at(a,w,h*(sh+Math.cos(a-ph)*tx*.10)))}
    const tip=at(ph,r*.42*tx,h);for(let i=0;i<n;i++){const j=(i+1)%n,q=rn();tri([bot[i],top[i],top[j]],[[0,1,1],[0,1,0],[1,0,0]],q,h);tri([bot[i],top[j],bot[j]],[[0,1,1],[1,0,0],[1,0,1]],q,h);tri([top[i],tip,top[j]],[[0,1,0],[0,0,1],[1,0,0]],rn(),h)}};
  const geo=()=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('cr',new THREE.Float32BufferAttribute(cr,4));g.setAttribute('crh',new THREE.Float32BufferAttribute(hh,1));return g};
  return {rn,tri,shard,geo}}
/* a bundle: tall ones in the middle, rings that lean outwards, splinters around the foot. One unit high */
function bundleGeo(v){return gk('bundle'+v,()=>{const S=shardMaker(211+v*97),rn=S.rn,u=(a,b)=>a+rn()*(b-a);
  const ring=(n,d0,d1,l0,l1,h0,h1,r0,r1,k)=>{const o=rn()*6.28;for(let i=0;i<n;i++){const a=o+(i+(rn()-.5)*.75)/n*6.2832,d=u(d0,d1),l=u(l0,l1),b=a+(rn()-.5)*.5;S.shard(Math.cos(a)*d,Math.sin(a)*d,u(r0,r1),u(h0,h1),Math.cos(b)*l,Math.sin(b)*l,k,rn()*6.28,.9)}};
  S.shard(0,0,.128,1,u(-.09,.09),u(-.09,.09),6,rn()*6.28,1);ring(3+v%2,.15,.22,.03,.17,.52,.88,.080,.112,6);ring(4,.24,.36,.12,.38,.26,.54,.056,.086,6);ring(5,.34,.54,.06,.46,.08,.24,.034,.058,5);return S.geo()})}
/* three splinters */
function splintGeo(){return gk('splint',()=>{const S=shardMaker(5);S.shard(0,0,.13,1,.10,.05,5,.3,1);S.shard(.20,.08,.095,.66,.30,.10,5,1,.9);S.shard(-.15,.18,.080,.50,-.30,.28,4,2,.8);return S.geo()})}
const crysMt=()=>{const ice=curMap.ice,m=new THREE.MeshStandardMaterial({envMapIntensity:ice?.34:.55,color:ice?0xb4c0b4:0xffffff,emissive:0x2cc22a,emissiveIntensity:.62,roughness:.13,metalness:.02});m.onBeforeCompile=crystalCompile;m.customProgramCacheKey=()=>'crystal';return m};
/* what a harvester carries: a heap of shards in its hopper. World.js raises it with the load */
function addHeap(g,x){
  const q=gk('heap',()=>{const S=shardMaker(77),L=[],v=(a,b,c)=>new THREE.Vector3(a,b,c),n=[[.5,.5,.5],[.5,.5,.5],[.5,.5,.5]];S.tri([v(-8,.5,-6.4),v(-8,.5,6.4),v(8,.5,6.4)],n,.3);S.tri([v(-8,.5,-6.4),v(8,.5,6.4),v(8,.5,-6.4)],n,.3);
    for(let k=0;k<400&&L.length<34;k++){const a=(S.rn()-.5)*14.6,b=(S.rn()-.5)*11.4;if(L.some(p=>Math.hypot(p[0]-a,p[1]-b)<1.9))continue;L.push([a,b]);const c=1-Math.hypot(a/9,b/7)*.42,r=S.rn();S.shard(a,b,(1.0+r*1.1)*(.8+c*.3),(.85+S.rn()*.75)*c,(a/8+(S.rn()-.5)*1.4)*.8,(b/6.4+(S.rn()-.5)*1.4)*.8,5+(k&1),S.rn()*6.28,.9)}return S.geo()});
  const m=part(q,MT.load||(MT.load=crysMt()),x,11.6,0);m.name='bin';m.userData.keep=m.userData.heap=true;m.scale.y=4.6;g.add(m)}
let crysLast=null;
function crysMat(i,k,a,out){
  const tx=i%MW,ty=(i/MW)|0,sc=.35+Math.min(1,a/(cryMax?cryMax[i]||700:700))*.65,h=((i*2654435761+k*40503+977)>>>0),r01=v=>((h>>>v)%1000)/1000,big=k<CBIG,e=crysRim[i];
  /* one tall bundle near the middle, two lower ones beside it, splinters all over; lower towards the rim of the field */
  const an=big?k*2.5+((i*7919)%628)/100+r01(3)*.6:k*2.4+r01(3)*.9,dist=k===0?r01(7)*7:big?10+r01(7)*6:4+Math.sqrt((k-CBIG+.5)/(CPER-CBIG))*13+r01(7)*3,tilt=big?r01(13)*.20:.10+r01(11)*.45;
  const ht=(k===0?20+r01(9)*r01(6)*22:big?9+r01(5)*r01(8)*15:2.8+r01(5)*r01(8)*5.6)*sc*(big?e:.6+.4*e),wd=big?ht*(.60+r01(15)*.34)+3.4*sc:ht*(.70+r01(15)*.45)+.6;
  const px=tx*T+16+Math.cos(an)*dist,pz=ty*T+16+Math.sin(an)*dist;
  _v3.set(Math.sin(an),0,-Math.cos(an));_q.setFromAxisAngle(_v3,tilt);const qb=new THREE.Quaternion().setFromAxisAngle(_Y,r01(2)*6.28);_q.multiply(qb);
  _p.set(px,hAt(px,pz)-.6,pz);_s.set(wd,ht,wd);return out.compose(_p,_q,_s)}
/* how tall the crystals of a tile grow: less where the field ends */
let crysRim=null;
function buildCrystals(){
  crysList=[];crysRim=new Float32Array(MW*MH);const at=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&cry[y*MW+x]>0;
  for(let i=0;i<MW*MH;i++)if(cry[i]>0){crysList.push(i);let n=0;const x=i%MW,y=i/MW|0;for(let b=-2;b<3;b++)for(let a=-2;a<3;a++)n+=at(x+a,y+b);crysRim[i]=.50+.62*Math.min(1,n/23)}crysLast=null;
  /* every shape is a batch of its own: slot n of the fields lies in batch V[n] at place S[n] */
  const N=crysList.length*CPER,V=new Uint8Array(N),S=new Int32Array(N),L=Array.from({length:CVAR+1},()=>[]);let n=0;
  for(const i of crysList)for(let k=0;k<CPER;k++,n++){const h=((i*2654435761+k*40503+977)>>>0),t=((h>>>6)%1000)/1000,v=V[n]=k<CBIG?(h>>>9)%CVAR:CVAR;S[n]=L[v].length;L[v].push({m:crysMat(i,k,700,new THREE.Matrix4()),col:new THREE.Color(.60+t*.60,.84+t*.24,.70+(1-t)*.70).multiplyScalar(k<CBIG?1:.60),hide:true})}
  const cm=crysMt(),B=L.map((l,v)=>l.length?instBatch(v<CVAR?bundleGeo(v):splintGeo(),cm,l,{cast:v<CVAR}):null);crysM={material:cm,set(n,m){B[V[n]].set(S[n],m)}};crysMist()}
/* green vapour that creeps between the crystals of a field: two thin sheets over the ground, seen where the field still stands */
const MISTU={uK:{value:.3},uC:{value:new THREE.Color(.16,.52,.24)}};
function crysMist(){
  if(!G2()||!crysList.length)return;const M=new Uint8Array(MW*MH),P=[],Y=[],I=[];for(const i of crysList){const x=i%MW,y=i/MW|0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++)if(x+a>=0&&y+b>=0&&x+a<MW&&y+b<MH)M[(y+b)*MW+x+a]=1}
  for(const lay of [0,1]){const id=new Map(),put=(x,z)=>{const k=z*4096+x;let v=id.get(k);if(v===undefined){id.set(k,v=Y.length);const X=x*16,Z=z*16;P.push(X,cH(Math.min(X,WW-1),Math.min(Z,WH-1))+(lay?13:5.5),Z);Y.push(lay)}return v};
    for(let i=0;i<MW*MH;i++)if(M[i])for(let q=0;q<4;q++){const x=(i%MW)*2+(q&1),z=(i/MW|0)*2+(q>>1),a=put(x,z),b=put(x+1,z),c=put(x+1,z+1),d=put(x,z+1);I.push(a,d,b,b,d,c)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('lay',new THREE.Float32BufferAttribute(Y,1));g.setIndex(I);
  const m=new THREE.ShaderMaterial({uniforms:{uTb:GU.uGTb,uNz:CFX.uNz,uT:CFX.uCfT,uVis:CFU,uSize:CFZ,uK:MISTU.uK,uC:MISTU.uC},transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
    vertexShader:'attribute float lay;varying vec4 vP;void main(){vP=vec4(position,lay);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D uTb,uNz,uVis;uniform float uT,uK;uniform vec2 uSize;uniform vec3 uC;varying vec4 vP;
void main(){vec2 p=vP.xz,uv=p/uSize;vec2 w=texture2D(uNz,p/210.+uT*.004).rg-.5;float g=texture2D(uTb,(p+w*26.)/uSize).r;if(g<.03||uK<=0.)discard;
 float n=texture2D(uNz,p/330.+w*.10+vec2(uT*.0050,uT*.0032)+vP.w*.37).r*.62+texture2D(uNz,p.yx/140.-w*.16-vec2(uT*.0085,-uT*.0060)).g*.38;
 float a=smoothstep(.10,.85,g)*smoothstep(.40,.80,n)*uK*(1.-vP.w*.35)*smoothstep(.6,1.,texture2D(uVis,uv).r);
 vec3 c=uC*(.75+.6*n);
 #ifdef TONE_MAPPING
 c=toneMapping(c);
 #endif
 gl_FragColor=vec4(c*a,a);}`});
  const o=new THREE.Mesh(g,m);o.renderOrder=6;o.frustumCulled=false;o.name='mist';world.add(o);noMirror.push(o)}
/* ---- ground cover. noMirror: ground and small things left out of the water reflection (emptied in build3D); clearDetail (world.js) removes what a building covers ---- */
let scat=[],noMirror=[];
/* on a bridge or the slab where it begins */
const onDeck=(x,z)=>BRIDGES.some(b=>{const px=x-b.ax,pz=z-b.az,t=px*b.dx+pz*b.dz,q=Math.abs(px*b.dz-pz*b.dx);return t>-20&&t<b.len+20&&q<b.hw+6||b.quay&&t>b.len-QUAY[1]-3&&t<b.len+QUAY[0]+3&&q<QUAY[2]+3});
const roadAt=(x,z)=>{if(onDeck(x,z))return 0;const W=MW*4,i=Math.max(0,Math.min(MH*4-1,(z/8)|0))*W+Math.max(0,Math.min(W-1,(x/8)|0));return ROAD_D?ROAD_D[i]:1e3};
/* room for something of size r: open ground all around it, away from cliffs and rocks */
const roomAt=(x,z,r)=>{if(MESA&&mesaD(x,z)>-22-r)return false;for(const [a,b] of [[0,0],[-r,0],[r,0],[0,-r],[0,r]]){const i=ti(x+a,z+b);if(ter[i]||occ[i]||cry[i]>0)return false}return !inPlaza(x/T,z/T)};
function buildDetail(){
  scat=[];CRUSH.clear();srSeed(9203+MW);const M=curMap,S=scnMap(M),AR=MW*MH/4096,lite=GFX==='low'||TOUCH?.45:1,free=i=>!(ter[i]||cry[i]>0||occ[i]);
  /* grass, thicker in patches and near trees */
  {const by={},D=GMAPS[M.key]||GMAPS.valley,N=Math.round(11500*AR*S.grass[3]*lite);
   for(let n=0,t=0;n<N&&t<N*6;t++){const x=sr()*WW,z=sr()*WH,i=ti(x,z);if(!free(i)&&ter[i]!==3&&!(MESA&&mesaD(x,z)>9))continue;if(inPlaza(x/T,z/T)||roadAt(x,z)<25)continue;const a=NZN(x/1500,z/1500)*.6+NZN(x/430,z/430)*.4,b=NZN(x/170,z/170);if(sr()>.18+b*1.1-(a>D.mix[0]?.25:0))continue;n++;
     const s=.55+sr()*.72;plantAdd(by,'t_grass','v'+(1+((sr()*3)|0)),{m:scAt(x,cH(x,z)-.25,z,sr()*6.283,s,s*(.8+sr()*.5)),col:scStraw(.74,1.08)})}
   for(const [c] of plantPut(by,{tint:S.grass,grass:1})){noMirror.push(...c.meshes);scat.push(c)}}
  /* bushes, mostly at the edge of woods */
  {const by={},far=(x,y)=>BASES.every(b=>Math.hypot(x-b[0],y-b[1])>12);for(let n=0,k=0;n<5200*AR&&k<520*AR*lite*(M.dry?.5:1);n++){const tx=1+(sr()*(MW-2)|0),ty=1+(sr()*(MH-2)|0),i=ty*MW+tx;if(!free(i)||!far(tx,ty)||inPlaza(tx,ty))continue;let near=false;for(let b=-2;b<=2&&!near;b++)for(let a=-2;a<=2;a++){const j=(ty+b)*MW+tx+a;if(j>=0&&j<ter.length&&ter[j]===3){near=true;break}}if(!near&&sr()<.8)continue;
     const x=(tx+sr())*T,z=(ty+sr())*T;if(roadAt(x,z)<28)continue;k++;const s=.85+sr()*sr()*1.0;plantAdd(by,'t_'+S.t[0][0],sr()<.5?'v4':'v5',{m:scAt(x,cH(x,z)-.3,z,sr()*6.28,s),col:scTone(.8,1.1)})}
   /* hedges and overgrown gardens along the walls of the houses */
   for(const R of RUINS)if(R[1][0]==='n'&&!/gas|corner/.test(R[1]))for(let q=0;q<9*lite;q++){if(sr()<(M.dry?.7:.35))continue;const e=sr()*4|0,o=(sr()-.5)*52,w=26+sr()*5,[x,z]=plotAt(R,e<1?-w:e<2?w:o,e===2?-w:e<2?o:sr()<.5?-w:w);if(roadAt(x,z)<26)continue;const s=.42+sr()*.5;
     plantAdd(by,'t_'+S.t[0][0],sr()<.5?'v4':'v5',{m:scAt(x,cH(x,z)-.3,z,sr()*6.28,s),col:scTone(.8,1.1)})}
   for(const [c] of plantPut(by,{cast:true,tint:S.leaf}))scat.push(c)}
  /* loose stones: round rocks and cliffs, a few in the open */
  {const by={},put=(x,z,s)=>{const i=ti(x,z);if(x<2||z<2||x>WW-2||z>WH-2||occ[i]&&ter[i]!==6&&ter[i]!==1||cry[i]>0||roadAt(x,z)<20)return;const n='s'+(1+((sr()*3)|0));(by[n]||(by[n]=[])).push({m:scAt(x,cH(x,z)-.35*s,z,sr()*6.28,s,s*(.7+sr()*.6)),col:scTone(.8,1.12)})};
   for(let i=0;i<MW*MH;i++)if((ter[i]===1||ter[i]===6)&&sr()<lite)for(let k=0;k<2;k++)if(sr()<.62){const a=sr()*6.28,d=(.55+sr()*.95)*T;put((i%MW+.5)*T+Math.cos(a)*d,((i/MW|0)+.5)*T+Math.sin(a)*d,.35+sr()*sr()*1.35)}
   for(let k=0;k<620*AR*lite;k++)put(sr()*WW,sr()*WH,.22+sr()*.42);
   for(const [c] of stonePut('m_rocks',by,{}))noMirror.push(...c.meshes),scat.push(c)}
  /* barrels, crates and barriers left lying about, a few together */
  {const by={},far=(x,y)=>BASES.every(b=>Math.hypot(x-b[0],y-b[1])>13);for(let n=0;n<62*AR;n++){const tx=1+(sr()*(MW-2)|0),ty=1+(sr()*(MH-2)|0);if(!far(tx,ty))continue;const cx=(tx+.3+sr()*.4)*T,cz=(ty+.3+sr()*.4)*T,q=sr()<.45?1:2+(sr()*3|0),k0=srPick(SCN_SMALL),a0=sr()*6.28;
     for(let j=0;j<q;j++){const k=sr()<.6?k0:srPick(SCN_SMALL),a=a0+j*2.2+sr(),d=j?8+sr()*8:0,x=cx+Math.cos(a)*d,z=cz+Math.sin(a)*d;if(!roomAt(x,z,8)||roadAt(x,z)<24)continue;(by[k]||(by[k]=[])).push({m:scAt(x,hAt(x,z)-.2,z,k==='p_barrier'?a0+(sr()-.5)*.5:sr()*6.28,.62+sr()*.12)})}}
   for(const k in by){const L=artScatter(k,by[k]);scat.push(...L);crushAdd(L,by[k],k==='p_barrier'?6:3,0)}}}
/* ---- things a vehicle crushes when it drives over them: barrels, crates, barriers, fences and wrecked cars, listed by tile. Only for show ---- */
const CRUSH=new Map();
/* L: the batches made from this list, one for each part of the model; r: size; how: 0 breaks up, 1 is pressed flat, 2 falls over */
function crushAdd(L,list,r,how){if(L.length)list.forEach((it,i)=>{const e=it.m.elements,k=ti(e[12],e[14]);let a=CRUSH.get(k);if(!a)CRUSH.set(k,a=[]);a.push({x:e[12],y:e[13],z:e[14],r,how,L,i,m:it.m})})}
function crushAt(x,z,R){
  const tx=x/T|0,tz=z/T|0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){const Q=CRUSH.get((tz+b)*MW+tx+a);if(!Q)continue;
    for(let n=Q.length-1;n>=0;n--){const p=Q[n];if((p.x-x)**2+(p.z-z)**2>(R+p.r)**2)continue;Q.splice(n,1);const c=p.L[0].at(p.i);if(!c[0]&&!c[1])continue; /* a building took its place */
      const m=p.how===0?zeroM:p.how===1?p.m.clone().multiply(new THREE.Matrix4().makeScale(1.06,.34,1.06)):p.m.clone().multiply(new THREE.Matrix4().makeRotationX((vr()<.5?1:-1)*1.45));
      if(p.how===2)m.elements[13]+=.7;for(const q of p.L)q.set(p.i,m);
      if(fxOn()){fxDirt(p.x,p.y,p.z,4);if(p.how===2)fxSparks(p.x,p.y+3,p.z,3,40,[1,.75,.4]);else fxClods(p.x,p.y+2,p.z,p.how?4:7,42,p.how?[.10,.095,.09]:[.20,.15,.09])}}}}
/* ---- ruins on blocked tiles, wrecks in the open, lamps or poles along the roads, a ruined town around the map ---- */
/* what stands on the blocked tiles: [tile, model, x, z, turn, size]. A turn of 0 faces the camera (+z) */
let RUINS=[];
function ruinPlan(){
  srSeed(9907+MW+curMap.key.length*17);RUINS=[];const big=new Set(),H=[];
  /* the large buildings of the towns stand square on their tiles */
  for(const [x,y,w,h] of BLOCKS){const L=[];for(let b=0;b<h;b++)for(let a=0;a<w;a++)L.push((y+b)*MW+x+a);if(L.some(i=>ter[i]!==4))continue;
    L.forEach(i=>big.add(i));RUINS.push([L[0],w===h?'c_tower':srWeigh(SCN_BLOCK),(x+w/2)*T,(y+h/2)*T,(h>w?Math.PI/2:0)+(sr()<.5?Math.PI:0),.97+sr()*.05])}
  /* houses look onto the street: toward the nearest large building or road; no two alike side by side */
  for(const [x,y] of HOUSES){const L=[0,1,MW,MW+1].map(k=>y*MW+x+k);if(L.some(i=>ter[i]!==4))continue;L.forEach(i=>big.add(i));const cx=x+1,cy=y+1,W=scnHouses(curMap);
    let b=null,m=1e9;for(const q of BLOCKS){const dx=q[0]+q[2]/2-cx,dy=q[1]+q[3]/2-cy,d=Math.hypot(dx,dy);if(d<m){m=d;b=[dx,dy]}}
    let k;for(let t=0;t<8;t++){k=srWeigh(W);if(!H.some(q=>q[2]===k&&Math.hypot(q[0]-cx,q[1]-cy)<(t<5?9:4)))break}H.push([cx,cy,k]);
    const a=!b||sr()<.3?0:Math.abs(b[0])>Math.abs(b[1])?(b[0]>0?1:3):b[1]>0?0:2;RUINS.push([L[0],k,cx*T,cy*T,a*Math.PI/2+(sr()-.5)*.05,.97+sr()*.05])}
  /* single ruins: the same one is not seen twice close together, and never turned the same way */
  for(let i=0;i<MW*MH;i++)if(ter[i]===4&&!big.has(i)){const x=i%MW,y=i/MW|0;let k;for(let t=0;t<9;t++){k=srWeigh(SCN_RUIN);if(!RUINS.some(q=>q[1]===k&&Math.hypot(q[2]/T-x,q[3]/T-y)<(k==='p_remains'?17:10)))break}
    RUINS.push([i,k,(x+.5)*T,(y+.5)*T,sr()*6.283,(.92+sr()*.2)*(SCN_SIZE[k]||1)])}}
/* a point beside a house, in its own directions: u to its right, v out of its front door */
const plotAt=([,,x,z,a],u,v)=>[x+Math.cos(a)*u+Math.sin(a)*v,z-Math.sin(a)*u+Math.cos(a)*v];
function buildRuins(){
  srSeed(9971+MW);const by={},F=[],ok=(x,z)=>x>T&&z>T&&x<WW-T&&z<WH-T&&roomAt(x,z,3)&&roadAt(x,z)>30;
  for(const [i,k,x,z,a,s] of RUINS){const c=k[0]==='c';
    /* of the high-rise only the upper floors look out of the rubble: a whole one would hide too much of the battlefield */
    (by[k]||(by[k]=[])).push({m:scAt(x,lowG(x,z,c?40:12)-(k==='c_tower'?36:.3),z,a,s)});
    /* a yard with a chain-link fence along one or two sides, some of its panels missing */
    if(!/^p_.*(depot|tower|remains)/.test(k)||sr()<.35)continue;const w=25,q=28+sr()*8;let d=(sr()*4)|0;
    for(let c=sr()<.5?2:1;c>0;c--,d=(d+1)&3){const u=d*Math.PI/2,ux=Math.cos(u),uz=Math.sin(u);for(let j=-1.5;j<=1.5;j++){if(sr()<.22)continue;const X=x+ux*q-uz*j*w,Z=z+uz*q+ux*j*w;if(!ok(X,Z)||!ok(X-uz*12,Z+ux*12)||!ok(X+uz*12,Z-ux*12))continue;F.push({m:scAt(X,(hAt(X-uz*12,Z+ux*12)+hAt(X+uz*12,Z-ux*12))/2-.3,Z,-u-Math.PI/2+(sr()-.5)*.05,w/32,.72,w/32,(sr()-.5)*.16)})}}}
  for(const k in by)artScatter(k,by[k]);{const L=artScatter('p_fence',F);scat.push(...L);crushAdd(L,F,8,2)}}
function buildWrecks(){
  srSeed(10111+MW);const by={},add=(k,m)=>(by[k]||(by[k]=[])).push({m}),far=(x,y)=>BASES.every(b=>Math.hypot(x-b[0],y-b[1])>14),N=Math.round(16*MW*MH/4096),C=[];
  /* cars in the open, most of them beside a road */
  for(let n=0,t=0;n<N&&t<900;t++){let x=(2+sr()*(MW-4))*T,z=(2+sr()*(MH-4))*T,a=sr()*6.28;if(ROADS.length&&sr()<.6){const P=srPick(ROADS),j=1+(sr()*(P.length-1)|0),dx=P[j][0]-P[j-1][0],dz=P[j][1]-P[j-1][1],l=Math.hypot(dx,dz)||1,o=(sr()<.5?-1:1)*(16+sr()*26);x=P[j][0]-dz/l*o;z=P[j][1]+dx/l*o;a=-Math.atan2(dz,dx)+(sr()-.5)*.9}
    if(!roomAt(x,z,11)||!far(x/T,z/T)||C.some(q=>Math.hypot(q.x-x,q.z-z)<70))continue;n++;C.push({x,z,m:scAt(x,hAt(x,z)-.2,z,a,SCN_SIZE.p_wreck_cars)})}
  /* and in front of the houses */
  for(const R of RUINS){if(R[1][0]!=='n'||sr()<.45)continue;const [x,z]=plotAt(R,(sr()-.5)*44,42+sr()*10);if(roomAt(x,z,12)&&!cry[ti(x,z)]&&!C.some(q=>Math.hypot(q.x-x,q.z-z)<56))C.push({x,z,m:scAt(x,hAt(x,z)-.2,z,R[4]+(sr()-.5)*.8+(sr()<.3?1.4:0),SCN_SIZE.p_wreck_cars)})}
  {const L=artScatter('p_wreck_cars',C);scat.push(...L);crushAdd(L,C,9,1)}
  /* one side of every road, facing it */
  {const k=curMap.dry||curMap.ice?'p_pole':'p_lamp',seen=[];for(const P of ROADS){let nx=90;for(let i=1;i<P.length;i++){if(P[i][2]<nx)continue;nx+=k==='p_lamp'?118:124;const dx=P[i][0]-P[i-1][0],dz=P[i][1]-P[i-1][1],l=Math.hypot(dx,dz)||1,x=P[i][0]-dz/l*29,z=P[i][1]+dx/l*29,j=ti(x,z);
     if(x<T||z<T||x>WW-T||z>WH-T||ter[j]||cry[j]>0||inPlaza(x/T,z/T)||BASES.some(b=>Math.hypot(x/T-b[0],z/T-b[1])<8)||seen.some(q=>Math.hypot(q[0]-x,q[1]-z)<70)||ROADS.some(Q=>Q!==P&&Q.some((p,a)=>a%3===0&&Math.hypot(p[0]-x,p[1]-z)<27)))continue;
     seen.push([x,z]);if(k==='p_lamp'){const l=Math.hypot(dx,dz)||1;groundGlow(x+dz/l*9,z-dx/l*9,58,1)}add(k,scAt(x,hAt(x,z)-.3,z,Math.atan2(dx,dz)+0,SCN_SIZE[k],SCN_SIZE[k],SCN_SIZE[k],(sr()-.5)*.05,(sr()-.5)*.05))}}}
  for(const k in by)artScatter(k,by[k]);buildCity()}
function buildCity(){if(GFX==='low'||TOUCH)return;srSeed(11003+MW+curMap.key.length*13);const by={},P=[],N=Math.round((curMap.dry||curMap.ice?10:22)*MW/84);
  for(let k=0,t=0;k<N&&t<500;t++){const sd=(sr()*4)|0;if(sd===1&&sr()<.7)continue;const al=-120+sr()*(WW+240),d=95+sr()*sr()*330,[x,z]=sd===0?[al,-d]:sd===1?[al,WH+d]:sd===2?[-d,al]:[WW+d,al];if(P.some(q=>Math.hypot(q[0]-x,q[1]-z)<112))continue;let lo=1e9,hi=-1e9;for(let a=-1;a<=1;a+=.5)for(let b=-1;b<=1;b+=.5){const h=outH(x+a*46,z+b*38);lo=Math.min(lo,h);hi=Math.max(hi,h)}if(hi-lo>13)continue;
    P.push([x,z]);k++;const n=srWeigh(SCN_CITY);(by[n]||(by[n]=[])).push({m:scAt(x,hi-1.5,z,((sr()*4)|0)*Math.PI/2+(sr()-.5)*.2,1.05+sr()*.25)})}
  for(const k in by)artScatter(k,by[k],{})}
/* ---- the towns still smoulder: columns of smoke over some ruins and burnt-out vehicles, a few with open flames. Only for show.
   A column needs no memory: every puff follows from the clock, so it is there however long nobody has looked at it ---- */
let SMOULD=[];
/* model: [chance, to its right, to its front, height of the column, width, how dark, size of the flame] */
const SMK={c_tower:[1,18,14,190,54,.9,0],c_ruin:[1,4,0,175,52,.95,14],c_flats:[.5,2,4,150,42,.8,12],c_works:[.35,8,0,165,46,.85,0],n_shops:[.35,8,0,115,32,.65,0],n_house:[.35,-8,0,110,30,.65,9],p_remains:[.7,0,0,105,30,.45,7],p_wreck_tank:[2,-3,0,135,31,1,9.5],p_wreck_truck:[2,6,0,130,31,1,9.5]};
const smHash=(i,q)=>{let h=Math.imul(i,374761393)+Math.imul(q,668265263)|0;h=Math.imul(h^h>>>13,1274126177);h=Math.imul(h^h>>>16,2246822519);return((h^h>>>15)>>>0)/4294967296};
function smoulderPlan(){
  SMOULD=[];const n=Math.round((TOUCH||GFX==='low'?8:15)*MW*MH/12544),L=RUINS.filter(R=>SMK[R[1]]).map(R=>[smHash(R[0],3)/SMK[R[1]][0],R]).sort((a,b)=>a[0]-b[0]);
  for(const [,R] of L){const [i,k,x,z,a,s]=R,K=SMK[k];if(SMOULD.length>=n)break;
    if(BASES.some(b=>Math.hypot(x/T-b[0],z/T-b[1])<12)||SMOULD.some(q=>Math.hypot(q.x-x,q.z-z)<8*T))continue;const [X,Z]=plotAt([0,0,x,z,a],K[1]*s,K[2]*s);
    SMOULD.push({i,k,s,K,x:X,z:Z,y:null,g:lowG(x,z,k[0]==='c'?40:12)-(k==='c_tower'?36:.3),v:-1,o:smHash(i,5),L:6.5+smHash(i,6)*2.5})}}
/* the roof or the wreck below the column: the highest point of the model close to it */
function smoulderTop(q){const A=ART.m[q.k];if(!A)return false;let y=0;for(const r of [6,12,30]){for(const p of A.parts){const P=p.geo.attributes.position,H=p.geo.attributes.hgt;if(H)for(let j=0;j<P.count;j++)if(Math.hypot(P.getX(j)-q.K[1],P.getZ(j)-q.K[2])<r)y=Math.max(y,H.getX(j))}if(y>1)break}q.y=q.g+y*q.s*.92;return true}
function smoulder(){
  if(!SMOULD.length||state!=='play'||!fxOn())return;const N=GFX==='high'?12:GFX==='medium'?9:6,far=camDist*1.35+140;
  for(const q of SMOULD){if(Math.abs(q.x-cam.x)>far||Math.abs(q.z-cam.y)>far){q.v=-1;continue}
    /* on ground that was seen once but is out of sight now, the smoke is as dim as everything else there */
    const see=vis[ti(q.x,q.z)],to=see===2?1:see===1?.5:0;q.v=q.v<0?to:q.v+(to-q.v)*Math.min(1,fdt*4);if(q.v<.03||q.y===null&&!smoulderTop(q))continue;
    const [,,,Hc,w,dk,fl]=q.K,m=.35+.65*q.v,t=fxClock/q.L+q.o*9;
    for(let i=0;i<N;i++){const c=t+i/N,g=Math.floor(c),u=c-g,h=smHash(g*37+i,q.i),h2=smHash(g*37+i,q.i+7),d=w*(.24+1.02*Math.pow(u,.8))*(.8+.45*h2),b=(.085+.30*u*u+(1-dk)*.24)*m;
      fxNow.push({k:FK.smoke,x:q.x+Hc*(.42*Math.pow(u,1.6)+.05*Math.sin(t*1.7+u*5))+(h-.5)*w*.35,y:q.y+Hc*u*(1.3-.3*u),z:q.z-Hc*.14*Math.pow(u,1.5)+(h2-.5)*w*.35,s0:d,s1:d,fr:3+17*u,f0:0,f1:0,fp:1,age:.5,life:1,r:(h-.5)*1.4+u*(h2-.5)*1.2,st:h2<.5?-1:1,c:[b,b*.98,b*.95],a:Math.min(1,dk*1.35*Math.min(1,u*9)*Math.pow(1-u,1.05))*Math.min(1,q.v*1.6),in:0,out:1,t:FIRE,h:0,amb:1})}
    if(fl&&q.v>.8){fxBurn(q.x,q.y-1.5,q.z+1,fl,q.i,1);fxBurn(q.x+fl*.55,q.y-2,q.z,fl*.6,q.i+1,1);fxFireLight(q.x,q.y+fl,q.z,T*2.4,.42,q.i);if(vr()<fdt*.9)fxEmbers(q.x,q.y+fl*.6,q.z,fl*.55,1)}}}
/* ---- marks on the ground: craters, burnt patches, tank tracks, cracks, rubble (sheet of 3x3 pictures, tex/ground/decals) ---- */
const DCL={c:null,n:null,p:null,r:0,bad:false},DC={crater:0,craters:1,burn:2,track:3,turn:4,crack:5,rubble:6,oil:7,earth:8};
function decalLoad(){const R=TOUCH||GFX==='low'?512:1024,f='../tex/ground/decals_c.webp';if(DCL.p&&DCL.r>=R)return DCL.p;DCL.r=R;
  return DCL.p=Promise.all([DCL.c?artFill(DCL.c,f,R<1024):artTex(f,R<1024),G2()?gPixels('decals_h',R):null]).then(([c,h])=>{c.anisotropy=ANISO;DCL.c=c;
    if(h){const o=new Uint8Array(R*R*2);gSlope(h,R,12.24,o,0,null,0);const t=new THREE.DataTexture(o,R,R,THREE.RGFormat);t.internalFormat='RG8';t.unpackAlignment=1;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=ANISO;t.needsUpdate=true;DCL.n=t}}).catch(e=>{DCL.bad=!DCL.c;console.warn('ground marks',e)})}
function decalMat(){
  const m=new THREE.MeshStandardMaterial({map:DCL.c,vertexColors:true,transparent:true,depthWrite:false,roughness:.95,metalness:0,envMapIntensity:.1,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-6});
  m.onBeforeCompile=sh=>{cfCompile(sh);sh.uniforms.uDN={value:DCL.n};sh.vertexShader='attribute vec3 dr;varying vec3 vDr;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vDr=dr;');
    sh.fragmentShader='uniform sampler2D uDN;varying vec3 vDr;\n'+sh.fragmentShader.replace('#include <alphamap_fragment>','#include <alphamap_fragment>\n diffuseColor.a*=vDr.z;if(diffuseColor.a<.01)discard;diffuseColor.rgb*=1.-uCfWet*.35;');
    if(DCL.n)sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_maps>','{vec2 n=(texture2D(uDN,vUv).rg*2.-1.)*'+G_SL.toFixed(1)+'*min(1.,vDr.z*1.2);normal=normalize(normal+(viewMatrix*vec4(n.x*vDr.x-n.y*vDr.y,0.,n.x*vDr.y+n.y*vDr.x,0.)).xyz);}')};
  m.customProgramCacheKey=()=>'decal'+(DCL.n?1:0);return m}
/* L: [picture, x, z, size, turn, strength, r, g, b]; all of them become one mesh draped over the ground */
function decalMesh(L){
  const pos=[],uv=[],col=[],dr=[],ix=[];for(const [k,x,z,s,a,o,r,g,b] of L){const n=Math.max(3,Math.ceil(s/9)),c=Math.cos(a),q=Math.sin(a),b0=pos.length/3,u0=(k%3)/3,v0=((k/3)|0)/3;
    for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const u=i/n-.5,v=j/n-.5,X=x+(u*c-v*q)*s,Z=z+(u*q+v*c)*s;pos.push(X,mH(X,Z)+.22,Z);uv.push(u0+(i/n*.984+.008)/3,v0+(j/n*.984+.008)/3);col.push(r,g,b);dr.push(c,q,o)}
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const p=b0+j*(n+1)+i;ix.push(p,p+n+1,p+1,p+1,p+n+1,p+n+2)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setAttribute('dr',new THREE.Float32BufferAttribute(dr,3));g.setIndex(ix);g.computeVertexNormals();
  const m=new THREE.Mesh(g,decalMat());m.receiveShadow=true;m.renderOrder=1;return m}
function buildDecals(){
  if(!DCL.c)return;srSeed(12007+MW*7+curMap.key.length*101);const M=curMap,AR=MW*MH/4096,t=(GMAPS[M.key]||GMAPS.valley),dt=t.c[0]==='dirt'?t.c:t.b[0]==='dirt'?t.b:t.a[0]==='dirt'?t.a:M.ice?[0,.9,1,1.15]:[0,1.12,1.02,.84],E=[dt[1]*G_DIM*1.05,dt[2]*G_DIM*1.05,dt[3]*G_DIM*1.05],K=[G_DIM,G_DIM,G_DIM],G=[[],[],[],[]];
  const open=(x,z,r)=>{for(const [a,b] of [[0,0],[-1,-1],[1,-1],[-1,1],[1,1],[0,1],[0,-1],[1,0],[-1,0]]){const X=x+a*r,Z=z+b*r;if(X<T||Z<T||X>WW-T||Z>WH-T)return false;const i=ti(X,Z);if(ter[i]||cry[i]>0||inPlaza(X/T,Z/T))return false}return Math.abs(mH(x+r,z)-mH(x-r,z))+Math.abs(mH(x,z+r)-mH(x,z-r))<r*.5};
  const put=(k,x,z,s,a,o,c)=>G[(x>WW/2?1:0)+(z>WH/2?2:0)].push([k,x,z,s,a,o,...(c||E)]),some=(k,n,s0,s1,o0,o1,c,road)=>{for(let i=0,q=0;i<n*AR&&q<n*AR*12;q++){const x=sr()*WW,z=sr()*WH,s=s0+sr()*(s1-s0);if(!open(x,z,s*.36)||(!road&&roadAt(x,z)<34))continue;i++;put(k,x,z,s,sr()*6.28,o0+sr()*(o1-o0),c)}};
  some(DC.earth,30,36,100,.55,.9);some(DC.crack,16,34,66,.5,.9);some(DC.crater,8,30,58,.9,1,null,1);some(DC.craters,11,34,56,.85,1,null,1);some(DC.burn,14,32,70,.55,.9,K,1);
  /* tank tracks: a few vehicles that crossed the field, each a chain of straight and turning pieces */
  for(let n=0,q=0;n<18*AR&&q<400;q++){let x=sr()*WW,z=sr()*WH,a=sr()*6.28;const o=.45+sr()*.4;let k=0;for(;k<18;k++){if(!open(x,z,16))break;put(DC.track,x,z,43,a,o*Math.min(1,(k+1)/2));a+=(sr()-.5)*.24;x-=Math.sin(a)*30;z+=Math.cos(a)*30}if(k>2)n++}
  const RC=M.dry?[G_DIM*1.1,G_DIM,G_DIM*.84]:K;
  for(const [,k,x,z,a] of RUINS){
    /* rubble and burnt ground along the walls of a large building */
    if(k[0]==='c'){const c=Math.cos(a),s=Math.sin(a);for(const [u,v] of [[-36,-30],[4,-36],[40,-24],[42,24],[0,36],[-40,28]]){if(sr()<.25)continue;const X=x+u*c+v*s,Z=z-u*s+v*c;put(sr()<.7?DC.rubble:DC.burn,X,Z,46+sr()*30,sr()*6.28,.6+sr()*.3,RC)}continue}
    if(k[0]==='n'){for(const [u,v] of [[-34,20],[30,34],[34,-22],[-20,40]]){if(sr()<.4)continue;const [X,Z]=plotAt([0,0,x,z,a],u,v);put(sr()<.55?DC.rubble:sr()<.5?DC.burn:DC.crack,X,Z,34+sr()*24,sr()*6.28,.45+sr()*.35,RC)}continue}
    const w=/remains/.test(k)?[DC.rubble,52,20,.85]:/wreck/.test(k)?[DC.burn,44,16,.9]:/traps|pillbox/.test(k)?[DC.earth,46,16,.85]:[DC.rubble,40,12,.55];put(w[0],x+(sr()-.5)*8,z+(sr()-.5)*8,w[1]+sr()*w[2],sr()*6.28,w[3],w[0]===DC.earth?null:RC)}
  for(let i=0,q=0;i<6*AR&&q<200;q++){const P=srPick(ROADS),p=srPick(P);if(!p||!open(p[0],p[1],14))continue;i++;put(DC.oil,p[0]+(sr()-.5)*20,p[1]+(sr()-.5)*20,30+sr()*24,sr()*6.28,.35+sr()*.35,K)}
  for(const L of G)if(L.length)world.add(decalMesh(L))}
