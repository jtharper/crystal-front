'use strict';
/* ---------- explosions, fire, smoke, dust, sparks ----------
   All particles are camera-facing squares in one batch: one draw call, sorted from back to front.
   tex/fx/NAME.webp are short films made by a gas simulation (blender/fx.py): 6 x 6 moments, four grey pictures below each other:
   how brightly it burns, sunlight on the smoke, sky light on the smoke, how much it covers. Colours are added here, so the same
   films serve orange petrol fire, violet crystal fire, white steam and brown dust.
   All of it is for show only: it reads the game's list of events (fxs) and never touches the simulation. Chance comes from vr(). */
const FXN=['boom','dirt','fire','smoke'],FXV={},FXT={t:null,p:null,r:0,bad:false},FX_MAX=TOUCH?420:1500;
const fxOn=()=>!!FXT.t&&!FXT.bad;
function fxLoad(){const R=TOUCH||GFX==='low'?510:1020;if(FXT.p&&FXT.r>=R)return FXT.p;FXT.r=R;if(!G2()){FXT.bad=true;return FXT.p=Promise.resolve(false)}
  return FXT.p=(async()=>{const D=new Uint8Array(R*R*4*FXN.length),px=FXN.map(async n=>{const r=await artGet('tex/fx/'+n+'.webp'+(FXV[n]?'?v='+FXV[n]:''));let im;const b=await r.blob();
      if(typeof createImageBitmap==='function')im=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'});else im=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=URL.createObjectURL(b)});
      const c=document.createElement('canvas');c.width=R;c.height=R*4;const x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(im,0,0,R,R*4);if(im.close)im.close();return x.getImageData(0,0,R,R*4).data});px.forEach(p=>p.catch(()=>{}));
    for(let l=0;l<FXN.length;l++){const d=await px[l],o=R*R*4*l,n=R*R;for(let k=0;k<4;k++)for(let i=0,s=n*k*4,t=o+k;i<n;i++,s+=4,t+=4)D[t]=d[s];await new Promise(r=>setTimeout(r,0))}
    const t=gArr(D,R,R,FXN.length);t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;t.anisotropy=1;t.onUpdate=()=>{t.image.data=null};if(FXT.t)FXT.t.dispose();FXT.t=t;fxBuild();return true})().catch(e=>{console.warn('effects',e);FXT.bad=!FXT.t;return !!FXT.t})}
