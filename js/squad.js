'use strict';
/* ---------- infantry squads ----------
   For the game an infantry unit is one point with health. On screen it is a squad, as in Kane's Wrath: UDEF.n soldiers who keep
   loose formation around that point, each with his own step, aim and shots, and who fall one by one as the unit loses health.
   All soldiers of one model and colour are drawn in one go: the graphics card bends their joints (hip, knee, gun) by the angles in
   iA and iB. Everything here is for show only: it reads the simulation and never changes it. Chance comes from vr(). */
const SQ_SLOTS={1:[[0,0]],2:[[1.2,-3],[-1.4,3]],3:[[3,.3],[-2.6,-4.4],[-2.3,4.5]],4:[[3.4,-3.4],[3,3.7],[-3.6,-3.9],[-3.2,3.2]],
  6:[[3.7,-6.2],[4.2,.3],[3.5,6.3],[-3.5,-5.7],[-3,.6],[-3.8,6.1]]};
const SQ={by:new Map(),fallen:[],lo:false};
const sqAlive=e=>{const n=UDEF[e.type].n||1;return Math.max(1,Math.min(n,Math.ceil(n*e.hp/e.mhp-1e-6)))};
/* ---- the shader: rigid parts turned about their joints. bn: 0 body, 1 left thigh, 2 left shin, 3 right thigh, 4 right shin, 5 arms with the gun ---- */
const SQ_PARS=`attribute float bn;attribute vec4 iA,iB;uniform vec3 uBn[6];
vec3 sqZ(vec3 p,float a){float s=sin(a),c=cos(a);return vec3(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
/* w = 1: a point, w = 0: a direction */
vec3 sqPose(vec3 p,float w){
 if(bn<.5)return p;
 if(bn>4.5){vec3 o=uBn[5]*w;p=sqZ(p-o,iB.y);float s=sin(iB.x),c=cos(iB.x);return vec3(c*p.x+s*p.z,p.y,c*p.z-s*p.x)+o-vec3(iB.z,0.,0.)*w;}
 bool r=bn>2.5;vec3 h=(r?uBn[3]:uBn[1])*w,k=(r?uBn[4]:uBn[2])*w;if(bn>3.5||(bn>1.5&&!r))p=sqZ(p-k,r?iA.w:iA.y)+k;return sqZ(p-h,r?iA.z:iA.x)+h;}
`;
const sqVS=(s,n)=>SQ_PARS+(n?'varying float vDk;\n':'')+s.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n objectNormal=sqPose(objectNormal,0.);').replace('#include <begin_vertex>','#include <begin_vertex>\n transformed=sqPose(transformed,1.);'+(n?'vDk=iB.w;':''));
function sqMats(key,s){const A=ART.m[key],B=ART.sq||(ART.sq={}),k=key+'|'+s;if(B[k])return B[k];const bn={value:A.rig.at};
  const m=artMat(key,s,{sq:1}),d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});
  d.onBeforeCompile=sh=>{sh.uniforms.uBn=bn;sh.vertexShader=sqVS(sh.vertexShader,0)};d.customProgramCacheKey=()=>'squadZ';return B[k]={m,d}}
/* the drawing batch of one model and colour; it grows when needed */
function sqBatch(key,s){
  const k=key+'|'+s+(SQ.lo?'|lo':'');let b=SQ.by.get(k);if(b&&b.n<b.cap)return b;
  const A=ART.m[key],src=SQ.lo&&A.rig.lo||A.rig.geo,cap=b?b.cap*2:48,g=new THREE.BufferGeometry(),M=sqMats(key,s),old=b;
  for(const n of ['position','normal','uv','hgt'])g.setAttribute(n,src.attributes[n]);g.setAttribute('bn',src.userData.bn);g.setIndex(src.index);g.boundingSphere=src.boundingSphere;
  const iA=new THREE.InstancedBufferAttribute(new Float32Array(cap*4),4),iB=new THREE.InstancedBufferAttribute(new Float32Array(cap*4),4);iA.setUsage(THREE.DynamicDrawUsage);iB.setUsage(THREE.DynamicDrawUsage);g.setAttribute('iA',iA);g.setAttribute('iB',iB);
  const im=new THREE.InstancedMesh(g,M.m,cap);im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);im.customDepthMaterial=M.d;im.castShadow=im.receiveShadow=true;im.frustumCulled=false;im.matrixAutoUpdate=false;
  b={im,cap,n:0,A:iA.array,B:iB.array,M:im.instanceMatrix.array,iA,iB};
  if(old){b.n=old.n;b.A.set(old.A);b.B.set(old.B);b.M.set(old.M);sqDrop(old)}
  scene.add(im);SQ.by.set(k,b);return b}
