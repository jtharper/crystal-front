'use strict';
/* ---------- buildings going up ----------
   In the game a building stands from the moment it is placed. On screen it is put together first, which takes about three seconds:
   a steel frame climbs up, then wall and roof panels are set into it one by one from the ground, each with a hot weld along its
   edges. Helix buildings grow out of a web of light instead. A building that is sold comes apart the same way, backwards.
   Everything here is for show only: it reads the simulation and never changes it. Chance comes from vr(). */
const CON={free:[],on:new Set()};
/* how long it takes (seconds): defenses are small and go up faster */
const conDur=e=>e.w*e.h<2?2:e.w*e.h>6?3.8:3.1;
/* the state of one point of the model. uCon: x = progress 0..1, y = height of the model, z = 1 for Helix, w = moves the pattern.
   conAt gives x = how far below the edge of the finished part (negative: not there yet), y = 1 where something shows all the same:
   a steel beam or a thread of light, z = distance to the edge of the panel (Helix: how close to the middle of the thread) */
const CON_PARS=`uniform vec4 uCon;
vec3 conAt(vec3 q){
 vec3 an=abs(normalize(cross(dFdx(q),dFdy(q))));float p=uCon.x,top=uCon.y;
 if(uCon.z>.5){
  float v=texture2D(uNz,(q.xz+q.yy*vec2(.6,.35))/52.+uCon.w).r*.62+texture2D(uNz,(q.zy+q.xx*.4)/17.).g*.38,e=(p*1.9-.10-q.y/top*.70-v*.85)*top;
  float web=max(texture2D(uNz,(an.y>.6?q.xz:an.x>an.z?q.zy:q.xy)/58.+uCon.w).b,texture2D(uNz,(an.y>.6?q.zx:an.x>an.z?q.yz:q.yx)/31.+.4).b*.8);
  return vec3(e,step(.70-p*.10,web)*step(q.y/top*.8+v*.4,p*3.2-.05),web);}
 vec3 c=vec3(10.,8.,10.),i=floor(q/c+.001),g=abs(fract(q/c+.5)-.5)*c;
 float r=fract(sin(dot(i,vec3(12.99,78.23,37.72))+uCon.w)*43758.5),b=9.;
 if(an.x<.8)b=min(b,g.x);if(an.z<.8)b=min(b,g.z);if(an.y<.8)b=min(b,g.y);
 float e=top*(-.25+1.50*smoothstep(.20,1.,p))-((i.y+.5)*c.y+(r-.5)*top*.42),f=step(b,.62);
 /* braces across every other bay */
 if(an.y<.6&&r>.45){float s=fract((an.x>an.z?q.z:q.x)/c.x),t=fract(q.y/c.y);f=max(f,step(abs(s-(r>.72?t:1.-t)),.075));}
 return vec3(e,f*step(q.y+r*top*.22,top*1.25*smoothstep(0.,.36,p)),b);}
`;
/* in the surface shader of the models: what is not there yet is cut away, beams and fresh panels are bare metal */
const CON_MAP=`
 vec3 cn=conAt(vObj);if(cn.x<0.&&cn.y<.5)discard;float cnG=0.;vec3 cnC=vec3(1.,.42,.10);
 if(uCon.z>.5){float k=clamp(cn.x/(uCon.y*.30),0.,1.),w=smoothstep(.72,1.,cn.z);cnG=cn.x<0.?.35+1.5*w:pow(1.-k,3.)*(.45+1.3*smoothstep(.45,1.,cn.z));cnC=mix(uGlow,vec3(.85,1.,.95),cn.x<0.?.55*w*w:.25*cnG);aB*=cn.x<0.?.12:.25+.75*k;}
 else if(cn.x<0.){aB=vec3(.235,.205,.17)*(.55+.9*texture2D(uNz,vObj.xz/9.+vObj.yy*.13).g);aMt=.55;aRg=.55;cnG=.0;}
 else{float k=smoothstep(uCon.y*.10,uCon.y*.42,cn.x);aB=mix(vec3(.27,.26,.24)*(.7+.6*texture2D(uNz,vObj.xz/14.+vObj.yy*.11).r),aB,k);aRg=mix(.6,aRg,k);aMt=mix(.35,aMt,k);
  cnG=(1.-smoothstep(0.,uCon.y*.20,cn.x))*(1.-smoothstep(.2,1.3,cn.z))*1.7;}
 diffuseColor.rgb*=aB;`;
/* a pair of materials for one building under construction: surface and shadow. They are used again for the next building, so
   their shaders are compiled once, while the match loads (diag.js) */
function conMake(A){
  const U={tE:{value:A.e},uTeam:{value:new THREE.Color()},uGlow:{value:new THREE.Color()},uPow:{value:0},uDmg:{value:0},uSnow:{value:0},uCon:{value:new THREE.Vector4(0,40,0,0)}};
  const m=new THREE.MeshStandardMaterial({map:A.c,normalMap:A.n,roughness:1,metalness:.12,side:THREE.DoubleSide});
  m.onBeforeCompile=artCompile(U,false,true);m.customProgramCacheKey=()=>'artcon';m.userData.con=true;
  const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});d.extensions={derivatives:true};
  d.onBeforeCompile=sh=>{sh.uniforms.uCon=U.uCon;sh.uniforms.uNz=CFX.uNz;
    sh.vertexShader='attribute float hgt;\nvarying vec3 vObj;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vObj=vec3(position.x,hgt,position.z);');
    sh.fragmentShader='varying vec3 vObj;\nuniform sampler2D uNz;\n'+CON_PARS+sh.fragmentShader.replace('void main() {','void main() {\n {vec3 cn=conAt(vObj);if(cn.x<0.&&cn.y<.5)discard;}')};
  d.customProgramCacheKey=()=>'conZ';return {m,d,U}}