/* ---- the batch ---- */
const FXU={uF:{value:null},uSun:{value:new THREE.Color()},uAmb:{value:new THREE.Color()},uNz:CFX.uNz,uFxL:CFX.uFxL,uFxC:CFX.uFxC,uFxN:CFX.uFxN,uHdr:{value:1},uFogC:{value:new THREE.Color()},uFogR:{value:new THREE.Vector2(1e4,2e4)}};
let fxMesh=null,fxA=null;
function fxBuild(){if(fxMesh)return;const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
  fxA={};for(const k of ['aP','aA','aC','aF']){const a=new THREE.InstancedBufferAttribute(new Float32Array(FX_MAX*4),4);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a);fxA[k]=a}g.instanceCount=0;FXU.uF.value=FXT.t;
  const m=new THREE.ShaderMaterial({uniforms:FXU,transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
    vertexShader:`attribute vec4 aP,aA,aC,aF;uniform vec4 uFxL[4];uniform vec3 uFxC[4];uniform float uFxN;varying vec2 vQ;varying vec4 vC,vF;varying vec3 vK,vL;varying float vZ;
void main(){float k=aA.x,s=sin(aA.z),c=cos(aA.z);vec2 q=position.xy;vQ=q;vC=aC;vF=aF;vK=vec3(k,aA.y,fract(aP.x*.0137+aP.z*.0091+aA.z*.37));vec4 mv;
 if(k>5.5&&k<7.5)mv=viewMatrix*vec4(aP.x+q.x*aP.w,aP.y,aP.z-q.y*aP.w,1.);
 else{mv=viewMatrix*vec4(aP.xyz,1.);vec2 d=vec2(q.x*aA.w,q.y)*aP.w;d=vec2(d.x*c-d.y*s,d.x*s+d.y*c);mv.xy+=d;
  /* smoke lit by the fires and explosions close to it */
  vL=vec3(0.);if(k<3.5){vec3 w=aP.xyz+(d.x*vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])+d.y*vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]))*.7;
   for(int i=0;i<4;i++){if(float(i)>=uFxN)break;vec3 e=uFxL[i].xyz-w;float r=dot(e,e)/(uFxL[i].w*uFxL[i].w);if(r<1.){r=1.-r;vL+=uFxC[i]*r*r*r*(k<.5?.16:.6);}}}}
 vZ=-mv.z;gl_Position=projectionMatrix*mv;
 /* pulled towards the camera, so the ground does not cut through the middle of a cloud */
 vec4 z=projectionMatrix*vec4(mv.xy,min(mv.z+(k>5.5&&k<7.5?4.:min(aP.w*.9,46.)),-31.),1.);gl_Position.z=z.z/z.w*gl_Position.w;}`,
    fragmentShader:`precision highp sampler2DArray;uniform sampler2DArray uF;uniform sampler2D uNz;uniform vec3 uSun,uAmb,uFogC;uniform vec2 uFogR;uniform float uHdr;
varying vec2 vQ;varying vec4 vC,vF;varying vec3 vK,vL;varying float vZ;
vec4 cell(float l,float i){vec2 uv=clamp(vec2(vQ.x,-vQ.y)*.5+.5,.006,.994);return texture(uF,vec3((vec2(mod(i,6.),floor(i/6.))+uv)/6.,l));}
/* glow colour: the tint at low heat, turning yellow and white where it is hottest */
vec3 ramp(vec3 t,float f){vec3 e=1.25+(1.-t)*2.,g=2.3*(.24+.76*t);return pow(vec3(f),e)*g;}
void main(){float k=vK.x,f=0.,al=0.;vec3 sm=vec3(0.),em;
 if(k<3.5){float fr=max(vK.y,0.),i=floor(fr),l=floor(k+.5);float j=l==2.?mod(i+1.,36.):min(i+1.,35.);if(l==2.)i=mod(i,36.);else i=min(i,35.);vec4 t=mix(cell(l,i),cell(l,j),fr-floor(fr));
  t*=smoothstep(1.,.88,max(abs(vQ.x),abs(vQ.y)));
  /* old smoke frays from the edges and breaks into wisps */
  if(l!=2.){float o=clamp((fr-12.)/23.,0.,1.),n=texture2D(uNz,vQ*.16+vK.z*4.3).g*.6+texture2D(uNz,vQ*.43+vK.z*2.1).r*.4;t.a*=smoothstep(o*1.1-.45,o*1.1-.05,(n-.5)*2.2+.62-length(vQ)*.5);}
  f=t.r;al=t.a*vC.a;sm=vC.rgb*(uSun*t.g*1.05+uAmb*(.30+.80*t.b)+vL*(.25+.75*t.b));
  /* a fireball is hottest in the middle and darker in its folds */
  if(k<.5)f*=(.70+.36*t.b)*(1.28-.58*smoothstep(.0,.62,length(vQ)));
  em=ramp(vF.rgb,f)*vF.a;if(uHdr>2.)em=1.45*(1.-exp(-em*vec3(1.2,.95,.8)));
  /* thick fire hides the fire behind it, so a row of bombs does not add up to white */
  al=max(al,smoothstep(.10,.55,f)*min(vF.a,1.)*vC.a);}
 else if(k<4.5){float r=dot(vQ,vQ);if(r>1.)discard;f=1.-r;em=vF.rgb*(f*f*f)*vF.a;}                                                     /* soft glow */
 else if(k<5.5){float x=vQ.x*.5+.5,y=abs(vQ.y);f=pow(x,1.4)*smoothstep(1.,.0,y)*smoothstep(1.,.88,x);em=ramp(vF.rgb,min(f*1.3,1.))*vF.a;}      /* spark: bright head, fading tail */
 else if(k<6.5){float r=length(vQ);if(r>1.)discard;float n=texture2D(uNz,vQ*.22+vK.z).r;f=smoothstep(.60,.86,r+(n-.5)*.2)*smoothstep(1.,.84,r+(n-.5)*.1);em=vF.rgb*f*vF.a;al=f*vC.a;sm=vC.rgb*(uSun+uAmb);}  /* ring on the ground */
 else if(k<7.5){float r=dot(vQ,vQ);if(r>1.)discard;f=(1.-r)*(1.-r);em=vF.rgb*f*vF.a;}                                                          /* light on the ground (Low graphics) */
 else if(k<8.5){float x=vQ.x*.5+.5,y=vQ.y,n=texture2D(uNz,vec2(x*.35+vK.z*7.,y*.16+vK.z*3.)).r,w=.10+.62*pow(x,.55)*pow(1.-x,.75)+(n-.5)*.55*x;       /* flame from a barrel, pointing to +x */
  f=smoothstep(w,w*.15,abs(y))*smoothstep(1.,.55,x+(n-.5)*.5);float st=max(0.,1.-length(vec2((x-.12)*3.4,y*2.2)));f=max(f*.85,st*st*1.4);em=ramp(vF.rgb,min(f,1.))*vF.a;}
 else{float n=texture2D(uNz,vQ*.16+vK.z*5.).g,r=length(vQ)+(n-.5)*1.1;al=smoothstep(.72,.60,r)*vC.a;sm=vC.rgb*(uSun*(.55+.45*(vQ.y-vQ.x)*.7)+uAmb*.7);em=ramp(vF.rgb,al)*vF.a;}      /* clod or splinter */
 #ifdef TONE_MAPPING
 sm=toneMapping(sm);
 #endif
 /* without 16-bit colour (phones) bright fire is squeezed into the visible range instead of being cut off */
 if(uHdr<2.)em=1.-exp(-em*vec3(1.35,1.05,.9));
 sm=mix(sm,uFogC,smoothstep(uFogR.x,uFogR.y,vZ));gl_FragColor=vec4(sm*al+min(em,vec3(uHdr)),al);}`});
  fxMesh=new THREE.Mesh(g,m);fxMesh.frustumCulled=false;fxMesh.renderOrder=8;fxGroup.add(fxMesh)}