/* the shared parts of the geometry stay: only what belongs to this batch is freed */
function sqDrop(b){scene.remove(b.im);const g=b.im.geometry;for(const n of ['position','normal','uv','hgt','bn'])g.deleteAttribute(n);g.setIndex(null);g.dispose();b.im.dispose()}
/* one soldier: place, heading a, fall (radians he has tipped over), pose q = thigh, shin, thigh, shin, arms turn, arms tilt, recoil, darkness */
function sqPut(key,s,x,y,z,a,fall,sz,q){const b=sqBatch(key,s),i=b.n++,o=i*16,M=b.M,c=Math.cos(a)*sz,n=Math.sin(a)*sz,u=Math.cos(fall),v=Math.sin(fall);
  M[o]=c*u;M[o+1]=v*sz;M[o+2]=n*u;M[o+3]=0;M[o+4]=-c*v;M[o+5]=u*sz;M[o+6]=-n*v;M[o+7]=0;M[o+8]=-n;M[o+9]=0;M[o+10]=c;M[o+11]=0;M[o+12]=x;M[o+13]=y;M[o+14]=z;M[o+15]=1;
  b.A.set(q.subarray(0,4),i*4);b.B.set(q.subarray(4,8),i*4)}
/* before and after all squads of a frame */
function sqBegin(){SQ.lo=TOUCH||GFX==='low'||pxUnit()<(GFX==='high'?3.6:4.6);for(const b of SQ.by.values())b.n=0}
function sqEnd(){for(const b of SQ.by.values()){b.im.count=b.n;b.im.visible=b.n>0;if(!b.n)continue;for(const [t,k] of [[b.im.instanceMatrix,16],[b.iA,4],[b.iB,4]]){t.updateRange.offset=0;t.updateRange.count=b.n*k;t.needsUpdate=true}}}
/* everything from the last match is gone */
function sqClear(){SQ.fallen.length=0;for(const b of SQ.by.values())sqDrop(b);SQ.by.clear()}
/* ---- one squad ---- */
const _sq=new Float32Array(8),_sm={x:0,y:0,z:0};
function sqWalk(q,ph,m,id,now){const s=Math.sin(ph),c=Math.cos(ph);q[0]=s*.66*m+.03;q[2]=-s*.66*m+.03;q[1]=-(.10+1.05*Math.max(0,c))*m-.03;q[3]=-(.10+1.05*Math.max(0,-c))*m-.03;
  q[4]=s*.07*m;q[5]=-.10*m+Math.sin(now*1.4+id)*.016*(1-m);q[6]=0;q[7]=0}