/* the height of a model */
const conTop=A=>A.top||(A.top=Math.max(8,...A.parts.map(p=>p.at.y+p.geo.boundingBox.max.y)));
/* model record r of building e switches to the materials for building work */
function conOn(r,e){
  const key=r.g.userData.art,A=ART.m[key];if(!A)return null;const c=CON.free.pop()||conMake(A),s=skinOf(e.side)&15,C=COLORS[s]||COLORS[0],U=c.U;
  c.m.map=A.c;c.m.normalMap=A.n;c.m.envMapIntensity=artEnv(s);U.tE.value=A.e;U.uTeam.value.set(C.dark);U.uGlow.value.set(C.ge);U.uPow.value=0;
  U.uCon.value.set(0,conTop(A),key.endsWith('_h')?1:0,e.id*.37%7);c.m.userData.art={key,s};
  r.g.traverse(o=>{if(o.isMesh&&o.material.userData&&o.material.userData.art){o.material=c.m;o.customDepthMaterial=c.d}});
  for(const d of r.domes||[])d.visible=false;c.r=r;CON.on.add(c);return r.con=c}
/* finished (or gone): the model gets its usual materials back, the pair is free for the next one */
function conOff(r){const c=r.con;if(!c)return;r.con=null;CON.on.delete(c);c.r=null;CON.free.push(c);r.artSt=null;
  r.g.traverse(o=>{if(o.isMesh&&o.material===c.m){o.material=artMat(c.m.userData.art.key,c.m.userData.art.s);delete o.customDepthMaterial}})}
/* a new match: nothing is under construction */
function conClear(){for(const c of [...CON.on])conOff(c.r)}
/* progress p of building e. Sparks fly where panels are being welded, dust hangs around the foot */
function conStep(r,e,p,out){
  const c=r.con,U=c.U,q=Math.max(0,Math.min(1,p)),hx=BDEF[e.type].w*T*.40,hz=BDEF[e.type].h*T*.40,y0=footY(e);U.uCon.value.x=q;U.uPow.value=out?0:Math.max(0,(q-.86)/.14)*(((sides[e.side]||{}).low)?.12:1);
  if(state!=='play'||!(fdt>0)||!fxOn())return;
  const top=U.uCon.value.y,big=e.w*e.h,edge=()=>{const o=vr()<.5?[(vr()<.5?-1:1)*hx,(vr()*2-1)*hz]:[(vr()*2-1)*hx,(vr()<.5?-1:1)*hz],p=refLocal(e,o[0],o[1]);return [p.x-e.x,p.y-e.y]};
  if(!c.r.dusty){c.r.dusty=1;for(let i=6+big*2;i>0;i--){const [x,z]=edge();fxSmoke(e.x+x*1.12,y0+3,e.y+z*1.12,4.5+vr()*3,1.4+vr(),0,.62,{c:dirtC(1.18),vx:x*.5,vz:z*.5,vy:4+vr()*4,d:1.7})}}
  if(q>=1)return;
  if(vr()<fdt*(3+big)*.9){const [x,z]=edge();fxSmoke(e.x+x*1.05,y0+2,e.y+z*1.05,3.2+vr()*2,1.2+vr()*.6,0,.36,{c:dirtC(1.15),vy:4+vr()*3})}
  if(q<.12||!(vr()<fdt*(big<2?7:5+big*1.1)))return;
  const [x,z]=edge(),y=y0+Math.max(2,Math.min(top*.95,top*((q-.2)*1.25+(vr()-.5)*.3))),wx=e.x+x*.92,wz=e.y+z*.92;
  if(U.uCon.value.z>.5){const g=U.uGlow.value.toArray();fxEmbers(wx,y,wz,5,3,g);fxLight(wx,y,wz,T*2.2,g,.5,.22);return}
  fxSparks(wx,y,wz,5,46,[1,.72,.34]);fxStar(wx,y,wz,3+vr()*2.2,[.62,.80,1],2.1,.06+vr()*.05);fxLight(wx,y,wz,T*1.7,[.55,.72,1],.75,.09)}
/* called for every visible building with e.born set (sim.js): true while the work goes on */
function conSync(r,e){
  const p=(time-e.born)/conDur(e);if(p>=1||p<0){conOff(r);e.born=null;return false}
  if(!r.con&&!conOn(r,e)){/* a stand-in model just grows */const a=Math.min(1,p*2),k=a*a*(3-2*a);r.g.scale.set(.55+.45*k,.25+.75*k,.55+.45*k);if(a>=1){r.g.scale.set(1,1,1);e.born=null}return false}
  conStep(r,e,p);return true}