/* ---- particles ----
   k: film 0 boom 1 dirt 2 fire 3 smoke, 4 glow, 5 spark, 6 ring on the ground, 7 light on the ground, 8 flame from a barrel, 9 clod
   s0..s1: size at birth and at the end, f0..f1: moments of the film shown, c: colour of the smoke, a: how solid, t: colour of the glow, h: how strong */
const FXP=[],fxNow=[],FIRE=[1,.68,.0],FIREW=[1,.86,.45],fxNum=n=>Math.max(1,Math.round(n*(GFX==='high'?1:GFX==='medium'?.7:.45)));
let fxClock=0;
function fxAdd(o){if(FXP.length>=FX_MAX-60)return null;const p=Object.assign({k:3,x:0,y:0,z:0,vx:0,vy:0,vz:0,g:0,d:0,s0:6,s1:12,f0:0,f1:35,fp:1,age:0,life:1,r:0,vr:0,st:1,c:[.4,.4,.4],a:1,in:.04,out:.6,t:FIRE,h:1,hp:1},o);FXP.push(p);return p}
/* brief lights that explosions and shots throw on everything around them (shade.js adds the four strongest up) */
const fxLights=[];
function fxLight(x,y,z,r,c,h,life){if(GFX==='low'||fxLights.length>40)return;
  /* explosions side by side at the same moment share one light, a little stronger and wider than the strongest of them alone */
  for(const l of fxLights){if(l.now||l.age>l.life*.7||Math.hypot(l.x-x,l.z-z)>(l.r+r)*.22)continue;const a=l.h*(1-l.age/l.life),w=h/(a+h);
    l.x+=(x-l.x)*w;l.y+=(y-l.y)*w;l.z+=(z-l.z)*w;l.r0=Math.max(l.r0,r);l.h0=Math.max(l.h0,h);l.r=Math.min(Math.max(l.r,r)*1.04,l.r0*1.2);l.c=l.c.map((q,i)=>q+(c[i]-q)*w);l.h=Math.min(Math.max(a,h)*1.08,l.h0*1.15);l.life=Math.max(l.life-l.age,life);l.age=0;return}
  fxLights.push({x,y,z,r,r0:r,c,h,h0:h,life,age:0})}