const sqModel=u=>{const f=skinOf(u.side),key=artKey(u.type,f);return key&&ART.m[key].rig?{g:new THREE.Group(),e:u,sq:true,key,col:f&15,men:[],top:UTOP[u.type],fa:u.ang,mf:0}:null};
const sqSlots=e=>SQ_SLOTS[UDEF[e.type].n]||SQ_SLOTS[1];
/* where a soldier belongs: in a file behind the first one while they leave the Barracks, otherwise in loose formation */
function sqGoal(r,e,k,o){const L=sqSlots(e),file=e.exitT>1.9,p=L[k%L.length],fx=file?-5.4*k:p[0],fz=file?(k&1?1.1:-1.1):p[1],a=file?e.ang:r.fa,c=Math.cos(a),s=Math.sin(a);o.x=e.x+c*fx-s*fz;o.z=e.y+s*fx+c*fz;return o}
function sqNew(r,e,k){const g=sqGoal(r,e,k,_sm);return {k,x:g.x,z:g.z,a:e.ang,ph:vr()*6.28,m:0,rc:0,ft:-1,sd:vr()*6.28}}
/* the squad has turned: everybody takes the place nearest to him, so nobody has to run through the others */
function sqSort(r,e){const free=r.men.map(m=>m.k).sort((a,b)=>a-b),S=free.map(k=>{const g=sqGoal(r,e,k,_sm);return {k,x:g.x,z:g.z}});
  for(const m of r.men.slice().sort((a,b)=>Math.hypot(b.x-e.x,b.z-e.y)-Math.hypot(a.x-e.x,a.z-e.y))){let bi=0,bd=1e9;S.forEach((q,i)=>{const d=(q.x-m.x)**2+(q.z-m.z)**2;if(d<bd){bd=d;bi=i}});m.k=S[bi].k;S.splice(bi,1)}}
function sqFall(r,m,hard){const c=Math.cos(m.a),s=Math.sin(m.a),back=vr()<.55,v=hard?26+vr()*34:4+vr()*6,b=vrA();
  if(SQ.fallen.length>160)SQ.fallen.shift();
  SQ.fallen.push({key:r.key,col:r.col,sz:UDEF[r.e.type].sz,x:m.x,y:gH(m.x,m.z),z:m.z,a:m.a+(vr()-.5)*.9,t:0,dir:back?1:-1,vy:hard?38+vr()*30:0,vx:hard?Math.cos(b)*v:-c*v*(back?1:-1)*.5,vz:hard?Math.sin(b)*v:-s*v*(back?1:-1)*.5,h:0,b:.15+vr()*.6,g:(vr()-.4)*.8})}