const vr1=()=>vr()*2-1,vrA=()=>vr()*6.2832,dirtC=(m)=>{const c=curMap.dirt;m=m||1;return curMap.ice?[.78*m,.82*m,.88*m]:[c[0]/255*1.02*m,c[1]/255*1.02*m,c[2]/255*m]};
/* thick smoke: col = brightness */
function fxSmoke(x,y,z,r,life,col,a,o){return fxAdd(Object.assign({k:3,x,y,z,vx:3+vr1()*3,vy:12+vr()*8,vz:-1+vr1()*3,d:.25,s0:r,s1:r*3.1,life,f0:vr()*5,f1:35,c:[col,col*.985,col*.96],a,in:.12,out:.35,r:vr1()*.7,vr:vr1()*.25,st:vr()<.5?-1:1},o))}
function fxSparks(x,y,z,n,sp,t,o){for(let i=fxNum(n);i>0;i--){const a=vrA(),e=.25+vr()*1.2,v=sp*(.35+vr()*.75);fxAdd(Object.assign({k:5,x,y,z,vx:Math.cos(a)*Math.cos(e)*v,vy:Math.sin(e)*v,vz:Math.sin(a)*Math.cos(e)*v,g:190,d:.9,s0:.55+vr()*.5,s1:.3,len:.05,life:.35+vr()*.55,t:t||FIRE,h:3,out:.5,in:0},o))}}
function fxClods(x,y,z,n,sp,c,o){for(let i=fxNum(n);i>0;i--){const a=vrA(),e=.55+vr()*.85,v=sp*(.4+vr()*.7);fxAdd(Object.assign({k:9,x,y,z,vx:Math.cos(a)*Math.cos(e)*v,vy:Math.sin(e)*v,vz:Math.sin(a)*Math.cos(e)*v,g:230,d:.25,s0:.7+vr()*1.5,s1:.8,life:1.1+vr()*.7,c,a:1,h:0,in:0,out:.8,r:vrA(),vr:vr1()*9,land:1},o))}}
/* a fireball. r = its radius; low: nothing thrown about (inside a chain of explosions) */
const fxLast=[];
function fxBoom(x,y,z,r,o){o=o||{};const big=r>=17,t=o.t||FIRE,dl=o.dl||0,life=(1.05+r*.03)*(.9+vr()*.25)*(o.q||1);
  /* how many others went off beside it a moment ago */
  let nb=0;for(let i=fxLast.length-1;i>=0;i--){const q=fxLast[i];if(fxClock-q.t>.25||fxClock<q.t)fxLast.splice(i,1);else if(Math.hypot(q.x-x,q.z-z)<(q.r+r)*2.2)nb++}fxLast.push({x,z,r,t:fxClock});const lone=1/(1+nb*.8);
  fxAdd({k:0,x,y:y+r*.55,z,vy:6,s0:r*1.75*(.9+vr()*.2),s1:r*1.95,life,age:-dl,f0:1.8,f1:35,fp:.68,c:o.c||[.23,.215,.20],a:1,in:0,out:.55,r:vr1()*.35,st:vr()<.5?-1:1,t,h:1.35});
  fxAdd({k:4,x,y:y+r*.5,z,s0:r*2.5,s1:r*1.2,life:.13,age:-dl,t:[1,.62,.25].map((q,i)=>o.t?o.t[i]*.8+.2:q),h:1.5*lone,in:0,out:0});
  fxLight(x,y+r*.9,z,r*7.5,o.t?t.map(q=>q*.8+.1):[1,.56,.20],big?2.6:1.7,.28+r*.012);if(o.low)return;
  fxSparks(x,y+r*.4,z,(big?15:6)*(.35+.65*lone),90+r*5,t,{age:-dl});
  if(big){fxAdd({k:6,x,y:y+1.4,z,s0:r*.8,s1:r*3.4,life:.42,age:-dl,c:dirtC(1.05),a:.42,t:[1,.7,.4],h:.05,in:0,out:.05});fxClods(x,y+4,z,7*(.4+.6*lone),95+r*3,[.07,.065,.06],{age:-dl});
    for(let i=fxNum(3*lone);i>0;i--){const a=vrA(),e=.7+vr()*.6,v=70+r*3;fxAdd({k:9,x,y:y+6,z,vx:Math.cos(a)*Math.cos(e)*v,vy:Math.sin(e)*v,vz:Math.sin(a)*Math.cos(e)*v,g:170,d:.3,s0:1.6,s1:1,life:.8+vr()*.5,age:-dl,c:[.1,.08,.07],h:2.4,t:FIRE,r:vrA(),trail:.028,out:.7,in:0,land:1})}
    for(let i=fxNum(3*(.4+.6*lone));i>0;i--)fxSmoke(x+vr1()*r*.4,y+r*.6,z+vr1()*r*.4,r*.7,2+vr()*1.2,.20+vr()*.06,.75,{age:-dl-.28-vr()*.5})}}
/* earth thrown up where something hits the ground */
function fxDirt(x,y,z,r,o){fxAdd(Object.assign({k:1,x,y:y+r*.36,z,s0:r*1.15,s1:r*1.35,life:.8+r*.02,f0:2,f1:35,fp:.85,c:dirtC(.92),a:1,in:0,out:.55,st:vr()<.5?-1:1,h:0},o))}
/* ---- what the game reports: every event of the list turned into particles once ---- */
function fxEvent(f){
  let gy=gH(f.x,f.y),x=f.x,z=f.y,r=f.r;const p=f.hit,b=p&&p.tgt;
  /* a hit on a building shows on the wall or roof facing the shooter, not in the middle of the house */
  if(b&&b.k==='b'){const dx=p.x0-b.x,dz=p.y0-b.y,k=Math.min(b.w*T*.36/Math.max(1,Math.abs(dx)),b.h*T*.36/Math.max(1,Math.abs(dz)),1),q=vr1()*.22*b.w*T,n=Math.hypot(dx,dz)||1;x=b.x+dx*k-dz/n*q;z=b.y+dz*k+dx/n*q;gy=footY(b)}
  const y=gy+(b&&b.k==='b'?p.h1*(.7+vr()*.9):f.h||0);
  switch(f.t){
    case 'boom':{const s=f.src;if(s&&s.k==='u'&&!s.air&&r<=14&&UDEF[s.type].armor==='inf'){fxSmoke(x,gy+2,z,3.4,.8,0,.45,{c:dirtC(),vy:3});return}
      if(b){const hard=b.k==='b'||UDEF[b.type].armor!=='inf',h=b.k==='b'?y:gy+p.h1*.9;
        if(r<=5){if(hard){fxSparks(x+vr1()*4,h,z+vr1()*4,3,60);if(vr()<.4)fxSmoke(x,h,z,1.8,.6,.5,.4,{s1:5.5})}else fxDirt(x+vr1()*7,gH(x,z),z+vr1()*7,3);return}
        fxBoom(x,h-r*.3,z,r*.72,{q:.72});if(hard)fxSparks(x,h,z,8,130);else fxDirt(x,gy,z,r*1.2);return}
      if(r<=5){fxDirt(x,gy,z,3.2);return}
      if(f.h==null&&(!s||s.k!=='b')&&!s&&r>=9)fxDirt(x,gy,z,r*1.5);
      fxBoom(x,f.h!=null?y:gy+1,z,Math.min(r*(s?1.12:1),34),{low:s&&s.k==='b'?vr()<.6:!s&&r<17&&vr()<.4});return}
    case 'smoke':{const h=f.h!=null?y:gy+11;if(r>10)fxSmoke(x,h,z,r*1.05,f.life*1.7,.24,.6,{s1:r*3.6});else fxSmoke(x,h,z,r*.85,f.life*2.4,.15,.85,{vy:20+vr()*9,s1:r*3.1});return}
    case 'dust':fxSmoke(x,y,z,r*.95,f.life*1.35,0,r>8?.62:.42,{c:dirtC(1.05),vy:4+vr()*4,s1:r*3});return
    case 'steam':fxSmoke(x,y,z,r*.55,f.life*1.1,.86,.34,{vy:15,s1:r*2.6});return
    case 'puff':fxSmoke(x,y,z,r*.55,f.life*1.6,.55,.55,{vy:7,s1:r*2.1,c:[.56,.54,.50]});return
    case 'flash':{if(f.src){const q=ents.get(f.src.id);if(q&&q.sq)return}  /* squads: squad.js */
      const c=f.col?fxCol(f.col):null,a=f.src?fxDir(f):null;
      if(a){const L=(r>=9?17:r>=6?11:6.5)*(f.src.k==='u'?UDEF[f.src.type].armor==='inf'?.6:UDEF[f.src.type].sz*1.1:1);
        if(!c){fxAdd({k:8,x:x+a.x*L*.92,y,z:z+a.z*L*.92,s0:L,s1:L*1.12,life:r>=6?.10:.055,dir:a,h:1.5,in:0,out:.35,t:FIREW});fxAdd({k:4,x,y,z,s0:L*.95,s1:L*.6,life:.07,t:[1,.7,.35],h:1.1,in:0,out:0});
          if(r>=6){fxSmoke(x+a.x*L*.4,y,z+a.z*L*.4,L*.27,.9,.55,.42,{vx:a.x*22,vz:a.z*22,vy:4,d:2.4,s1:L*.85});if(r>=9&&f.h<24)fxSmoke(f.src.x,gy+1.5,f.src.y,L*.5,.9,0,.34,{c:dirtC(),vy:2.5,s1:L*1.5})}
          if(r>=6||vr()<.25)fxLight(x,y,z,L*5.2,[1,.62,.28],r>=9?1.7:.9,.09)}
        else{fxAdd({k:4,x,y,z,s0:L*1.2,s1:L*.5,life:.13,t:c,h:2,in:0,out:0});fxLight(x,y,z,L*4.5,c,1.2,.13)}return}
      if(c){fxAdd({k:4,x,y,z,s0:r*2.6,s1:r*1.2,life:.2,t:c,h:2,in:0,out:0});fxSparks(x,y,z,r>5?6:2,80,c.map(q=>Math.min(1,q*.9+.08)));fxLight(x,y+3,z,r*6,c,1.3,.2);return}
      fxAdd({k:4,x,y:f.h!=null?y:gy+11,z,s0:r*2.2,s1:r,life:f.life,t:[.8,.92,1],h:1.7,in:0,out:.2});if(r<=4)fxSparks(x,f.h!=null?y:gy+12,z,2,45,[.6,.85,1],{life:.3});return}
    case 'trail':fxSmoke(x,f.hy,z,r*.62,f.life*1.5,.72,.62,{vx:1.5,vz:0,vy:3,s1:r*2.5,in:.02,out:.25});return}}