/* which weapons throw soldiers off their feet */
const SQ_BLAST={rocket:1,grenade:1,cannon:1,tcannon:1,shell:1,bomb:1};
function sqSync(r,e,now){
  const ud=UDEF[e.type],n=sqAlive(e),M=r.men,mv=r.px===undefined?0:Math.hypot(e.x-r.px,e.y-r.py);r.px=e.x;r.py=e.y;
  r.g.position.set(e.x,gH(e.x,e.y),e.y);
  if(r.c0!==undefined&&e.cool>r.c0+.05)r.shot=1;r.c0=e.cool;
  /* out of the picture: nobody sees how they walk. They are put in their places when it comes back */
  _v3.set(e.x,r.g.position.y,e.y);let see=true;for(let k=0;k<4;k++)if(cuF.planes[k].distanceToPoint(_v3)<-70){see=false;break}
  if(!see){M.length=0;r.shot=0;return}
  const first=!M.length;while(M.length<n){const k=[0,1,2,3,4,5].find(k=>!M.some(m=>m.k===k));if(first)r.fa=e.ang;M.push(sqNew(r,e,k))}
  while(M.length>n){const m=M.splice((vr()*M.length)|0,1)[0];sqFall(r,m,SQ_BLAST[e.hw])}
  const spd=fdt>0?mv/fdt:0,going=spd>6;
  /* the formation turns with the march; standing squads only turn their heads and guns */
  if(going||e.exitT>1.9){const d=angd(r.fa,e.ang);if(Math.abs(d)>.7&&!(e.exitT>1.9)){r.fa=e.ang;sqSort(r,e)}else r.fa=turn(r.fa,e.ang,fdt*4)}
  const k0=Math.min(1,fdt*9),ex=e.exitT>0&&e.exitB&&!e.exitB.dead?e.exitB:null,own=tileFree(e.x,e.y);
  for(const m of M){
    const g=sqGoal(r,e,m.k,_sm);let gx=g.x,gz=g.z;
    /* nobody stands inside a wall or in the water */
    if(own&&!ex&&!tileFree(gx,gz)){gx=e.x+(gx-e.x)*.35;gz=e.y+(gz-e.y)*.35}
    const dx=gx-m.x,dz=gz-m.z,d=Math.hypot(dx,dz);let st=0;
    if(d>70){m.x=gx;m.z=gz}
    else if(d>.05&&fdt>0){const v=going?Math.max(spd*.6,Math.min(ud.speed*1.5,spd+(d-1.2)*5)):Math.min(ud.speed*.9,8+d*5);
      if(going||d>1.1||m.m>.15){st=Math.min(d,v*fdt);m.x+=dx/d*st;m.z+=dz/d*st}}
    const sp=fdt>0?st/fdt:0;m.m+=(Math.min(1,sp/(ud.speed*.62))-m.m)*k0;if(sp<1&&m.m<.02)m.m=0;m.ph+=st*.40;
    const want=sp>5&&d>.3?Math.atan2(dz,dx):e.tang+Math.sin(now*.35+m.sd)*(e.atk||e.cand?.05:.35);m.a=turn(m.a,going&&sp>5?e.ang+angd(e.ang,want)*.4:want,fdt*(sp>5?11:7));
    let y=gH(m.x,m.z);if(ex){const lz=refLz(ex,m.x,m.z),ed=BDEF[ex.type].h*T/2;y=Math.max(y,footY(ex)+.5*Math.max(0,Math.min(1,(ed+5-lz)/6)))}
    m.y=y;
    /* shots: when the unit fires, everybody does, one after the other */
    if(r.shot)m.ft=m===M[0]||!SQ_AUTO[ud.wt]?0:vr()*Math.min(.6,ud.rof*.8);
    if(m.ft>=0&&(m.ft-=fdt)<0){m.ft=-1;m.rc=1;sqShoot(r,e,m,ud)}
    m.rc=Math.max(0,m.rc-fdt*(SQ_AUTO[ud.wt]?9:4));
    sqWalk(_sq,m.ph,m.m,m.sd,now);_sq[6]=m.rc*1.4;
    sqPut(r.key,r.col,m.x,y+Math.abs(Math.sin(m.ph))*.36*m.m,m.z,m.a,0,ud.sz,_sq);
    aoAdd(m.x,y+.4,m.z,5.6,5.6,0)}
  r.shot=0}