const fxCols={};const fxCol=c=>fxCols[c]||(fxCols[c]=new THREE.Color(c).toArray());
/* direction a weapon points, from the unit that fired */
function fxDir(f){const a=f.src.tang;return {x:Math.cos(a),y:0,z:Math.sin(a)}}
const _fr=new THREE.Vector3(),_fu=new THREE.Vector3(),_ff=new THREE.Vector3(),fxIx=new Uint16Array(FX_MAX+200),fxKey=new Float32Array(FX_MAX+200);
function fxSync(){for(const f of fxs)if(f.age>=0&&!f.shown){f.shown=1;if(FX_OWN[f.t]&&vis[ti(f.x,f.y)]===2)fxEvent(f)}fxStep(fdt);fxDraw()}
const FX_OWN={boom:1,smoke:1,dust:1,steam:1,puff:1,flash:1,trail:1,flame:1,glowp:1};
/* shots in the air: smoke behind missiles at even distances, a glow on tracers and energy bolts */
function fxShot(p,L,x,y,z,col){
  if(L.trail){const q=p.tl||(p.tl=[x,y,z]),dx=x-q[0],dy=y-q[1],dz=z-q[2],d=Math.hypot(dx,dy,dz),big=L.trail===true,gap=(big?5:10)/(GFX==='low'?.5:1);
    if(d>gap){const n=Math.min(12,Math.floor(d/gap));for(let i=1;i<=n;i++){const k=i/n;fxAdd({k:3,x:q[0]+dx*k,y:q[1]+dy*k,z:q[2]+dz*k,vx:1.5+vr1()*2,vy:2.5+vr()*2,vz:vr1()*2,s0:big?1.5:1,s1:big?6.8:3.8,life:big?1.25+vr()*.5:.7,f0:2+vr()*4,f1:24,c:[.70,.69,.67],a:big?.62:.4,in:0,out:.25,r:vrA(),vr:vr1()*.5})}p.tl=[x,y,z]}}
  if(L.flame){fxNow.push(fxGlow(x,y,z,3.4,[1,.62,.22],1.7));if(vr()<.3)fxLight(x,y,z,34,[1,.6,.25],.55,.07)}
  if(L.glow)fxNow.push(fxGlow(x,y,z,L.glow*1.15,fxCol(col),1.3));
  if(L.warm)fxNow.push(fxGlow(x,y,z,L.warm*.9,[1,.72,.3],.9))}
const fxGlow=(x,y,z,s,t,h)=>({k:4,x,y,z,s0:s,s1:s,f0:0,f1:0,fp:1,age:.5,life:1,r:0,st:1,c:t,a:0,in:0,out:1,t,h});
/* ---- every frame ---- */
function fxStep(dt){fxClock+=dt;
  for(let i=FXP.length-1;i>=0;i--){const p=FXP[i],was=p.age;p.age+=dt;if(p.age>=p.life){FXP[i]=FXP[FXP.length-1];FXP.pop();continue}if(p.age<=0)continue;const q=was<0?p.age:dt;
    if(p.d){const e=Math.exp(-p.d*q);p.vx*=e;p.vy*=e;p.vz*=e}p.vy-=p.g*q;p.x+=p.vx*q;p.y+=p.vy*q;p.z+=p.vz*q;p.r+=p.vr*q;
    if(p.g&&p.vy<0){const h=gV(p.x,p.z)+.5;if(p.y<h){p.y=h;if(p.land&&p.vy<-60){p.vy*=-.28;p.vx*=.5;p.vz*=.5}else{p.vx=p.vz=p.vy=0;p.vr=0;p.g=0;p.trail=0}}}
    if(p.trail&&(p.tr=(p.tr||0)+q)>p.trail){p.tr=0;fxSmoke(p.x,p.y,p.z,2.2,.75,.24,.6,{vx:0,vz:0,vy:5,s1:6.5})}}
  for(let i=fxLights.length-1;i>=0;i--){const l=fxLights[i];if(!l.now&&(l.age+=dt)>=l.life)fxLights.splice(i,1)}}
function fxDraw(){
  if(!fxMesh)return;const e=camera.matrixWorld.elements;_fr.set(e[0],e[1],e[2]);_fu.set(e[4],e[5],e[6]);_ff.set(-e[8],-e[9],-e[10]);
  const P=fxA.aP.array,A=fxA.aA.array,C=fxA.aC.array,Q=fxA.aF.array,all=FXP.concat(fxNow),L=[];
  for(const p of all){if(p.age<0)continue;const k=ti(Math.max(0,Math.min(WW-1,p.x)),Math.max(0,Math.min(WH-1,p.z)));if(vis[k]!==2)continue;L.push(p)}
  let n=Math.min(L.length,FX_MAX);for(let i=0;i<n;i++){const p=L[i];fxKey[i]=p.x*_ff.x+p.y*_ff.y+p.z*_ff.z-(p.k===0?p.s1:p.k===2?16:p.k>3&&p.k!==6&&p.k!==9?6:0);fxIx[i]=i}
  fxIx.subarray(0,n).sort((a,b)=>fxKey[b]-fxKey[a]);
  for(let j=0;j<n;j++){const p=L[fxIx[j]],o=j*4,k=p.age/p.life,ez=1-(1-k)*(1-k);let rot=p.r,st=p.st,s=p.s0+(p.s1-p.s0)*ez,x=p.x,y=p.y,z=p.z;
    if(p.k===5){const a=p.vx*_fr.x+p.vy*_fr.y+p.vz*_fr.z,b=p.vx*_fu.x+p.vy*_fu.y+p.vz*_fu.z,l=Math.hypot(a,b);rot=Math.atan2(b,a);st=Math.max(1.2,Math.min(14,l*p.len/s))}
    else if(p.dir){const a=p.dir.x*_fr.x+p.dir.y*_fr.y+p.dir.z*_fr.z,b=p.dir.x*_fu.x+p.dir.y*_fu.y+p.dir.z*_fu.z,l=Math.hypot(a,b);rot=Math.atan2(b,a);st=Math.max(.45,l);s*=.98}
    const fa=(p.in&&k<p.in?k/p.in:1)*(k>p.out?1-(k-p.out)/(1-p.out):1);
    P[o]=x;P[o+1]=y;P[o+2]=z;P[o+3]=s;A[o]=p.k;A[o+1]=p.fr!=null?p.fr:p.f0+(p.f1-p.f0)*Math.pow(k,p.fp);A[o+2]=rot;A[o+3]=st;
    C[o]=p.c[0];C[o+1]=p.c[1];C[o+2]=p.c[2];C[o+3]=p.a*fa;Q[o]=p.t[0];Q[o+1]=p.t[1];Q[o+2]=p.t[2];Q[o+3]=p.h*(p.k<4?1:fa)}
  /* where smoke covers the ground, the contact shadows of what is behind it must fade too (post.js reads the alpha channel) */
  fxMesh.material.blendDstAlpha=aoPass?THREE.OneMinusSrcAlphaFactor:THREE.OneFactor;
  fxNow.length=0;fxMesh.geometry.instanceCount=n;fxMesh.visible=n>0;for(const k in fxA){fxA[k].updateRange.offset=0;fxA[k].updateRange.count=n*4;fxA[k].needsUpdate=true}
  FXU.uF.value=FXT.t;FXU.uSun.value.copy(sun.color).multiplyScalar(sun.intensity);FXU.uAmb.value.copy(hemi.color).lerp(hemi.groundColor,.25).multiplyScalar(hemi.intensity*1.5);FXU.uHdr.value=postHDR?5:1.1;FXU.uFogC.value.copy(scene.fog.color);FXU.uFogR.value.set(scene.fog.near,scene.fog.far);
  /* the four strongest lights */
  const F=fxLights.map(l=>({l,v:l.h*(1-l.age/l.life)*l.r})).sort((a,b)=>b.v-a.v).slice(0,4),lv=CFX.uFxL.value,lc=CFX.uFxC.value;CFX.uFxN.value=F.length;
  F.forEach(({l},i)=>{const k=1-l.age/l.life;lv[i].set(l.x,l.y,l.z,l.r);lc[i].set(l.c[0]*l.h*k,l.c[1]*l.h*k,l.c[2]*l.h*k)});
  for(let i=fxLights.length-1;i>=0;i--)if(fxLights[i].now)fxLights.splice(i,1)}