const tileFree=(x,z)=>{const t=ter[ti(x,z)];return !occ[ti(x,z)]||t===3},SQ_AUTO={bullet:1,snipe:1};
/* the end of a soldier's weapon in the world */
function sqMuzzle(e,m){const st=Math.max(0,facOf(e.side)),Q=MUZ[e.type]||[10,10,1],z=UDEF[e.type].sz,f=pick3(Q[0],st)*z,sd=pick3(Q[2],st)*z,c=Math.cos(m.a),s=Math.sin(m.a);return {x:m.x+c*f-s*sd,y:(m.y||0)+pick3(Q[1],st)*z,z:m.z+s*f+c*sd}}
/* flash, and for guns a tracer of his own (the first soldier's is the shot of the simulation). Only the first of a sniper team shoots */
function sqShoot(r,e,m,ud){const lead=m===r.men[0],wt=ud.wt;if(state!=='play'||!fxOn()||!ud.dmg||wt==='snipe'&&!lead||vis[ti(e.x,e.y)]!==2)return;
  const p=sqMuzzle(e,m),dir={x:Math.cos(m.a),y:0,z:Math.sin(m.a)},las=facOf(e.side)===2,col=las?fxCol(COLORS[sides[e.side].col].ge):null;
  if(las){fxAdd({k:4,x:p.x,y:p.y,z:p.z,s0:3.6,s1:1.6,life:.12,t:col,h:1.8,in:0,out:0});if(lead)fxLight(p.x,p.y,p.z,20,col,.8,.12)}
  else if(wt==='bullet'||wt==='snipe'){const L=wt==='snipe'?6.5:4;fxAdd({k:8,x:p.x+dir.x*L*.9,y:p.y,z:p.z+dir.z*L*.9,s0:L,s1:L*1.1,life:.05,dir,h:1.4,in:0,out:.35,t:FIREW});if(vr()<.3)fxLight(p.x,p.y,p.z,20,[1,.62,.28],.7,.07)}
  else{fxAdd({k:4,x:p.x,y:p.y,z:p.z,s0:4,s1:2.4,life:.08,t:[1,.7,.35],h:1,in:0,out:0});fxSmoke(p.x-dir.x*(wt==='rocket'?7:0),p.y,p.z-dir.z*(wt==='rocket'?7:0),1.7,.8,.6,.45,{vx:-dir.x*(wt==='rocket'?22:-10),vz:-dir.z*(wt==='rocket'?22:-10),vy:3,d:2.6,s1:6.5})}
  const t=e.atk||e.cand;if(!lead&&wt==='bullet'&&t&&!t.dead){const wd=t.k==='b'?t.w*8:UDEF[t.type].armor==='inf'?9:5,tx=t.x+vr1()*wd,tz=t.y+vr1()*wd,ty=gH(t.x,t.y)+aimH(t)*(.6+vr()*.7),D=Math.hypot(tx-p.x,ty-p.y,tz-p.z)||1,v=las?1300:900,q=v/D,life=Math.max(.03,(D-8)/v);
    fxAdd({k:5,x:p.x,y:p.y,z:p.z,vx:(tx-p.x)*q,vy:(ty-p.y)*q,vz:(tz-p.z)*q,s0:las?.62:.42,s1:las?.62:.42,len:.0075,life,t:las?col:[1,.78,.42],h:las?3:2.6,in:0,out:1});
    if(vr()<.6)fxAdd(t.k==='b'||UDEF[t.type].armor!=='inf'?{k:5,x:tx,y:ty,z:tz,vx:-dir.x*20+vr1()*30,vy:30+vr()*30,vz:-dir.z*20+vr1()*30,g:190,age:-life,s0:.5,s1:.3,len:.05,life:.25,t:FIRE,h:3,in:0,out:.4}:{k:1,x:tx,y:gH(tx,tz)+1.2,z:tz,s0:2.4,s1:3,age:-life,life:.6,f0:2,f1:35,fp:.85,c:dirtC(.92),a:.9,in:0,out:.5,h:0})}}
/* the unit is lost: all who are left fall together */
function sqDeath(r){const h=SQ_BLAST[r.e.hw];for(const m of r.men)sqFall(r,m,h);r.men.length=0}
/* the fallen lie where they fell for a while, then the ground takes them back */
function sqFallen(dt){
  for(let i=SQ.fallen.length-1;i>=0;i--){const d=SQ.fallen[i];d.t+=dt;if(d.t>11){SQ.fallen.splice(i,1);continue}if(vis[ti(d.x,d.z)]!==2)continue;
    if(d.t<1.2){const k=Math.exp(-3*dt);d.x+=d.vx*dt;d.z+=d.vz*dt;if(d.h<=0&&d.vy<=0){d.vx*=k;d.vz*=k;d.h=0}else{d.vy-=190*dt;d.h=Math.max(0,d.h+d.vy*dt)}d.y=gH(d.x,d.z)}
    const f=Math.min(1,d.t/.36),s=f*f*(3-2*f),q=_sq;q[0]=.55*s*d.b*2;q[1]=-.9*s;q[2]=-.25*s;q[3]=-.5*s*d.b*2;q[4]=d.g*s;q[5]=(d.dir>0?.7:-.5)*s;q[6]=0;q[7]=.35*s;
    sqPut(d.key,d.col,d.x,d.y+d.h+s*1.15-Math.max(0,d.t-8.5)*1.6,d.z,d.a,d.dir*s*1.5,d.sz,q)}}