/* fire that keeps burning on something: called every frame while it lasts */
function fxBurn(x,y,z,s,seed,a){if(!fxOn()||fxNow.length>170)return;fxNow.push({k:2,x,y:y+s*.52,z,s0:s,s1:s,fr:(fxClock*27+seed*13.7)%36,f0:0,f1:0,fp:1,age:.5,life:1,r:0,st:seed&1?-1:1,c:[.12,.11,.10],a:a==null?1:a,in:0,out:1,t:FIRE,h:1.25*(a==null?1:a)})}
/* the glow a big fire throws on its surroundings, only for the coming picture */
function fxFireLight(x,y,z,r,h,seed){if(GFX==='low'||!fxOn())return;const t=fxClock*9+seed*2.1;fxLights.push({x,y,z,r,c:[1,.45,.14],h:h*(.8+.13*Math.sin(t)+.09*Math.sin(t*2.7+1)),age:0,life:1,now:1})}
/* badly damaged machines trail smoke, and burn when they are about to go */
function fxHurt(e,r,y){const k=e.hp/e.mhp;if(k>.5||!fxOn()||e.cloaked)return;const c=Math.cos(e.ang),s=Math.sin(e.ang),b=-UDEF[e.type].r*.35;
  if(vr()<fdt*(k<.25?7:4))fxSmoke(e.x+c*b+vr1()*1.5,y,e.y+s*b+vr1()*1.5,k<.25?2.9:2,1.3+vr()*.5,k<.25?.17:.42,k<.25?.75:.42,{vy:11,s1:k<.25?10:7});
  if(k<.25)fxBurn(e.x+c*b,y-1.5,e.y+s*b+.7,UDEF[e.type].r*.62,e.id,1)}
/* damaged buildings: smoke from the roof, below a third open flames */
const _rc=new THREE.Raycaster(),_ro=new THREE.Vector3(),_rd=new THREE.Vector3(0,-1,0);
function fxHurtB(e,r){if(!fxOn())return;const k=e.hp/e.mhp,n=e.w*e.h>4?4:e.w*e.h>1?2:1,F=r.fire||(r.fire=[]);
  if(F.length<n){const i=F.length,a=(e.id*.618+i*.41)%1-.5,b=(i+.5)/n-.5;_ro.set(e.x+a*e.w*T*.6,400,e.y+b*e.h*T*.6);_rc.set(_ro,_rd);r.g.updateMatrixWorld(true);const h=_rc.intersectObject(r.g,true).find(q=>q.object.visible&&q.object.parent&&q.object.name!=='dome'&&q.object.parent.name!=='dome');
    F.push({x:_ro.x,y:h?h.point.y:footY(e)+(BTOP[e.type]||30)*.5,z:_ro.z,s:9+((i*.53+e.id*.29)%1)*6})}
  for(let i=0;i<F.length;i++){const f=F[i],on=k<.16+.17*(1-i/n);if(vr()<fdt*(on?4.5:1.6))fxSmoke(f.x,f.y+f.s*(on?.8:.1),f.z,on?6:4,2+vr()*.8,on?.17:.40,on?.72:.42,{vy:16+vr()*6});if(on)fxBurn(f.x,f.y-1,f.z,f.s,e.id+i,1)}
  if(k<.33&&n>1)fxFireLight(e.x,F[0].y+12,e.y,e.w*T*1.5,.4,e.id)}
function fxClear(){fxLoad();FXP.length=0;fxNow.length=0;fxLights.length=0;fxLast.length=0;CFX.uFxN.value=0}
