'use strict';
/* ---------- outlands: terrain, hills, rocks and trees continuing past the playable edge ---------- */
const OEXT=T*36;
function ohs(x,z){const n=Math.sin(x*12.9898+z*78.233)*43758.5453;return n-Math.floor(n)}
function ovn(x,z,sc){x/=sc;z/=sc;const ix=Math.floor(x),iz=Math.floor(z),fx=x-ix,fz=z-iz,sx=fx*fx*(3-2*fx),sz=fz*fz*(3-2*fz);
  const a=ohs(ix,iz),b=ohs(ix+1,iz),c=ohs(ix,iz+1),d=ohs(ix+1,iz+1);return (a+(b-a)*sx)*(1-sz)+(c+(d-c)*sx)*sz}
function outDist(x,z){return Math.hypot(Math.max(0,-x,x-WW),Math.max(0,-z,z-WH))}
function outH(x,z){
  const d=outDist(x,z),base=hAt(Math.max(0,Math.min(WW,x)),Math.max(0,Math.min(WH,z)));
  if(d<=.01)return base-.6;
  const n1=ovn(x,z,300),n2=ovn(x+999,z-777,95),n3=ovn(x-311,z+517,38),ramp=Math.min(1,d/160);
  return base+ramp*(n2*22+n3*6-4)+Math.max(0,d-200)*(.16+n1*.34)+Math.pow(Math.max(0,d-560)/420,2)*110*n1;
}
function buildOutland(){
  const N=Math.round((WW+2*OEXT)/T);
  const geo=new THREE.PlaneGeometry(WW+2*OEXT,WH+2*OEXT,N,N);geo.rotateX(-Math.PI/2);geo.translate(WW/2,0,WH/2);
  const p=geo.attributes.position,uv=geo.attributes.uv;
  const ins=[];for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),inside=x>1&&x<WW-1&&z>1&&z<WH-1;if(inside)ins.push(i);p.setY(i,inside?hAt(x,z):outH(x,z));uv.setXY(i,uv.getX(i)*N/2,uv.getY(i)*N/2)}
  geo.computeVertexNormals();groundPlain(geo);
  /* under the battlefield it only has to stay out of sight, even below a river bank between two of its points */
  for(const i of ins){let a=1e9,b=-1e9;for(let k=0;k<9;k++){const h=hAt(p.getX(i)+(k%3-1)*T,p.getZ(i)+((k/3|0)-1)*T);a=Math.min(a,h);b=Math.max(b,h)}p.setY(i,CHW?-CH_D-60:a-10-(b-a)/2)}
  const ground=new THREE.Mesh(geo,groundMat(0));ground.receiveShadow=true;ground.renderOrder=2;world.add(ground);noMirror.push(ground);
}
function terrainGeo(){
  const geo=new THREE.PlaneGeometry(WW,WH,MW*2,MH*2);geo.rotateX(-Math.PI/2);geo.translate(WW/2,0,WH/2);
  /* points close to the rim of a plateau move onto it, so that the ground drops sharply behind the cliff pieces */
  const p=geo.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),z=p.getZ(i);for(const h of HILLS){const dx=x-h[0]*T,dz=z-h[1]*T,d=Math.hypot(dx,dz),R=(h[2]+.22)*T;if(Math.abs(d-R)<23&&hillWall(h,Math.atan2(dz,dx))){const q=(d<R?R-1:R+3)/d;x=h[0]*T+dx*q;z=h[1]*T+dz*q;break}}
    p.setXYZ(i,x,cG(x,z),z)}
  /* straight from tile to tile along the edge of the map, where the country around it begins */
  const W=MW*2,mid=(i,d)=>p.setY(i,(p.getY(i-d)+p.getY(i+d))/2);for(let i=1;i<W;i+=2){mid(i,1);mid(MH*2*(W+1)+i,1)}for(let j=1;j<MH*2;j+=2){mid(j*(W+1),W+1);mid(j*(W+1)+W,W+1)}
  geo.computeVertexNormals();groundPlain(geo);return geo;
}
/* a level piece of ground where D is above L, in squares of 16 units, cut off along its edge. y(x,z): its height */
function plateGeo(list){
  const P=[],I=[],W=MW*2+1,H=MH*2+1,V=new Float32Array(W*H);
  for(const [D,L,y] of list){const id=new Map(),put=(k,x,z)=>{let v=id.get(k);if(v===undefined){id.set(k,v=P.length/3);P.push(x,y(x,z),z)}return v};
    for(let o=0;o<V.length;o++)V[o]=D(o%W*16,(o/W|0)*16)-L;
    for(let j=0;j<H-1;j++)for(let i=0;i<W-1;i++){const o=j*W+i,C=[o,o+W,o+W+1,o+1];if(!C.some(c=>V[c]>0))continue;
      const F=[];for(let k=0;k<4;k++){const a=C[k],b=C[(k+1)%4],p=V[a]>0,q=V[b]>0;if(p)F.push(put(a,a%W*16,(a/W|0)*16));
        if(p!==q){const u=Math.min(a,b),v=Math.max(a,b),t=V[u]/(V[u]-V[v]),ux=u%W,uz=u/W|0;F.push(put(-(u*2+(v-u>1?1:0))-1,(ux+(v%W-ux)*t)*16,(uz+((v/W|0)-uz)*t)*16))}}
      for(let k=2;k<F.length;k++)I.push(F[0],F[k-1],F[k])}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(P.length/3*2),2));g.setIndex(I);g.computeVertexNormals();groundPlain(g);return g;
}
/* everything the ground of the battlefield is made of */
function groundGeos(){
  const L=[];if(CHW){L.push(plateGeo([[chasmD,-2,cG]]));const g=new THREE.PlaneGeometry(WW,WH,16,16);g.rotateX(-Math.PI/2);g.translate(WW/2,-CH_D,WH/2);groundPlain(g);L.push(g)}else L.push(terrainGeo());
  if(MESA)L.push(plateGeo([0,MS_2].map(lv=>[mesaD,lv-2,(x,z)=>mesaTop(x,z,lv+1)])));return L}
const inPlaza=(x,y)=>PLAZAS.some(p=>x>=p[0]&&x<=p[2]&&y>=p[1]&&y<=p[3]);
/* ---------- scenery: one batch per model ----------
   A batch knows every place its model stands on the map, but only hands those near the picture to the graphics card (cullTick),
   so a large map costs no more than a small one. Places beside water come first: only they appear in the mirror image. */
const BATCH=[],CU={x:1e9,y:0,d:0,yaw:0,h:0,a:0,dirty:false};
/* is there open water within three tiles? */
let wnGrid=null,wnFor=null;
function waterNear(x,z){
  if(wnFor!==ter){wnFor=ter;wnGrid=new Uint8Array(MW*MH);if(!curMap.chasm)for(let y=0;y<MH;y++)for(let X=0;X<MW;X++)if(ter[y*MW+X]===2)for(let j=Math.max(0,y-3);j<=Math.min(MH-1,y+3);j++)for(let i=Math.max(0,X-3);i<=Math.min(MW-1,X+3);i++)wnGrid[j*MW+i]=1}
  const i=Math.floor(x/T),j=Math.floor(z/T);return i>=0&&j>=0&&i<MW&&j<MH&&wnGrid[j*MW+i]===1}
function instBatch(geo,mat,list,o){
  o=o||{};const n=list.length;if(!geo.boundingSphere)geo.computeBoundingSphere();
  const im=new THREE.InstancedMesh(geo,mat,n),gs=geo.boundingSphere,at=new Array(n),M=new Float32Array(n*16),S=new Float32Array(n*4),C=list.some(i=>i.col)?new Float32Array(n*3).fill(1):null;
  im.castShadow=!!o.cast;im.receiveShadow=o.recv!==false;im.frustumCulled=false;im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  if(C){im.instanceColor=new THREE.BufferAttribute(new Float32Array(n*3),3);im.instanceColor.setUsage(THREE.DynamicDrawUsage)}
  const b={im,n,M,S,C,wet:0,nWet:0,dirty:true};let k=0;
  for(const w of [true,false]){for(let i=0;i<n;i++){const e=list[i].m.elements;if(waterNear(e[12],e[14])===w)at[i]=k++}if(w)b.wet=k}
  const put=(k,m)=>{const e=m.elements;M.set(e,k*16);const c=_v3.copy(gs.center).applyMatrix4(m);S[k*4]=c.x;S[k*4+1]=c.y;S[k*4+2]=c.z;S[k*4+3]=gs.radius*Math.sqrt(Math.max(e[0]*e[0]+e[1]*e[1]+e[2]*e[2],e[4]*e[4]+e[5]*e[5]+e[6]*e[6],e[8]*e[8]+e[9]*e[9]+e[10]*e[10]))};
  list.forEach((it,i)=>{put(at[i],it.hide?zeroM:it.m);if(it.col)it.col.toArray(C,at[i]*3)});
  world.add(im);BATCH.push(b);CU.dirty=true;
  return {meshes:[im],material:mat,n,at:i=>[S[at[i]*4],S[at[i]*4+2]],set(i,m){put(at[i],m);b.dirty=CU.dirty=true},color(i,c){c.toArray(C,at[i]*3);b.dirty=CU.dirty=true}}}
const cuF=new THREE.Frustum(),cuM=new THREE.Matrix4();
/* pick the places near the picture; repeated only when the camera has moved a good step or something changed */
function cullTick(){
  const mv=Math.abs(cam.x-CU.x)+Math.abs(cam.y-CU.y)>22||Math.abs(camDist-CU.d)>CU.d*.04||Math.abs(yaw-CU.yaw)>.01||Math.abs(camH-CU.h)>12||camera.aspect!==CU.a;if(!mv&&!CU.dirty)return;
  if(mv){CU.x=cam.x;CU.y=cam.y;CU.d=camDist;CU.yaw=yaw;CU.h=camH;CU.a=camera.aspect;cuF.setFromProjectionMatrix(cuM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))}CU.dirty=false;
  /* the margin covers the step above, shadows falling into the picture and what the water mirrors */
  const m=95+camDist*.05,P=cuF.planes;
  for(const b of BATCH){if(!mv&&!b.dirty)continue;b.dirty=false;const {M,S,C,n}=b,D=b.im.instanceMatrix.array,E=C&&b.im.instanceColor.array;let c=0;b.nWet=0;
    for(let i=0;i<n;i++){const r=S[i*4+3];if(r===0)continue;const x=S[i*4],y=S[i*4+1],z=S[i*4+2],q=-(r+m);let ok=true;
      for(let k=0;k<4;k++){const p=P[k],N=p.normal;if(N.x*x+N.y*y+N.z*z+p.constant<q){ok=false;break}}if(!ok)continue;
      const f=i*16,t=c*16;for(let k=0;k<16;k++)D[t+k]=M[f+k];if(C){E[c*3]=C[i*3];E[c*3+1]=C[i*3+1];E[c*3+2]=C[i*3+2]}c++;if(i<b.wet)b.nWet=c}
    b.im.count=c;b.im.visible=c>0;if(!c)continue;const A=b.im.instanceMatrix;A.updateRange.offset=0;A.updateRange.count=c*16;A.needsUpdate=true;if(C){const B=b.im.instanceColor;B.updateRange.offset=0;B.updateRange.count=c*3;B.needsUpdate=true}}}
const _m=new THREE.Matrix4(),_q=new THREE.Quaternion(),_e=new THREE.Euler(),_p=new THREE.Vector3(),_s=new THREE.Vector3(),_v3=new THREE.Vector3();
/* ---------- bridges ---------- */
function buildBridges(){
  if(!BRIDGES.length||artBridges())return;
  const grp=new THREE.Group(),bx=new THREE.BoxGeometry(1,1,1),cy=new THREE.CylinderGeometry(1,1.15,1,10);
  const add=(geo,m,x,y,z,sx,sy,sz,ry,rz)=>{const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.rotation.order='YZX';o.rotation.y=ry||0;o.rotation.z=rz||0;grp.add(o);return o};
  for(const b of BRIDGES){
    const yaw=-Math.atan2(b.dz,b.dx),px=-b.dz,pz=b.dx,N=14,P=t=>[b.ax+b.dx*b.vis*t,b.yAt(t*b.vis/b.len),b.az+b.dz*b.vis*t];
    for(let i=0;i<N;i++){
      const t0=i/N,t1=(i+1)/N,a=P(t0),c=P(t1),hl=b.vis/N,pit=Math.atan2(c[1]-a[1],hl),L=Math.hypot(hl,c[1]-a[1])+.6;
      const mx=(a[0]+c[0])/2,my=(a[1]+c[1])/2,mz=(a[2]+c[2])/2,mid=t0>.1&&t1<.9;
      add(bx,MT.concrete,mx,my-1.3,mz,L,2.6,b.w,yaw,pit);
      add(bx,MT.plate,mx,my+.05,mz,L,.3,b.w-5,yaw,pit);
      if(mid){add(bx,MT.rust,mx,my-4.2,mz,L,3.4,b.w*.62,yaw,pit);
        for(const sd of [-1,1]){const o=b.w/2-1.1;add(bx,MT.steel,mx+px*o*sd,my+3.6,mz+pz*o*sd,L,.9,.9,yaw,pit);
          add(bx,MT.dark,mx+px*o*sd,my+1.8,mz+pz*o*sd,1,3.6,1,yaw,0)}}
    }
    const nP=Math.max(2,Math.round(b.len/T/2.6));
    for(let k=1;k<nP;k++){const t=k/nP,p=P(t);
      for(const sd of [-1,1]){const o=b.w/2-3.4;add(cy,MT.concrete,p[0]+px*o*sd,(p[1]-2.6-12)/2,p[2]+pz*o*sd,2.3,p[1]-2.6+12,2.3)}
      add(bx,MT.concrete,p[0],p[1]-3.6,p[2],3,2.4,b.w*.9,yaw,0)}
    for(const t of [0,1]){const p=P(t);add(bx,MT.concrete,p[0],p[1]-3,p[2],6,6,b.w+3,yaw,0)}
  }
  bake(grp);grp.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}});world.add(grp);
}
/* ---------- weather: night lighting, storm particles and lightning ---------- */
let WXF=1,wxPts=null,wxU=null,wxFlash=0,wxNext=8;const WXB={hemi:.5,sun:1};
const wxKind=()=>curMap.storm||(curMap.ice?'snow':curMap.dry?'sand':'rain');
Object.assign(SFX,{thunder:(t,v)=>{const d=dst(.5*(v||1),0,.7);nz(t,.08,'highpass',2200,900,.4,0,d);nz(t,3.2,'lowpass',620,32,1,.5,d);tn(t,2.2,'sine',46,22,.8,d);
  for(let i=0;i<6;i++)nz(t+.2+Math.random()*1.6,.3,'lowpass',380,60,.4,0,d)}});
function buildWeather(){
  if(wxPts){scene.remove(wxPts);wxPts.geometry.dispose();wxPts.material.dispose();wxPts=null;wxU=null}
  hemi.intensity=WXB.hemi;sun.intensity=WXB.sun;wxFlash=0;
  if(pickWx!=='storm'||!renderer)return;
  const kind=wxKind(),N=kind==='snow'?3400:kind==='sand'?4200:2800,BX=1700,BY=560,BZ=1700;
  const pos=new Float32Array(N*3),rnd=new Float32Array(N);
  for(let i=0;i<N;i++){pos[i*3]=Math.random()*BX;pos[i*3+1]=Math.random()*BY;pos[i*3+2]=Math.random()*BZ;rnd[i]=Math.random()}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('rnd',new THREE.BufferAttribute(rnd,1));
  const P={snow:{vel:[38,-70,22],col:0xffffff,size:5,op:.9,sw:16},sand:{vel:[340,-30,120],col:0xe6c48e,size:9,op:.7,sw:30},rain:{vel:[70,-950,36],col:0xc4d4e4,size:10,op:.5,sw:0}}[kind];
  wxU={uT:{value:0},uC:{value:new THREE.Vector3()},uB:{value:new THREE.Vector3(BX,BY,BZ)},uV:{value:new THREE.Vector3(...P.vel)},uS:{value:P.size*Math.min(2,renderer.getPixelRatio())},
    uCol:{value:new THREE.Color(P.col)},uOp:{value:P.op},uSw:{value:P.sw},uRain:{value:kind==='rain'?1:kind==='sand'?2:0}};
  const m=new THREE.ShaderMaterial({uniforms:wxU,transparent:true,depthWrite:false,
    vertexShader:`attribute float rnd;uniform float uT,uS,uSw;uniform vec3 uC,uB,uV;varying float vA;
      void main(){vec3 p=position+uV*uT*(.75+rnd*.5);p.x+=sin(uT*1.3+rnd*40.)*uSw;p.z+=cos(uT*1.1+rnd*30.)*uSw;
        vec3 o=uC-uB*.5;p=mod(p-o,uB)+o;vec4 mv=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mv;
        gl_PointSize=min(64.,uS*(600./max(1.,-mv.z))*(.6+rnd*.8));
        float e=min(min(p.x-o.x,o.x+uB.x-p.x),min(p.z-o.z,o.z+uB.z-p.z));vA=clamp(e/160.,0.,1.)*clamp((p.y-o.y)/50.,0.,1.);}`,
    fragmentShader:`uniform vec3 uCol;uniform float uOp,uRain;varying float vA;
      void main(){vec2 c=gl_PointCoord-.5;float a=uRain>1.5?(1.-smoothstep(.15,.5,abs(c.x)))*(1.-smoothstep(.03,.1,abs(c.y))):uRain>.5?(1.-smoothstep(.03,.08,abs(c.x)))*(1.-smoothstep(.25,.5,abs(c.y))):1.-smoothstep(.15,.5,length(c));
        a*=uOp*vA;if(a<.01)discard;gl_FragColor=vec4(uCol,a);}`});
  wxPts=new THREE.Points(g,m);wxPts.frustumCulled=false;wxPts.renderOrder=20;scene.add(wxPts);
}
function updWeather(dt){
  if(!wxU)return;
  wxU.uT.value+=dt;wxU.uC.value.set(cam.x,camH+250,cam.y);
  if(wxKind()!=='rain')return;
  wxNext-=dt;if(wxNext<=0){wxNext=7+Math.random()*12;wxFlash=1;const v=.5+Math.random()*.5;setTimeout(()=>sfx('thunder'),300+Math.random()*1400)}
  if(wxFlash>0){wxFlash=Math.max(0,wxFlash-dt*2.6);const f=wxFlash*(wxFlash>.55||(wxFlash>.25&&wxFlash<.4)?1:.25);hemi.intensity=WXB.hemi*(1+f*2.6);sun.intensity=WXB.sun*(1+f*1.2)}
}

/* how much of the sky's light the models mirror: less at night and in a storm */
let WXE=1;
let envDone=false;
function makeEnv(){
  if(envDone||!renderer)return;envDone=true;
  try{const pm=new THREE.PMREMGenerator(renderer),es=new THREE.Scene(),geo=new THREE.SphereGeometry(100,32,16),p=geo.attributes.position,col=new Float32Array(p.count*3);
    for(let i=0;i<p.count;i++){const y=p.getY(i)/100,t=Math.max(0,y),g=Math.max(0,-y);col[i*3]=.55+.25*t-.4*g;col[i*3+1]=.56+.3*t-.42*g;col[i*3+2]=.55+.42*t-.44*g}
    geo.setAttribute('color',new THREE.BufferAttribute(col,3));es.add(new THREE.Mesh(geo,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide})));
    const sm=new THREE.Mesh(new THREE.SphereGeometry(10,12,8),new THREE.MeshBasicMaterial({color:0xffffff}));sm.position.set(-45,60,35);es.add(sm);
    scene.environment=pm.fromScene(es,.03).texture;pm.dispose()}catch(e){}
}
function applyBiome(){
  if(MT.found){const d=curMap.dirt;MT.found.color.setRGB(d[0]/255*.62,d[1]/255*.62,d[2]/255*.62)}
  makeEnv();
  const M=curMap,hz=new THREE.Color(M.ga[0]/255,M.ga[1]/255,M.ga[2]/255).lerp(new THREE.Color(M.hemi[0]),.38).multiplyScalar(.66);
  scene.background.copy(hz);scene.fog.color.copy(hz);if(outPlane)outPlane.material.color.copy(hz);
  hemi.color.setHex(M.hemi[0]);hemi.groundColor.setHex(M.hemi[1]);hemi.intensity=M.hemi[2]*.56;sun.color.setHex(M.sun[0]);sun.intensity=M.sun[1]*1.24;CFT.value.set(...M.fogT);
  WXE=pickWx==='night'?.5:pickWx==='storm'?.8:1;if(typeof ART!=='undefined')for(const k in ART.mats){const m=ART.mats[k];m.envMapIntensity=artEnv(m.userData.art.s)}GU.uGNi.value=pickWx==='night'?1:pickWx==='storm'?.4:0;
  WXF=1;renderer.toneMappingExposure=1.27;if(crysM)crysM.material.emissiveIntensity=.52;
  if(pickWx==='night'){hz.lerp(new THREE.Color(0x0e1a30),.72).multiplyScalar(.55);hemi.color.lerp(new THREE.Color(0x6f88c8),.75);hemi.groundColor.multiplyScalar(.4);hemi.intensity*=.66;
    sun.color.setHex(0xa8bcff);sun.intensity*=.50;CFT.value.set(.82,.9,1.15,.34);renderer.toneMappingExposure=1.08;if(crysM)crysM.material.emissiveIntensity=.60;WXF=.9}
  else if(pickWx==='storm'){const k=wxKind(),tc=new THREE.Color(k==='snow'?0xc8d2dc:k==='sand'?0xb08a5c:0x6a7682);hz.lerp(tc,.62);
    hemi.intensity*=.85;sun.intensity*=k==='sand'?.62:.45;hemi.color.lerp(tc,.3);WXF=k==='rain'?.6:k==='sand'?.46:.52}
  {const v=document.getElementById('wxVeil');if(v)v.className=pickWx==='storm'?'wx-'+wxKind():pickWx==='night'?'wx-night':''}
  scene.background.copy(hz);scene.fog.color.copy(hz);if(outPlane)outPlane.material.color.copy(hz);
  WXB.hemi=hemi.intensity;WXB.sun=sun.intensity;
  RFL.uSkyC.value.copy(hz).lerp(hemi.color,.55).multiplyScalar(pickWx==='night'?.55:pickWx==='storm'?.8:1);
  shadeBiome();if(typeof postGrade==='function')postGrade();
}
function clearDetail(b){
  /* the slab under a building reaches a little beyond its walls */
  const q=boxB(b);for(const c of scat)for(let i=0;i<c.n;i++){const p=c.at(i),[x,z]=boxLoc(q,p[0],p[1]);if(Math.abs(x)<q.hw+13&&Math.abs(z)<q.hh+13)c.set(i,zeroM)}
}
/* crystal fields: only tiles whose remembered amount changed are rewritten */
function refreshInst(){
  if(!crysM||!cryMem)return;
  if(!crysLast||crysLast.length!==cryMem.length)crysLast=new Int16Array(cryMem.length).fill(-1);
  let n=0;
  for(const i of crysList){
    const a=cryMem[i],q=a<=0?0:Math.ceil(a/20);
    if(crysLast[i]===q){n+=CPER;continue}crysLast[i]=q;groundTib(i,Math.min(1,a/(cryMax?cryMax[i]||700:700)*1.3));
    /* shards disappear one by one as the tile is mined, the big centre crystal last */
    const f=Math.min(1,a/(cryMax?cryMax[i]||700:700)),shown=a<=0?0:Math.max(1,Math.ceil(CPER*f));
    for(let k=0;k<CPER;k++,n++)crysM.set(n,k>=shown?zeroM:crysMat(i,k,a,_m));
  }
}
function clampCam(){cam.x=Math.max(0,Math.min(WW,cam.x));cam.y=Math.max(0,Math.min(WH,cam.y))}
let camH=0;
/* the sun's offset from what it looks at, and the axes of its shadow map */
const SUN_O=new THREE.Vector3(-392,560,318),SUN_R=new THREE.Vector3(0,1,0).cross(SUN_O).normalize(),SUN_U=SUN_O.clone().cross(SUN_R).normalize();
function updateCamera(){
  const pi=camPitch(camDist),cp=Math.cos(pi),sp=Math.sin(pi);camH+=(hAt(cam.x,cam.y)-camH)*.15;
  camera.position.set(cam.x+Math.sin(yaw)*camDist*cp,camDist*sp+camH,cam.y+Math.cos(yaw)*camDist*cp);
  camera.lookAt(cam.x,camH,cam.y);if(fxQuake>0){const q=fxQuake*camDist/325,t=fxClock*38;camera.position.x+=Math.sin(t*1.13)*q;camera.position.y+=Math.sin(t*1.71+1)*q*.7;camera.position.z+=Math.sin(t*.93+2)*q}
  scene.fog.near=camDist*1.7*WXF;scene.fog.far=(camDist*4.2+700)*WXF;camera.aspect=W/H;
  /* desktop: centre the 3D view in the area left of the command sidebar */
  if(DESK&&state!=='menu')camera.setViewOffset(W,H,sideW()/2,0,W,H);else if(camera.view&&camera.view.enabled)camera.clearViewOffset();
  camera.updateProjectionMatrix();camera.updateMatrixWorld();
  {const sc=sun.shadow.camera,k=.3839*camera.aspect,fz=camDist*(sp/Math.tan(pi-.3665)-cp),fx=Math.hypot(camDist*sp,fz+camDist*cp)*.95*k,se=Math.max(240,Math.ceil(Math.hypot(fz,fx)*1.04/40)*40);if(sc.right!==se){sc.left=sc.bottom=-se;sc.right=sc.top=se;sc.far=Math.max(2400,se*3);sc.updateProjectionMatrix()}}
  /* the shadow map moves in whole texels, so shadow edges stay still while the camera scrolls */
  const sc=sun.shadow.camera,tx=(sc.right-sc.left)/sun.shadow.mapSize.x,p=_v3.set(cam.x,camH,cam.y),a=p.dot(SUN_R),b=p.dot(SUN_U);
  p.addScaledVector(SUN_R,Math.floor(a/tx)*tx-a).addScaledVector(SUN_U,Math.floor(b/tx)*tx-b);
  sun.position.copy(p).add(SUN_O);sun.target.position.copy(p);sun.target.updateMatrixWorld();
  CFX.uCfPen.value=softSun()?.07*(sc.far-sc.near)/(sc.right-sc.left):0;
}
const dying=[],debris=[];
/* splinters: four crooked pieces, bent plates and broken beams */
const DG=[[.9,.22,1.1],[1.5,.16,.5],[.7,.6,.8],[1.7,.24,.22]].map((d,k)=>{const g=new THREE.BoxGeometry(d[0],d[1],d[2],2,1,1),p=g.attributes.position;
  for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),h=(a,b)=>{const q=Math.sin((Math.round(x*50)*12.9+Math.round(y*50)*78.2+Math.round(z*50)*37.7+k*11)*a)*43758.5;return (q-Math.floor(q)-.5)*b};
    p.setXYZ(i,x+h(.13,.36),y+h(.17,.22)+Math.abs(x)*(k<2?.28:.1),z+h(.23,.34))}
  const f=g.toNonIndexed();f.computeVertexNormals();return f});
function spawnDebris(x,y,z,n,sp,size,mats){
  for(let i=0;i<n&&debris.length<160;i++){
    const m=new THREE.Mesh(DG[(vr()*4)|0],mats[(vr()*mats.length)|0]),sz=size*(.45+vr()*vr()*1.3);
    m.scale.set(sz,sz,sz);m.position.set(x+(vr()-.5)*size,y,z+(vr()-.5)*size);m.castShadow=true;world.add(m);
    const a=vr()*6.28,v=sp*(.4+vr()*.8);
    debris.push({m,vx:Math.cos(a)*v,vz:Math.sin(a)*v,vy:sp*(.8+vr()*1.2),rx:(vr()-.5)*18,rz:(vr()-.5)*18,life:3.5+vr()*3,sz,hot:sz>1.6&&vr()<.34?.6+vr()*.5:0});
  }
}
function updDebris(dt){
  for(let i=debris.length-1;i>=0;i--){
    const d=debris[i],m=d.m;d.vy-=520*dt;m.position.x+=d.vx*dt;m.position.y+=d.vy*dt;m.position.z+=d.vz*dt;
    const gy=hAt(m.position.x,m.position.z)+d.sz*.3;
    if(m.position.y<gy){m.position.y=gy;d.vy=d.vy<-40?-d.vy*.3:0;d.vx*=.6;d.vz*=.6;d.rx*=.5;d.rz*=.5}
    m.rotation.x+=d.rx*dt;m.rotation.z+=d.rz*dt;d.life-=dt;
    /* some pieces burn and draw a trail of smoke behind them */
    if(d.hot>0&&fxOn()){d.hot-=dt;if(vr()<dt*34)fxSmoke(m.position.x,m.position.y,m.position.z,d.sz*.45,.8+vr()*.5,.16,.55,{vx:0,vz:0,vy:5,s1:d.sz*1.7+1.5});if(d.vy>-160)fxNow.push(fxGlow(m.position.x,m.position.y,m.position.z,d.sz*.8+.6,[1,.45,.12],1.5*Math.min(1,d.hot*2.5)))}
    if(d.life<0){m.scale.multiplyScalar(.9);if(m.scale.x<.3){world.remove(m);debris.splice(i,1)}}
  }
}
/* burnt copy of a material: same shader (no new compile), darkened, lights out */
const burntCache=new Map(),RUBBLE_T=40,_noE=[0,1,2,3,4,5].map(()=>new THREE.Color(0,0,0)),_ash=new THREE.Color(.16,.15,.14);
function burnt(m){
  if(!m)return MT.char;if(Array.isArray(m))return m.map(burnt);{const a=m.userData&&m.userData.art;if(a)return artMat(a.key,a.s,{pow:0,dmg:1})}let b=burntCache.get(m);if(b)return b;
  b=m.clone();b.onBeforeCompile=m.onBeforeCompile;b.customProgramCacheKey=m.customProgramCacheKey;
  if(b.color)b.color.lerp(_ash,.55).multiplyScalar(.5);if(b.emissive)b.emissive.setRGB(0,0,0);if('emissiveIntensity' in b)b.emissiveIntensity=0;
  /* merged meshes carry team colour / glow per vertex: wash those out too (same shader, own uniforms) */
  if(String(m.customProgramCacheKey&&m.customProgramCacheKey()).startsWith('uber')){const ob=m.onBeforeCompile;b.onBeforeCompile=sh=>{ob(sh);sh.uniforms.uPulse={value:0};sh.uniforms.uFE={value:_noE};
    sh.uniforms.uFC={value:sh.uniforms.uFC.value.map(c=>c.clone().lerp(_ash,.7))}}}
  b.userData={...m.userData,burnt:true};burntCache.set(m,b);return b;
}
/* a destroyed building keeps its own model: burnt, sagging, a few pieces knocked askew. */
function bldRubble(r,d){
  const g=r.g;g.traverse(o=>{if(o.isMesh)o.material=burnt(o.material)});
  const h=(BTOP[d.type]||40);d.sink=h*.3;d.rx=(vr()<.5?-1:1)*(.05+vr()*.07);d.rz=(vr()-.5)*.16;
  /* knock some of the smaller parts (chimneys, dishes, tanks, cranes...) out of line */
  const box=new THREE.Box3(),kids=[...g.children],sz=kids.map(o=>box.setFromObject(o).getSize(new THREE.Vector3()).length()),big=Math.max(1,...sz);
  d.parts=[];kids.forEach((o,i)=>{if(sz[i]>big*.6||vr()<.3)return;d.parts.push({o,r0x:o.rotation.x,r0z:o.rotation.z,y0:o.position.y,rx:(vr()<.5?-1:1)*(.25+vr()*.45),rz:(vr()-.5)*.6,dy:h*(.1+vr()*.25)})});
}
function startDeath(r){
  const e=r.e;if(r.con&&!(e.sold&&r.g.visible))conOff(r);if(r.sq&&!e.silent&&r.g.visible)sqDeath(r);if(e.silent||r.sq){entGroup.remove(r.g);return}
  if(!r.g.visible){entGroup.remove(r.g);return}
  if(e.sold){const p=r.con?r.con.U.uCon.value.x:1;if(r.con||conOn(r,e))r.dusty=0;dying.push({g:r.g,e,t:0,k:'b',sold:true,y0:r.g.position.y,r,p});return}
  {const dl=[];r.g.traverse(o=>{if(o.name==='dome')dl.push(o)});for(const o of dl)o.parent.remove(o)}
  const d={g:r.g,e,t:0,k:e.k,type:e.type,fall:vr()<.5?1:-1,tilt:(vr()-.5)*.35,tur:null,y0:r.g.position.y,x0:r.g.position.x,z0:r.g.position.z};
  if(e.k==='b'){bldRubble(r,d);groundBurn(e.x,e.y,Math.max(e.w,e.h)*T*.78,.9)}else r.g.traverse(o=>{if(!o.isMesh)return;const a=o.isSkinnedMesh&&o.material.userData.art;o.material=a?artMat(a.key,a.s,{pow:0,dmg:.4}):r.g.userData.art&&o.name!=='bin'?burnt(o.material):MT.char});
  if(r.shinL)d.r=r;
  if(e.air&&e.alt>8){d.air=true;const sp=(e.v||0)*.7;d.vx=Math.cos(e.ang)*sp;d.vz=Math.sin(e.ang)*sp;d.vy=0;d.spin=(vr()-.5)*5;d.roll=(vr()<.5?-1:1)*(1.5+vr());dying.push(d);return}
  if(e.k==='u'){
    if(UDEF[e.type].armor!=='inf'){d.veh=true;d.pit=r.pit||0;const R=UDEF[e.type].r;
      if(!e.air)groundBurn(e.x,e.y,R*2.8,.6);
      if(r.turret){const t=r.turret;entGroup.attach(t);d.tur={m:t,vx:(vr()-.5)*40,vz:(vr()-.5)*40,vy:115+vr()*50,sp:(vr()-.5)*10}}
      spawnDebris(e.x,d.y0+R*.7,e.y,10,118,R*.34,[MT.char,MT.char,burnt(MT.steel),burnt(TD[sides[e.side].col]||MT.gun)]);
    }else spawnDebris(e.x,d.y0+3,e.y,3,50,1.3,[MT.char,MT.skin]);
  }else{
    spawnDebris(e.x,d.y0+20,e.y,12+e.w*e.h*2,170,5.2,[burnt(MT.plate2),burnt(MT.steel),MT.char,burnt(TD[sides[e.side].col]||MT.gun)]);
  }
  dying.push(d);
}
function updDying(dt){
  for(let i=dying.length-1;i>=0;i--){
    const d=dying[i],g=d.g;d.t+=dt;
    const rm=()=>{entGroup.remove(g);if(d.r)artFree(g);if(d.tur)entGroup.remove(d.tur.m);dying.splice(i,1)};
    if(d.air){const gy=gV(g.position.x,g.position.z);
      if(!d.down){d.vy-=260*dt;g.position.x+=d.vx*dt;g.position.y+=d.vy*dt;g.position.z+=d.vz*dt;g.rotation.y+=d.spin*dt;g.rotation.x+=d.roll*dt*.6;g.rotation.z-=dt*.5;
        fxBurn(g.position.x,g.position.y,g.position.z,8,d.e.id,1);if(vr()<dt*30)fxs.push({t:'smoke',x:g.position.x,y:g.position.z,h:g.position.y-gy,age:0,life:1.2,r:5});
        if(g.position.y<=gy+2){d.down=d.t;g.position.y=gy+2;fxs.push({t:'boom',x:g.position.x,y:g.position.z,age:0,life:.7,r:24});fxs.push({t:'smoke',x:g.position.x,y:g.position.z,age:0,life:2,r:13});sfx('boomSmall',g.position.x,g.position.z);
          spawnDebris(g.position.x,gy+5,g.position.z,7,100,3.2,[MT.char,MT.steel])}}
      else{{const a=Math.min(1,Math.max(0,(6-d.t+d.down)/2));if(a>0){fxBurn(g.position.x,g.position.y+2,g.position.z+2,11,d.e.id,a);fxBurn(g.position.x-7,g.position.y+1.5,g.position.z,7,d.e.id+1,a)}}if(d.t-d.down<4&&vr()<dt*6)fxs.push({t:'smoke',x:g.position.x,y:g.position.z,age:0,life:1.2,r:6});if(d.t-d.down>5)g.position.y-=dt*5;if(d.t-d.down>8||d.t>14)rm()}
      continue}
    if(d.k==='u'){
      if(d.veh){const R=UDEF[d.type].r;
        g.rotation.z=(d.pit||0)+d.tilt*Math.min(1,d.t*3);
        if(d.tur){const t=d.tur,m=t.m,gy=hAt(m.position.x,m.position.z)+R*.5;t.vy-=360*dt;
          if(m.position.y>gy||t.vy>0){m.position.x+=t.vx*dt;m.position.y+=t.vy*dt;m.position.z+=t.vz*dt;m.rotation.y+=t.sp*dt}else m.position.y=gy}
        if(d.t<9){const a=Math.min(1,d.t*3,(9-d.t)/3);fxBurn(d.e.x-R*.2,d.y0+R*.45,d.e.y+R*.3,R*1.8,d.e.id,a);fxBurn(d.e.x+R*.8,d.y0+R*.4,d.e.y-R*.3,R*1.15,d.e.id+1,a);fxFireLight(d.e.x,d.y0+R*1.8,d.e.y+R*.6,R*8.5,.42*a,d.e.id);if(d.tur&&d.tur.vy<0&&d.t<6)fxBurn(d.tur.m.position.x,d.tur.m.position.y-R*.35,d.tur.m.position.z,R*.6,d.e.id+2,a)}
        if(d.t<8&&vr()<dt*7)fxs.push({t:'smoke',x:d.e.x+(vr()-.5)*R,y:d.e.y+(vr()-.5)*R,h:R*.9,age:0,life:1.1,r:R*.55});
        if(d.t>9)g.position.y-=dt*6;
        if(d.t>12)rm();
      }else{
        const fk=Math.min(1,d.t/.32),fs=fk*fk*(3-2*fk);g.rotation.z=d.fall*fs*1.45;
        /* a soldier goes limp while falling */
        if(d.r){const q=d.r;q.legL.rotation.z=.55*fs;q.shinL.rotation.z=-.9*fs;q.legR.rotation.z=-.2*fs;q.shinR.rotation.z=-.35*fs;if(q.gun)q.gun.rotation.z=(d.fall>0?.7:-.5)*fs;if(d.t<=2)g.position.y=d.y0+fs*2.4}
        if(d.t>2)g.position.y-=dt*4;
        if(d.t>4)rm();
      }
    }else if(d.sold){
      if(d.r.con){const p=d.p-d.t/conDur(d.e)*1.7;conStep(d.r,d.e,p,true);if(p<=0){conOff(d.r);rm()}}
      else{g.position.y=d.y0-d.t*d.t*9;g.scale.y=Math.max(.05,1-d.t*.35);if(d.t>2.6)rm()}
    }else{
      /* the building itself sags, leans and loses pieces, then stays as a burnt shell before sinking away */
      if(d.t<RUBBLE_T&&(d.chk=(d.chk||0)-dt)<=0){d.chk=.5;const o=d.e;if(blds.some(b=>!b.dead&&b!==o&&boxHit(boxB(b),boxB(o),1)))d.t=RUBBLE_T}
      const k=Math.min(1,d.t/1.6),s=k*k*(3-2*k),sh=(1-k)*3.5;
      g.position.set(d.x0+(vr()-.5)*sh,d.y0-d.sink*s-(d.t>RUBBLE_T?(d.t-RUBBLE_T)*5:0),d.z0+(vr()-.5)*sh);
      g.rotation.x=d.rx*s;g.rotation.z=d.rz*s;g.scale.y=1-.36*s;
      for(const p of d.parts){p.o.rotation.x=p.r0x+p.rx*s;p.o.rotation.z=p.r0z+p.rz*s;p.o.position.y=p.y0-p.dy*s}
      if(d.t<RUBBLE_T){const o=d.e,a=Math.min(1,d.t*2,(RUBBLE_T-d.t)/5),n=o.w*o.h>4?5:o.w*o.h>1?3:1,H=(BTOP[d.type]||40)*.34;
        for(let i=0;i<n;i++){const u=((o.id*.618+i*.382)%1-.5)*.72,v=(i+.5)/n-.5,p=refLocal(o,u*BDEF[d.type].w*T,v*BDEF[d.type].h*T*.8);fxBurn(p.x,d.y0+H*(.35+((i*.71+o.id*.37)%1)*.7)-d.sink*s*.3,p.y,12+((i*.53+o.id*.29)%1)*9,o.id+i,a)}
        if(n>1)fxFireLight(d.x0,d.y0+30,d.z0,o.w*T*1.9,.55*a,o.id)}
      if(d.t<RUBBLE_T-2&&vr()<dt*(d.t<3?10:4))fxs.push({t:'smoke',x:d.e.x+(vr()-.5)*d.e.w*T*.6,y:d.e.y+(vr()-.5)*d.e.h*T*.6,h:14,age:0,life:1.6,r:d.t<6?12:9});
      if(d.t>RUBBLE_T+4)rm();
    }
  }
}
/* soft contact shadows under units and buildings: one instanced set of quads */
let aoM=null,aoN=0;const AO_MAX=1600;
function aoInit(){const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);
  g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(.5,'rgba(0,0,0,.6)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,64,64);
  aoM=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false,color:0x000000,opacity:.42,fog:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),AO_MAX);
  aoM.frustumCulled=false;aoM.renderOrder=1;aoM.count=0;scene.add(aoM)}
/* pit, rol: how the ground under it slopes, see slopeAt */
const _eS=new THREE.Euler(0,0,0,'YZX');
function aoAdd(x,y,z,sx,sz,ang,pit,rol){if(aoN>=AO_MAX)return;_q.setFromEuler(_eS.set(rol||0,ang||0,pit||0));_m.compose(_p.set(x,y,z),_q,_s.set(sx,1,sz));aoM.setMatrixAt(aoN++,_m)}
/* aircraft: altitude, banking into turns, nose-down when a gunship moves, spinning rotors, gear and bombs shown as needed */
function syncAir(r,e,mv,now){
  const ud=UDEF[e.type],gy=gH(e.x,e.y),bomber=e.type==='bomber';let base=gy;
  const h=e.home;if(h&&!h.dead&&Math.hypot(e.x-h.x,e.y-h.y)<T*2.6)base=Math.max(gy,footY(h)+1.1);
  const fl=Math.min(1,e.alt/24),y=Math.max(base+e.alt,MESA?mesaUp(e.x,e.y)+24:-1e9)+(bomber?0:Math.sin(now*2.2+e.id)*1.3*fl);
  r.g.position.set(e.x,y,e.y);r.g.rotation.y=-e.ang;
  const da=r.pa===undefined?0:angd(r.pa,e.ang),rate=fdt>0?da/fdt:0;r.pa=e.ang;
  const spd=fdt>0?mv/fdt:0,k=Math.min(1,fdt*4);
  r.bank=(r.bank||0)+(Math.max(-.75,Math.min(.75,rate*(bomber?.42:.3)))*fl-(r.bank||0))*k;
  const dAlt=r.palt===undefined?0:(e.alt-r.palt)/Math.max(fdt,1e-3);r.palt=e.alt;
  const pt=bomber?Math.max(-.25,Math.min(.25,dAlt*.006)):-Math.min(.26,spd/ud.speed*.24)*fl;
  r.pitch=(r.pitch||0)+(pt-(r.pitch||0))*k;
  if(r.air){r.air.rotation.order='YZX';r.air.rotation.x=r.bank;r.air.rotation.z=r.pitch}
  const spin=bomber?0:(e.alt>2||state==='play'?28:6);if(r.rotL){r.rotL.rotation.y+=fdt*spin;r.rotR.rotation.y-=fdt*spin}
  if(r.bombs)r.bombs.visible=e.ammo>0;if(r.gear)r.gear.visible=e.alt<22;
  {const d=ud.r*2.6*(1-.45*fl);aoAdd(e.x,gV(e.x,e.y)+.6,e.y,d*1.4,d,-e.ang)}
  if(state==='play'&&fdt>0&&e.alt>1&&e.alt<26&&vr()<fdt*10)fxs.push({t:'dust',x:e.x+(vr()-.5)*20,y:e.y+(vr()-.5)*20,h:1,age:0,life:.9,r:6});
  if(state==='play'&&bomber&&fl>.5&&vr()<fdt*14){const c=Math.cos(e.ang),s=Math.sin(e.ang);fxs.push({t:'puff',x:e.x-c*27,y:e.y-s*27,h:y-gy+6,age:0,life:.5,r:2.2})}
}
/* how a vehicle with half length L and half width W lies on the ground: r.pit nose up, r.rol left side up, and the height of its middle.
   A step that no vehicle could stand on (the edge of a bridge, a cliff beside the road) counts as level */
function slopeAt(r,x,z,ang,L,W){
  const c=Math.cos(ang),s=Math.sin(ang),y=gH(x,z),at=(a,b,q)=>{const h=gH(x+a,z+b);return Math.abs(h-y)>q*.8?y:h},f=at(c*L,s*L,L),b=at(-c*L,-s*L,L),l=at(s*W,-c*W,W),q=at(-s*W,c*W,W),k=r.pit===undefined?1:Math.min(1,fdt*8);
  r.pit=(r.pit||0)+(Math.atan2(f-b,2*L)-(r.pit||0))*k;r.rol=(r.rol||0)+(Math.atan2(l-q,2*W)-(r.rol||0))*k;return Math.max(y,(f+b)/2)}
function syncEntities(){
  const alive=new Set();if(!aoM&&renderer)aoInit();aoN=0;
  sqBegin();sqFallen(fdt);updDying(fdt);updDebris(fdt);
  {const pv=.8+.2*Math.sin(performance.now()/380);for(const m of TG)m.emissiveIntensity=pv;if(typeof UB_PULSE!=='undefined')UB_PULSE.value=pv}
  for(const e of units){
    alive.add(e.id);let r=ents.get(e.id);if(!r){r=modelUnit(e);ents.set(e.id,r);entGroup.add(r.g)}
    const v=seenBy0(e);r.g.visible=v;if(!v){if(r.sq)r.men.length=0;continue}
    const ud=UDEF[e.type],now=performance.now()/1000,inf=ud.armor==='inf';if(r.sq){sqSync(r,e,now);continue}
    const mv=r.px===undefined?0:Math.hypot(e.x-r.px,e.y-r.py);r.px=e.x;r.py=e.y;
    const moving=fdt>0&&mv/fdt>6;r.mf=(r.mf||0)+((moving?1:0)-(r.mf||0))*Math.min(1,fdt*8);r.ph=(r.ph||0)+mv*.3;
    if(r.c0!==undefined&&e.cool>r.c0+.05)r.rc=1;r.c0=e.cool;r.rc=Math.max(0,(r.rc||0)-fdt*5);
    if(e.air){syncAir(r,e,mv,now);continue}
    const hover=r.hov;let y=inf?gH(e.x,e.y):slopeAt(r,e.x,e.y,e.ang,ud.r*1.3,ud.r*.8);const gy=y;
    {const LB=e.docked&&e.ref&&!e.ref.dead?e.ref:(e.exitT>0&&e.exitB&&!e.exitB.dead?e.exitB:null);
      if(LB){const lz=refLz(LB,e.x,e.y),ed=BDEF[LB.type].h*T/2,lift=(LB.type==='barracks'?.5:.3)*Math.max(0,Math.min(1,(ed+5-lz)/6));if(footY(LB)+lift>y){y=footY(LB)+lift;r.pit*=.5;r.rol*=.5}}}
    if(inf){y+=Math.abs(Math.sin(r.ph))*.7*r.mf;if(r.shinL)artWalk(r,r.ph,r.mf,now);else if(r.legL){const sw=Math.sin(r.ph)*.75*r.mf;r.legL.rotation.z=sw;r.legR.rotation.z=-sw}if(r.gun){if(!r.gx0)r.gx0=r.gun.position.x+1e-4;r.gun.position.x=r.gx0-r.rc*1.4}}
    else if(hover)y+=.9+Math.sin(now*2.1+e.id)*.7;
    else{y+=Math.sin(r.ph*3)*.22*r.mf;if(e.type==='buggy')y+=Math.abs(Math.sin(r.ph*1.7))*.7*r.mf}
    r.g.position.set(e.x,y,e.y);
    {const d=ud.r*(inf?2.2:2.9);if(!e.cloaked)aoAdd(e.x,gy+.6,e.y,d*(inf?1:1.3),d,-e.ang,r.pit,r.rol)}
    if(!inf&&r.mf>.3)crushAt(e.x,e.y,ud.r*.75);
    if(!inf)r.g.rotation.order='YZX';r.g.rotation.y=-(inf||(!r.turret&&e.type!=="harv")?e.tang:e.ang);
    /* a shot rocks the hull away from where the gun points */
    const rk=r.rc*.04,da=e.tang-e.ang;r.g.rotation.z=(inf?0:r.pit+rk*Math.cos(da))+(hover?Math.sin(now*1.7+e.id)*.03:0);r.g.rotation.x=inf?0:r.rol-rk*Math.sin(da);
    if(r.turret){r.turret.rotation.y=-angd(e.ang,e.tang);r.turret.position.x=r.tx0-r.rc*2.2}
    if(!inf&&!hover&&state==='play'&&r.mf>.5&&vr()<fdt*5)fxs.push({t:'dust',x:e.x-Math.cos(e.ang)*ud.r*1.3,y:e.y-Math.sin(e.ang)*ud.r*1.3,h:1.5,age:0,life:1,r:ud.r*.48});
    if(!inf&&state==='play')fxHurt(e,r,y+(UTOP[e.type]||16)*.55);
    if(r.cm){const op=e.cloaked?.32+.06*Math.sin(now*6):1;for(const m of r.cm){m.opacity=op;m.depthWrite=op>.9}}
    if(r.roll){if(e.cargo>(r.cg||0)+.01)r.rl=.6;r.cg=e.cargo;r.rl=Math.max(0,(r.rl||0)-fdt);r.roll.rotation.z-=fdt*(r.rl>0?9:r.mf*3)}
    if(r.bin){const f=e.cargo/UDEF.harv.cap;if(r.bin.userData.heap){r.bin.visible=f>0;r.bin.scale.y=.6+f*5.2;r.bin.position.y=9.6+f*2.4}else{r.bin.scale.y=.01+f*7;r.bin.position.y=12.6+f*3.5}}
  }
  for(const e of blds){
    alive.add(e.id);let r=ents.get(e.id);
    if(!r){r=modelBld(e);const fy=footY(e);r.g.position.set(e.x,fy,e.y);r.g.rotation.y=-(e.rot||0)*Math.PI/2;ents.set(e.id,r);entGroup.add(r.g)}
    const v=e.side===ME||visNow(e);r.g.visible=v;if(!v)continue;if(!r.pad){r.pad=1;groundPad(e)}
    aoAdd(e.x,footY(e)+.5,e.y,BDEF[e.type].w*T*1.22,BDEF[e.type].h*T*1.22,-(e.rot||0)*Math.PI/2);
    const con=e.born!=null&&conSync(r,e);
    /* the turret sits in the building's rotated frame: take the placement rotation out so the barrel faces the target */
    if(r.turret)r.turret.rotation.y=-e.tang+(e.rot||0)*Math.PI/2;
    if(r.crane){const busy=sides[e.side]&&sides[e.side].q.b.length&&!sides[e.side].low;r.cph+=fdt*(busy?1.6:.35);r.crane.rotation.y=-.25+Math.sin(r.cph)*(busy?.33:.12)}
    if(r.fans.length&&!(sides[e.side]&&sides[e.side].low))for(const fn of r.fans)fn.rotation.y+=fdt*9;
    if(r.doors.length){if(e.doorT>0)e.doorT-=fdt;const t2=e.doorT>0?e.doorT:0,op=Math.max(0,Math.min(1,(2.4-t2)/.4,t2/.5));
      r.doors.forEach((d,i)=>{const o=(r.doors.length<2||i===(e.doorI||0))?op:0;d.scale.y=1-.9*o})}
    if(r.domes.length&&!con){const on=!(sides[e.side]||{}).low;e.sfl=Math.max(0,(e.sfl||0)-fdt);for(const d of r.domes){d.visible=on;if(d.geometry.type==='SphereGeometry')d.material.opacity=.11+e.sfl*.5+.03*Math.sin(performance.now()/500)}}
    if(r.dish&&e.side>=0)r.dish.rotation.y+=fdt*.7;if(r.spin)r.spin.rotation.y+=fdt*(e.side>=0?1.4:.4);
    for(const gm of r.glow){gm.color.setHex((sides[e.side]||{}).low?0x7a2a20:0xffc94a);gm.emissive.setHex((sides[e.side]||{}).low?0x301008:0xffa020)}
    if(r.g.userData.art&&!con){const hp=e.hp/e.mhp;artState(r,0,(sides[e.side]||{}).low?.12:1,hp<.3?.9:hp<.6?.5:0)}
    if(state==='play'&&e.hp<e.mhp*.5)fxHurtB(e,r);
    const stm=r.g.userData.steam;
    if(state==='play'&&fdt>0&&stm&&stm.length&&!con&&vr()<fdt*1.6){const sp=stm[(vr()*stm.length)|0];_v3.set(sp[0],sp[1],sp[2]);r.g.localToWorld(_v3);fxs.push({t:'steam',x:_v3.x,y:_v3.z,h:_v3.y-hAt(_v3.x,_v3.z),age:0,life:2.4,r:6})}
  }
  sqEnd();if(aoM){aoM.count=aoN;aoM.instanceMatrix.needsUpdate=true}
  for(const [id,r] of ents)if(!alive.has(id)){ents.delete(id);startDeath(r)}
  for(const [id,m] of memB){
    let g=memG.get(id);
    if(!g){g=fromTmpl('b:'+m.type+':'+skinOf(m.side),()=>buildBld(m.type,skinOf(m.side)));g.position.set(m.x,footY(m),m.y);g.rotation.y=-m.rot*Math.PI/2;memG.set(id,g);entGroup.add(g)}
    g.visible=!visNow(m);
  }
}
/* buildings settle into the ground: halfway between the lowest and highest point under them */
function footY(e){const x0=e.tx*T,z0=e.ty*T,x1=(e.tx+e.w)*T,z1=(e.ty+e.h)*T,hs=[hAt(x0,z0),hAt(x1,z0),hAt(x0,z1),hAt(x1,z1),hAt(e.x,e.y)];return (Math.max(...hs)+Math.min(...hs))/2-.15}
/* projectile looks: ballistic (tracers, shells, missiles, grenades) and energy (bolts, orbs, crystal lances) */
const PG={tr:new THREE.CylinderGeometry(.5,.5,1,5).rotateZ(Math.PI/2),shell:new THREE.CylinderGeometry(.9,.9,1,6).rotateZ(Math.PI/2),
  msl:(()=>{const a=new THREE.Mesh(new THREE.CylinderGeometry(.75,.75,7,8).rotateZ(Math.PI/2)),b=new THREE.Mesh(new THREE.ConeGeometry(.75,2.2,8).rotateZ(-Math.PI/2).translate(4.6,0,0)),
    c=new THREE.Mesh(new THREE.BoxGeometry(2,.15,2.6).translate(-2.6,0,0)),e=new THREE.Mesh(new THREE.BoxGeometry(2,2.6,.15).translate(-2.6,0,0));return mergeMeshes([a,b,c,e])})(),
  gr:new THREE.SphereGeometry(1.5,8,6),orb:new THREE.SphereGeometry(2.4,10,8),bolt:new THREE.CylinderGeometry(.5,.5,1,6).rotateZ(Math.PI/2)};
const PM={tr:new THREE.MeshBasicMaterial({color:0xffd27a,fog:false}),shell:new THREE.MeshBasicMaterial({color:0xfff1b0}),msl:mat(0xd8dcd6,{metalness:.5,roughness:.4}),gr:new THREE.MeshBasicMaterial({color:0x2c3226})};
const boltMats={};
function boltMat(c){return boltMats[c]||(boltMats[c]=new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(1.15),fog:false}))}
const _dir=new THREE.Vector3(),_X=new THREE.Vector3(1,0,0);
function projLook(p){
  const w=p.wt;
  if(p.beam)return null;
  if(w==='bomb')return {g:PG.shell,m:MT.dark,s:[4.6,2.1,2.1],trail:.35};
  if(p.laser){
    if(w==='grenade'||w==='shell')return {g:PG.orb,m:boltMat(p.col),s:[.8,.8,.8],glow:7};
    if(p.loft)return {g:PG.bolt,m:boltMat(p.col),s:[12,2,2],glow:8.5,lance:true};
    if(w==='rocket')return {g:PG.bolt,m:boltMat(p.col),s:[10,1.6,1.6],glow:7.5};
    return {g:PG.bolt,m:boltMat(p.col),s:[9,1,1],glow:4.4};
  }
  if(w==='rocket'){const z=p.src&&p.src.k==='u'&&UDEF[p.src.type].armor==='inf'?.62:.95;return {g:PG.msl,m:PM.msl,s:[z,z,z],trail:true,flame:true}}
  if(w==='grenade')return {g:PG.gr,m:PM.gr,s:[.6,.6,.6],trail:.4};
  if(w==='shell')return {g:PG.shell,m:PM.shell,s:[2.8,.85,.85],trail:.5};
  if(w==='cannon'||w==='tcannon')return {g:PG.shell,m:PM.shell,s:[5.5,.75,.75],warm:4.6};
  if(w==='snipe')return {g:PG.tr,m:PM.tr,s:[18,.65,.65],warm:2.2};
  return {g:PG.tr,m:PM.tr,s:[10,.7,.7],warm:2.2};
}
function syncProj(){
  const live=new Set(projs);
  for(const p of projs){
    if(p.beam)continue;
    let V=projM.get(p);if(!V){V=projVolley(p);if(!V)continue;projM.set(p,V)}
    const t=p.tgt,rem=t?Math.hypot(t.x-p.x,t.y-p.y):0,pr=Math.min(1,Math.max(0,1-rem/p.d0));
   for(const m of V){const U=m.userData,L=U.L;
    let x=p.x+U.ox*(1-pr)+U.ex*pr,z=p.y+U.oz*(1-pr)+U.ez*pr,h=p.h0+(p.h1-p.h0)*pr+U.oh*(1-pr);
    if(p.bomb)h=p.h0*(1-pr*pr);
    if(p.wt==='shell'||p.wt==='grenade')h+=Math.sin(Math.PI*pr)*p.d0*(p.wt==='grenade'?.3:.35);
    if(p.loft){/* vertical launch: climbs almost straight up, then dives onto the target */
      const e=pr*pr*(3-2*pr);x=p.x0+(p.x-p.x0)*e;z=p.y0+(p.y-p.y0)*e;h+=Math.sin(Math.PI*Math.min(1,pr*1.15))*(55+p.d0*.3)}
    const y=h+gH(x,z);
    if(U.px!==undefined)_dir.set(x-U.px,y-U.py,z-U.pz);else _dir.set((t?t.x:x+1)-x,0,(t?t.y:z)-z);
    if(_dir.lengthSq()>.01){U.d=_dir.normalize().clone();m.quaternion.setFromUnitVectors(_X,U.d)}
    U.px=x;U.py=y;U.pz=z;m.position.set(x,y,z);
    if(fxOn()){m.visible=!L.warm;if(U.d&&vis[ti(p.x,p.y)]===2)fxShot(U,L,x,y,z,p.col,U.d)}
    else if(fdt>0&&fxs.length<500){p.n=(p.n||0)+1;
      if(L.trail&&p.n%3===0&&vr()<(L.trail===true?1:L.trail*1.5))fxs.push({t:'trail',x,y:z,hy:y,age:0,life:L.trail===true?.9:.5,r:L.trail===true?4.4:2.4});
      if(L.flame)fxs.push({t:'flame',x,y:z,hy:y,age:0,life:.06,r:3});
      if(L.glow){fxs.push({t:'glowp',x,y:z,hy:y,col:p.col,age:0,life:.16,r:L.glow});fxs.push({t:'flame',x,y:z,hy:y,age:0,life:.04,r:L.glow*.35,white:true})}
      if(L.warm)fxs.push({t:'flame',x,y:z,hy:y,age:0,life:.05,r:L.warm*.6});
    }}
  }
  for(const [p,V] of projM)if(!live.has(p)){V.forEach((m,i)=>{world.remove(m);const U=m.userData;if(i&&p.dead&&!p.tgt.dead&&fxOn()&&vis[ti(p.x,p.y)]===2)fxBoom(U.px,U.py-3,U.pz,p.wt==='rocket'?6:5,{q:.7,low:1})});projM.delete(p)}
}
/* the shot of the simulation as it is seen: a squad fires a volley, one missile or grenade for each soldier (their bullets: squad.js).
   ox, oh, oz: where the weapon is, seen from the unit's middle; ex, ez: where it lands, seen from the middle of the target */
function projVolley(p){
  const L=projLook(p);if(!L)return null;const q=p.src&&ents.get(p.src.id),men=q&&q.sq&&q.men.length?(p.wt==='rocket'||p.wt==='grenade'?q.men:q.men.slice(0,1)):[null],t=p.tgt,tq=t.k==='u'&&ents.get(t.id);
  return men.map((s,i)=>{const m=new THREE.Mesh(L.g,L.m),U=m.userData;m.scale.set(...L.s);U.L=L;U.ox=U.oz=U.oh=U.ex=U.ez=0;
    if(s){const z=sqMuzzle(p.src,s);U.ox=z.x-p.x0;U.oz=z.z-p.y0;U.oh=z.y-gH(p.x0,p.y0)-p.h0}
    if(tq&&tq.sq&&tq.men.length){const v=tq.men[(vr()*tq.men.length)|0];U.ex=v.x-t.x;U.ez=v.z-t.y}else if(i){const w=t.k==='b'?t.w*9:6;U.ex=vr1()*w;U.ez=vr1()*w}
    world.add(m);return m})}
/* energy beams without the effects of fx.js (Low graphics on old machines): an outer coloured shaft and a white core */
const beamPool=[];const beamGeo=new THREE.CylinderGeometry(1,1,1,16,1,true),_Y=new THREE.Vector3(0,1,0);
const beamVS=`varying vec3 vN,vV,vA;void main(){vec4 p=modelViewMatrix*vec4(position,1.);vN=normalMatrix*normal;vA=normalize((modelViewMatrix*vec4(0.,1.,0.,0.)).xyz);vV=-p.xyz;gl_Position=projectionMatrix*p;}`,
  beamFS=`uniform vec3 uC;uniform float uA,uH;varying vec3 vN,vV,vA;void main(){vec3 v=normalize(vV);float s=dot(vA,v),f=clamp(abs(dot(normalize(vN),v))/max(.05,sqrt(1.-s*s)),0.,1.);
 vec3 c=uC*pow(f,3.)*1.5*uH+vec3(1.)*smoothstep(.88,1.,f)*(.6+uH);gl_FragColor=vec4(min(c*uA,vec3(6.)),1.);}`;
function getBeam(i){let b=beamPool[i];if(!b){b=beamPool[i]=new THREE.Mesh(beamGeo,new THREE.ShaderMaterial({uniforms:{uC:{value:new THREE.Color()},uA:{value:1},uH:{value:1}},vertexShader:beamVS,fragmentShader:beamFS,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));b.renderOrder=9;fxGroup.add(b)}return b}
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),gr=g.createRadialGradient(32,32,0,32,32,32);gr.addColorStop(0,'rgba(255,255,255,1)');gr.addColorStop(.4,'rgba(255,255,255,.6)');gr.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=gr;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
const ringGeo=new THREE.RingGeometry(.93,1,48).rotateX(-Math.PI/2);
function getSpr(i){let s=sprPool[i];if(!s){s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,transparent:true,depthWrite:false}));fxGroup.add(s);sprPool[i]=s}return s}
function getRing(pool,i,col){let r=pool[i];if(!r){r=new THREE.Mesh(ringGeo,new THREE.MeshBasicMaterial({transparent:true,depthWrite:false,depthTest:false,color:col||0xffffff}));r.renderOrder=10;fxGroup.add(r);pool[i]=r}return r}
function syncFx(){
  let si=0,ri=0;const own=fxOn();if(own)fxSync();
  let bi=0;
  for(const f of fxs){
    if(f.age<0)continue;const k=f.age/f.life;
    if(f.t==='beam'){if(vis[ti(f.x,f.y)]!==2&&vis[ti(f.x1,f.y1)]!==2)continue;
      const q=f.src&&ents.get(f.src.id),s=q&&q.sq&&q.men[0]?f.m0||(f.m0=sqMuzzle(f.src,q.men[0])):null,x0=s?s.x:f.x,z0=s?s.z:f.y,y0=s?s.y:gH(f.x,f.y)+f.h,y1=gH(f.x1,f.y1)+f.h1;
      if(own){if(f.sd===undefined)f.sd=vr();fxBeam(x0,y0,z0,f.x1,y1,f.y1,f.w*3.1*(1+.5*Math.exp(-k*9))*(1-k*.45),fxCol(f.col),(1-k*k)*(k<.12?1.5:1),f.sd);continue}
      const bm=getBeam(bi++);_dir.set(f.x1-x0,y1-y0,f.y1-z0);const L=_dir.length();
      bm.visible=true;bm.position.set((x0+f.x1)/2,(y0+y1)/2,(z0+f.y1)/2);bm.quaternion.setFromUnitVectors(_Y,_dir.normalize());
      const w=f.w*2.3*(1-k*.5),U=bm.material.uniforms;bm.scale.set(w,L,w);U.uC.value.set(f.col);U.uA.value=1-k*k;U.uH.value=postHDR?1.7:.55;continue}
    if(f.t==='ping'){
      if(f.order){selOrd.push([f.x,f.y,k,f.col]);continue}
      const r=getRing(ringPool,ri++);r.visible=true;r.material.color.set(f.col);/* a unit under fire: only a hint, the battle speaks for itself */
      const hit=f.col==='#ff5b44';r.material.opacity=(1-k)*(hit?.26:.8);const d=6+f.r*k*(hit?.7:1.6);r.scale.set(d,1,d);r.position.set(f.x,gH(f.x,f.y)+3,f.y);continue;
    }
    if(own&&FX_OWN[f.t]||vis[ti(f.x,f.y)]!==2)continue;
    const s=getSpr(si++),m=s.material;s.visible=true;
    if(f.t==='boom'){m.blending=THREE.AdditiveBlending;m.color.setHex(0xff9a3c);m.opacity=1-k;const d=f.r*(1+2*k)*1.4;s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+10+k*14,f.y)}
    else if(f.t==='dust'){m.blending=THREE.NormalBlending;const dc=curMap.dirt;m.color.setRGB(dc[0]/200,dc[1]/200,dc[2]/200);m.opacity=.38*(1-k);const d=f.r*(2+3*k);s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+f.h+f.age*6,f.y)}
    else if(f.t==='steam'){m.blending=THREE.NormalBlending;m.color.setHex(0xe8eef0);m.opacity=.34*(1-k);const d=f.r*(2+4*k);s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+f.h+f.age*16,f.y)}
    else if(f.t==='smoke'){m.blending=THREE.NormalBlending;m.color.setHex(0x9aa09c);m.opacity=.45*(1-k);const d=f.r*(2+3*k);s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+12+f.age*22,f.y)}
    else if(f.t==='trail'){m.blending=THREE.NormalBlending;m.color.setHex(0xd8dcd8);m.opacity=.7*(1-k);const d=f.r*(1.4+3*k);s.scale.set(d,d,1);s.position.set(f.x,f.hy+f.age*6,f.y)}
    else if(f.t==='puff'){m.blending=THREE.NormalBlending;m.color.setHex(0xb4b8b2);m.opacity=.55*(1-k);const d=f.r*(1.2+2.6*k);s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+f.h+f.age*8,f.y)}
    else if(f.t==='flame'){m.blending=THREE.AdditiveBlending;m.color.setHex(f.white?0xffffff:0xffb050);m.opacity=1;const d=f.r*2.2;s.scale.set(d,d,1);s.position.set(f.x,f.hy,f.y)}
    else if(f.t==='glowp'){m.blending=THREE.NormalBlending;m.color.set(f.col);m.opacity=.7*(1-k);const d=f.r*(1.6-k*.6);s.scale.set(d,d,1);s.position.set(f.x,f.hy,f.y)}
    else{m.blending=THREE.AdditiveBlending;if(f.col)m.color.set(f.col);else m.color.setHex(0xffe08a);m.opacity=1-k;const d=f.r*2.4;s.scale.set(d,d,1);s.position.set(f.x,gH(f.x,f.y)+(f.h!=null?f.h:11),f.y)}
  }
  for(;bi<beamPool.length;bi++)beamPool[bi].visible=false;
  for(;si<sprPool.length;si++)sprPool[si].visible=false;
  for(;ri<ringPool.length;ri++)ringPool[ri].visible=false;
}
const phEl=$('#placeHint'),repHintEl=$('#repHint');let exitMk=null;
/* rendered cameos/portraits: the game's own renderer draws each model once into an off-screen picture, cached as an image,
   so model textures are uploaded only once */
let thRT=null;const thCache={};
const whiteTex=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1,THREE.RGBAFormat);whiteTex.needsUpdate=true;
const thScene=new THREE.Scene();thScene.add(new THREE.HemisphereLight(0xc4d2ec,0x2a221a,.34));
{const a=new THREE.DirectionalLight(0xffe2b8,1.30);a.position.set(.35,1.5,1.9);thScene.add(a);const b=new THREE.DirectionalLight(0x8fbcff,1.05);b.position.set(-1.2,1.1,-1.7);thScene.add(b)}
const thCam=new THREE.PerspectiveCamera(28,1,1,5000);
function thumb(type,side,size){
  const key=type+':'+side+':'+size;if(thCache[key]!==undefined)return thCache[key];
  try{
    if(!renderer)return '';
    const isB=!!BDEF[type],g=isB?fromTmpl('b:'+type+':'+side,()=>buildBld(type,side)):fromTmpl('u:'+type+':'+side,()=>buildUnit(type,side));
    {const dl=[];g.traverse(o=>{if(o.name==='dome')dl.push(o)});for(const o of dl)o.parent.remove(o)}
    const box=new THREE.Box3().setFromObject(g);box.min.y=Math.max(box.min.y,isB?-3:0);
    const c=box.getCenter(new THREE.Vector3()),r=box.getSize(new THREE.Vector3()).length()/2;
    const dir=new THREE.Vector3(1.25,.95,1.1).normalize();
    thCam.position.copy(c).addScaledVector(dir,r/Math.sin(THREE.MathUtils.degToRad(14))*.95);thCam.lookAt(c);thCam.updateProjectionMatrix();
    thScene.add(g);const prev=CFU.value,pe=CFE.value;CFU.value=whiteTex;CFE.value=1;let url='';
    /* where it stands on the ground, for its shadow: the footprint, pushed away from the light */
    const foot=[[box.min.x,box.min.z],[box.max.x,box.min.z],[box.max.x,box.max.z],[box.min.x,box.max.z]].map(([x,z])=>{const v=new THREE.Vector3(x-(box.max.y-box.min.y)*.16,box.min.y,z-(box.max.y-box.min.y)*.20);thCam.updateMatrixWorld();v.project(thCam);return [(v.x+1)/2,(1-v.y)/2]});
    try{url=thShot(size,foot)}finally{CFU.value=prev;CFE.value=pe;thScene.remove(g);if(typeof artFree==='function')artFree(g)}
    return thCache[key]=url;
  }catch(err){return thCache[key]=''}
}
/* one picture of thScene, drawn at twice the size and scaled down for smooth edges: the model fills it, with its shadow below it */
function thShot(size,foot){
  const S=size*2,R=renderer;if(!thRT||thRT.width!==S){if(thRT)thRT.dispose();thRT=new THREE.WebGLRenderTarget(S,S,{format:THREE.RGBAFormat})}
  const k={rt:R.getRenderTarget(),tm:R.toneMapping,te:R.toneMappingExposure,cc:R.getClearColor(new THREE.Color()).getHex(),ca:R.getClearAlpha(),ac:R.autoClear,sm:R.shadowMap.autoUpdate},px=new Uint8Array(S*S*4);
  try{R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.92;R.setClearColor(0,0);R.autoClear=true;R.shadowMap.autoUpdate=false;thScene.environment=scene.environment||null;
    R.setRenderTarget(thRT);R.clear();R.render(thScene,thCam);R.readRenderTargetPixels(thRT,0,0,S,S,px)}
  finally{R.setRenderTarget(k.rt);R.toneMapping=k.tm;R.toneMappingExposure=k.te;R.setClearColor(k.cc,k.ca);R.autoClear=k.ac;R.shadowMap.autoUpdate=k.sm}
  const a=document.createElement('canvas'),b=document.createElement('canvas');a.width=a.height=S;b.width=b.height=size;let x0=S,x1=0,y0=S,y1=0;
  const x=a.getContext('2d'),im=x.createImageData(S,S);for(let y=0;y<S;y++){const r=(S-1-y)*S*4;im.data.set(px.subarray(r,r+S*4),y*S*4);for(let i=0;i<S;i++)if(px[r+i*4+3]>60){if(i<x0)x0=i;if(i>x1)x1=i;if(y<y0)y0=y;y1=y}}
  x.putImageData(im,0,0);if(x1<x0)return '';
  const f=Math.min(size*.95/(x1-x0+1),size*.91/(y1-y0+1),.94),ox=size/2-(x0+x1)/2*f,oy=(size-(y1-y0)*f)*.62-y0*f,z=b.getContext('2d');
  z.shadowColor='rgba(0,0,0,.85)';z.shadowBlur=size*.055;z.shadowOffsetX=size*3;z.beginPath();foot.forEach(([u,v],i)=>z[i?'lineTo':'moveTo'](u*S*f+ox-size*3,v*S*f+oy));z.fill();z.shadowColor='transparent';
  z.imageSmoothingQuality='high';z.drawImage(a,ox,oy,S*f,S*f);return b.toDataURL('image/png');
}
function applyThumbs(){for(const t in btn){const im=btn[t].querySelector('img');const u=thumb(t,skinOf(ME),180);if(u)im.src=u;
  btn[t].hidden=def(t).fac!=null&&sides[ME].fac!==def(t).fac;
  if(UDEF[t]){const n=nm(t,ME);btn[t].querySelector('.nm').textContent=n;btn[t].setAttribute('aria-label',(btn[t].getAttribute('aria-label')||'').replace(/^[^.]*\./,n+'.'))}}}
/* marks of the selection: a ring around every selected unit, brackets at the corners of a building. They lie on the ground and lean
   with it, and whatever stands on the ground hides them. One draw call for all of them */
const SEL_RGB={own:[.40,.98,.48],foe:[1,.36,.26],free:[1,.86,.42]};let selM=null,selA=null,selN=0;
const SEL_VS=`attribute vec4 aP,aS;attribute vec3 aC;varying vec2 vQ,vS;varying vec3 vC;varying float vK;
void main(){vQ=position.xz*(aS.xy+5.);vS=aS.xy;vK=aP.w;vC=aC;
 bool b=vK>.5&&vK<1.5;vec2 o=b?vec2(vQ.x*aS.z+vQ.y*aS.w,vQ.y*aS.z-vQ.x*aS.w):vQ; /* buildings: zw is their turn, all others: the slope of the ground */
 vec4 mv=viewMatrix*vec4(aP.x+o.x,aP.y+(b?0.:dot(vQ,aS.zw)),aP.z+o.y,1.);gl_Position=projectionMatrix*mv;
 /* a little closer to the camera than it is, so bumps in the ground do not cut it */
 vec4 z=projectionMatrix*vec4(mv.xy,mv.z+2.2,1.);gl_Position.z=z.z/z.w*gl_Position.w;}`;
const SEL_FS=`varying vec2 vQ,vS;varying vec3 vC;varying float vK;
void main(){
 if(vK>1.5){float k=vK-2.,e=1.-(1.-k)*(1.-k);vec2 q=abs(vQ);q=q.x>q.y?q:q.yx;float t=q.x-mix(vS.x*.62,vS.x*.10,e)-q.y*.92,px=fwidth(t),w=1.-smoothstep(4.6,4.6+px,q.y),a=smoothstep(-px,px,t)*(1.-smoothstep(3.6-px,3.6+px,t))*w,o=smoothstep(-1.3-px,-1.3,t)*(1.-smoothstep(4.9,4.9+px,t))*(1.-smoothstep(5.9,5.9+px,q.y));
  float f=1.-smoothstep(.62,1.,k);gl_FragColor=vec4(mix(vec3(.01),vC*1.5,a),max(a,o*.55)*f);return;}
 float r=vK<.5?vS.x:2.5;vec2 q=abs(vQ)-vS+r;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-r,px=fwidth(d),b;
 /* b: 1 on the four arcs of a ring and on the corners of a building, 0 on the thin line between them */
 if(vK<.5){vec2 u=abs(normalize(vQ+1e-4));b=smoothstep(.50,.56,min(u.x,u.y));}
 else{vec2 u=vS-abs(vQ);float L=min(min(vS.x,vS.y)*.42,15.);b=1.-smoothstep(L-px,L+px,max(u.x,u.y));}
 float w=max(mix(.34,vK<.5?.62:.95,b),px*.6),l=1.-smoothstep(w,w+px*1.2,abs(d)),dark=1.-smoothstep(w+.2,w+1.1+px,abs(d)),g=d<0.?exp(d*.30)*.20:exp(-d*1.1)*.16;
 float a=l*mix(.62,1.,b);vec3 c=vC*(l+g)/max(l+g+dark*.35,1e-3);gl_FragColor=vec4(c,max(a,max(g,dark*.35*mix(.6,1.,b))));}`;
function selRoom(n){
  if(selA&&selA.aP.count>=n)return;const N=Math.max(64,n*2),g=new THREE.InstancedBufferGeometry(),old=selM&&selM.geometry;
  g.setAttribute('position',new THREE.Float32BufferAttribute([-1,0,-1,1,0,-1,1,0,1,-1,0,1],3));g.setIndex([0,2,1,0,3,2]);
  selA={};for(const [k,c] of [['aP',4],['aS',4],['aC',3]]){const a=selA[k]=new THREE.InstancedBufferAttribute(new Float32Array(N*c),c);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a)}
  if(selM){selM.geometry=g;old.dispose();return}
  selM=new THREE.Mesh(g,new THREE.ShaderMaterial({vertexShader:SEL_VS,fragmentShader:SEL_FS,transparent:true,depthWrite:false,side:THREE.DoubleSide,extensions:{derivatives:true},
    blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor}));
  selM.frustumCulled=false;selM.renderOrder=2;fxGroup.add(selM);
}
function selMark(kind,x,y,z,hw,hh,col,turn){
  const i=selN++,q=Math.min(hw,14)*.8;let a=0,b=0;if(kind===1){a=Math.cos(turn);b=Math.sin(turn)}
  if(!kind||kind>=2){a=(gH(x+q,z)-gH(x-q,z))/(2*q);b=(gH(x,z+q)-gH(x,z-q))/(2*q);if(Math.abs(a)>.9)a=0;if(Math.abs(b)>.9)b=0}
  selA.aP.setXYZW(i,x,y,z,kind);selA.aS.setXYZW(i,hw,hh,a,b);selA.aC.setXYZ(i,col[0],col[1],col[2]);
}
/* the ring is as wide as the hull is long; a squad stands inside it */
const selR=e=>{const d=UDEF[e.type];return d.armor==='inf'?d.r+3.5:d.r*2.3};
/* orders just given: [x, y, how far, colour], filled by syncFx */
let selOrd=[];
function syncSel(){
  selN=0;selRoom(sel.length+selOrd.length);
  for(const [x,y,k,c] of selOrd)selMark(2+Math.min(.99,k),x,gH(x,y)+1.4,y,17,17,fxCol(c));selOrd.length=0;
  for(const e of sel){
    if(e.dead||!seenBy0(e))continue;const r=ents.get(e.id);
    if(e.k==='u'){const R=selR(e),gy=gH(e.x,e.y);selMark(0,e.x,e.air?(r?r.g.position.y:gy)+2:Math.max(gy,r&&!r.sq?r.g.position.y-.8:gy)+.7,e.y,R,R,SEL_RGB.own)}
    else selMark(1,e.x,(r?r.g.position.y:0)+1.2,e.y,BDEF[e.type].w*T/2+3,BDEF[e.type].h*T/2+3,e.side<0?SEL_RGB.free:ally(ME,e.side)?SEL_RGB.own:SEL_RGB.foe,-(e.rot||0)*Math.PI/2);
  }
  selM.material.blendDstAlpha=aoPass?THREE.OneMinusSrcAlphaFactor:THREE.OneFactor; /* like smoke in fx.js: no contact shadows on top of it */
  selM.visible=selN>0;selM.geometry.instanceCount=selN;if(selN)for(const k in selA)selA[k].needsUpdate=true;
}
/* weapon range of selected defenses (and of a defense being placed): a soft disc plus a crisp edge that follows the ground */
const rangeRings=[],RSEG=96;
function getRange(i){
  let r=rangeRings[i];if(r)return r;
  const mk=(n,op)=>new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:op,depthWrite:false,depthTest:false,fog:false});
  const fill=new THREE.BufferGeometry(),edge=new THREE.BufferGeometry(),fp=new Float32Array((RSEG+1)*3),ep=new Float32Array(RSEG*2*3),fi=[],ei=[];
  for(let k=0;k<RSEG;k++){const a=k+1,b=(k+1)%RSEG+1;fi.push(0,b,a);const o=k*2,q=((k+1)%RSEG)*2;ei.push(o,q,o+1,q,q+1,o+1)}
  fill.setAttribute('position',new THREE.BufferAttribute(fp,3));fill.setIndex(fi);edge.setAttribute('position',new THREE.BufferAttribute(ep,3));edge.setIndex(ei);
  const g=new THREE.Group(),fm=new THREE.Mesh(fill,mk(0,.1)),em=new THREE.Mesh(edge,mk(0,.95));fm.renderOrder=8;em.renderOrder=9;fm.frustumCulled=em.frustumCulled=false;g.add(fm,em);
  fxGroup.add(g);return rangeRings[i]=r={g,fm,em,key:''};
}
function drapeRange(r,cx,cz,R,col){
  r.g.visible=true;r.fm.material.color.setHex(col);r.em.material.color.setHex(col);
  const key=cx+','+cz+','+R;if(r.key===key)return;r.key=key;
  const fp=r.fm.geometry.attributes.position,ep=r.em.geometry.attributes.position,w=Math.max(2,R*.014);
  fp.setXYZ(0,cx,hAt(cx,cz)+2,cz);
  for(let k=0;k<RSEG;k++){const a=k/RSEG*Math.PI*2,c=Math.cos(a),s=Math.sin(a),x=cx+c*R,z=cz+s*R,y=hAt(x,z)+2.2;
    fp.setXYZ(k+1,x,y,z);ep.setXYZ(k*2,cx+c*(R-w),y,cz+s*(R-w));ep.setXYZ(k*2+1,cx+c*(R+w),y,cz+s*(R+w))}
  fp.needsUpdate=ep.needsUpdate=true;
}
function rangeOf(t){const d=BDEF[t];return d&&d.range?d.range*T+8:t==='shield'?SHIELD_R:0}
function syncRange(){
  let n=0;
  if(state==='play'){
    for(const e of sel){if(e.dead||e.k!=='b'||!seenBy0(e))continue;const R=rangeOf(e.type);if(!R)continue;
      drapeRange(getRange(n++),e.x,e.y,R,ally(ME,e.side)?(sides[e.side].low?0xffb020:0x8dff9f):0xff6a50)}
    if(place&&(mouse.in||place.pin)&&rangeOf(place.t)){const sp=placeNow();if(sp){const d=dims(place.t,place.rot);
      drapeRange(getRange(n++),(sp.tx+d.w/2)*T,(sp.ty+d.h/2)*T,rangeOf(place.t),0x9fd4ff)}}
  }
  for(;n<rangeRings.length;n++){rangeRings[n].g.visible=false;rangeRings[n].key=''}
}
let ghostCache={},ghostShown=null;
/* nothing from a match (selection, ranges, placement ghost, build zone) may linger over the menu backdrop */
function hideGameFx(){
  if(selM)selM.visible=false;for(const r of rangeRings){r.g.visible=false;r.key=''}
  if(typeof ghost!=='undefined'&&ghost)ghost.visible=false;if(typeof ghostShown!=='undefined'&&ghostShown){ghostShown.g.visible=false;ghostShown=null}
  if(typeof exitMk!=='undefined'&&exitMk)exitMk.visible=false;if(typeof zoneG!=='undefined'&&zoneG)zoneG.visible=false;
}

function ghostModel(t){
  if(ghostCache[t])return ghostCache[t];
  const f0=skinOf(ME),g=fromTmpl('b:'+t+':'+f0,()=>buildBld(t,f0)),mats=[];
  g.traverse(o=>{if(o.name==='dome'){o.visible=false;return}if(o.isMesh){const m=o.material.clone();m.transparent=true;m.opacity=.78;o.material=m;o.castShadow=false;mats.push(m)}});
  {const tu=g.getObjectByName('turret');if(tu)tu.rotation.y=-Math.PI/2} /* the gun looks out over the front, as it will when built */
  g.visible=false;world.add(g);return ghostCache[t]={g,mats};
}
/* dashed outline of the build zone around each of your yards, shown while placing a structure */
let zoneG=null,zoneKey='';
function syncZone(){
  const ys=zonesOf(ME),key=ys.map(z=>z.b.id).join(',');
  if(!zoneG||key!==zoneKey||zoneG.parent!==world){if(zoneG&&zoneG.parent)zoneG.parent.remove(zoneG);zoneKey=key;zoneG=new THREE.Group();
    const mat=new THREE.MeshBasicMaterial({color:0x8dff9f,transparent:true,opacity:.9,depthWrite:false,depthTest:false,fog:false,side:THREE.DoubleSide});
    const fill=new THREE.MeshBasicMaterial({color:0x8dff9f,transparent:true,opacity:.16,depthWrite:false,depthTest:false,fog:false});
    zoneG.userData.mats=[mat,fill];
    for(const z of ys){const cx=z.cx*T,cy=z.cy*T,R=z.R*T,x0=Math.max(T,cx-R),x1=Math.min(WW-T,cx+R),y0=Math.max(T,cy-R),y1=Math.min(WH-T,cy+R);
      /* bold dashed border: flat ribbons laid on the ground (WebGL lines are only one pixel wide) */
      const P=[],HW=3.2,DASH=26,GAP=14;
      const edge=(ax,ay,bx,by)=>{const L=Math.hypot(bx-ax,by-ay),ux=(bx-ax)/L,uy=(by-ay)/L,nx=-uy*HW,ny=ux*HW;
        for(let d=0;d<L;d+=DASH+GAP){const e=Math.min(L,d+DASH);for(let a=d;a<e;a+=8){const b2=Math.min(e,a+8),px=ax+ux*a,py=ay+uy*a,qx=ax+ux*b2,qy=ay+uy*b2,h1=hAt(px,py)+3,h2=hAt(qx,qy)+3;
          P.push(px-nx,h1,py-ny, px+nx,h1,py+ny, qx+nx,h2,qy+ny, px-nx,h1,py-ny, qx+nx,h2,qy+ny, qx-nx,h2,qy-ny)}}};
      edge(x0,y0,x1,y0);edge(x1,y0,x1,y1);edge(x1,y1,x0,y1);edge(x0,y1,x0,y0);
      const bg=new THREE.BufferGeometry();bg.setAttribute('position',new THREE.Float32BufferAttribute(P,3));const ln=new THREE.Mesh(bg,mat);ln.renderOrder=9;zoneG.add(ln);
      const pg=new THREE.PlaneGeometry(x1-x0,y1-y0,Math.ceil((x1-x0)/T),Math.ceil((y1-y0)/T));pg.rotateX(-Math.PI/2);pg.translate((x0+x1)/2,0,(y0+y1)/2);
      const pp=pg.attributes.position;for(let i=0;i<pp.count;i++)pp.setY(i,hAt(pp.getX(i),pp.getZ(i))+1.5);const fm=new THREE.Mesh(pg,fill);fm.renderOrder=8;zoneG.add(fm)}
    world.add(zoneG)}
  /* shown while placing a structure, and while your Command Yard or a Forward Base is selected */
  zoneG.visible=!!place||sel.some(e=>e.k==='b'&&e.side===ME&&!e.dead&&(e.type==='yard'||e.type==='outpost'));
  if(zoneG.visible&&zoneG.userData.mats){const pv=.5+.5*Math.sin(performance.now()/420);zoneG.userData.mats[0].opacity=.7+.25*pv;zoneG.userData.mats[1].opacity=.12+.07*pv}
}
function syncGhost(){
  syncZone();
  phEl.hidden=!place;repHintEl.hidden=mode!=='repair';$('#sellHint').hidden=mode!=='sell';$('#riftHint').hidden=mode!=='rift';
  if(exitMk)exitMk.visible=false;
  if(ghostShown&&(!place||ghostShown!==ghostCache[place.t])){ghostShown.g.visible=false;ghostShown=null}
  if(!place||!(mouse.in||place.pin)){ghost.visible=false;if(ghostShown)ghostShown.g.visible=false;return}
  const sp=placeNow();if(!sp){ghost.visible=false;return}
  const d=dims(place.t,place.rot),ok=validPlace(ME,place.t,sp.tx,sp.ty,0,place.rot),B=BDEF[place.t],q=boxOf(place.t,sp.tx,sp.ty,place.rot);
  const cx=q.x,cz=q.y,gy=footY({tx:sp.tx,ty:sp.ty,w:d.w,h:d.h,x:cx,y:cz});
  /* the model swings round to where it is turned instead of jumping */
  {const v=place.seen==null?place.rot:place.seen,f=((place.rot-v)%4+6)%4-2;place.seen=Math.abs(f)<.01?place.rot:v+f*Math.min(1,(fdt||.016)*22)}
  const a=-place.seen*Math.PI/2;
  ghost.visible=true;ghost.material.color.setHex(ok?0x5fd68a:0xff5b44);
  ghost.scale.set(B.w*T,2,B.h*T);ghost.position.set(cx,gy+1.5,cz);ghost.rotation.y=a;
  const gm=ghostModel(place.t);ghostShown=gm;gm.g.visible=true;
  gm.g.position.set(cx,gy,cz);gm.g.rotation.y=a;
  for(const m of gm.mats){m.emissive.setHex(ok?0x000000:0x8a1206);m.opacity=ok?.82:.6}
  /* the arrow at the front: always for buildings with a door, for all while they are turned, and as a handle for a finger */
  if(exitMk&&(TOUCH||place.turned||place.t==='barracks'||place.t==='factory'||place.t==='refinery')){
    const h=placeFront(q),pl=(1+.12*Math.sin(performance.now()/180))*(place.turned?1.9:1.5);
    exitMk.visible=true;exitMk.position.set(h.x,hAt(h.x,h.y)+2,h.y);exitMk.rotation.y=a-Math.PI/2;exitMk.scale.set(pl,1,pl);
  }
}
const WRENCH=new Path2D('M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z');
/* n: how many parts the bar has, one for every soldier of a squad */
function hpBarO(x,y,w,h,f,n){
  ox.fillStyle='rgba(0,0,0,.72)';ox.fillRect(x-1,y-1,w+2,h+2);
  ox.fillStyle=f>.55?'#5fd68a':f>.25?'#ffb020':'#ff5b44';ox.fillRect(x,y,w*f,h);
  if(n>1){ox.fillStyle='rgba(0,0,0,.72)';for(let i=1;i<n;i++)ox.fillRect(x+Math.round(w*i/n)-.5,y,1,h)}
}
function drawOverlay(){
  ox.setTransform(dpr,0,0,dpr,0,0);ox.clearRect(0,0,W,H);
  if(state==='menu')return;
  /* the bars are as wide as the unit or a good part of the building, whatever the zoom */
  const pu=pxUnit(),bh=Math.max(3,Math.min(9,Math.round(H/230)));
  for(const list of [units,blds])for(const e of list){
    if(!seenBy0(e)||(e.k==='b'&&e.side!==ME&&!visNow(e)))continue;
    const s=sel.includes(e);if(!s&&e.hp>=e.mhp)continue;
    const rr_=ents.get(e.id),top=(e.k==='u'?(rr_&&rr_.top||20):BTOP[e.type]+6)+(rr_?rr_.g.position.y:0);
    const p=toScreen(e.x,top+3,e.y);if(p.behind)continue;
    const w=Math.round(e.k==='u'?Math.max(20,UDEF[e.type].r*1.9*pu):Math.max(34,e.w*T*.45*pu));hpBarO(p.x-w/2,p.y-bh-2,w,bh,Math.max(0,e.hp/e.mhp),e.k==='u'?UDEF[e.type].n:0);
    if(e.type==='bomber'&&e.side===ME&&s){const am=UDEF.bomber.ammo;for(let i=0;i<am;i++){ox.fillStyle=i<e.ammo?'#ffd27a':'rgba(255,255,255,.25)';ox.fillRect(p.x-w/2+i*(bh+4),p.y+1,bh+2,bh)}}
  }
  for(const b of blds){
    if(!b.repairing||b.dead||(b.side!==ME&&!visNow(b)))continue;const rr_=ents.get(b.id);
    const p=toScreen(b.x,BTOP[b.type]+(rr_?rr_.g.position.y:0)+22,b.y);if(p.behind)continue;
    const bob=Math.sin(performance.now()/220)*3;ox.save();ox.translate(p.x,p.y+bob);ox.scale(UIS,UIS);ox.translate(-12,-12);
    ox.fillStyle='rgba(10,15,13,.75)';ox.beginPath();ox.arc(12,12,15,0,6.3);ox.fill();ox.strokeStyle='#e6b043';ox.lineWidth=1.5;ox.stroke();
    ox.fillStyle='#e6b043';ox.fill(WRENCH);ox.restore();
  }
  /* rally flags */
  /* rally flags: shown only while their barracks / war factory is selected */
  for(const b of blds){if(!isProd(b)||!b.rally||!sel.includes(b))continue;const rp=toScreen(b.rally.x,hAt(b.rally.x,b.rally.y),b.rally.y);if(rp.behind)continue;const hot=true;
    if(hot){const bp=toScreen(b.x,footY(b)+6,b.y);ox.save();ox.setLineDash([5*UIS,5*UIS]);ox.strokeStyle='rgba(255,210,122,.7)';ox.lineWidth=1.5*UIS;ox.beginPath();ox.moveTo(bp.x,bp.y);ox.lineTo(rp.x,rp.y);ox.stroke();ox.restore()}
    ox.save();ox.translate(rp.x,rp.y);ox.scale(UIS,UIS);ox.globalAlpha=hot?1:.75;ox.strokeStyle='#1a1405';ox.lineWidth=3;ox.beginPath();ox.moveTo(0,0);ox.lineTo(0,-22);ox.stroke();ox.strokeStyle='#ffd27a';ox.lineWidth=1.6;ox.stroke();
    ox.fillStyle='#ffd27a';ox.beginPath();ox.moveTo(0,-22);ox.lineTo(13,-17.5);ox.lineTo(0,-13);ox.closePath();ox.fill();ox.strokeStyle='#1a1405';ox.lineWidth=1;ox.stroke();
    ox.fillStyle='rgba(255,210,122,.35)';ox.beginPath();ox.ellipse(0,0,7,3,0,0,6.3);ox.fill();ox.restore()}
  /* capture signal: three stacked chevrons stepping downward over buildings an engineer can take */
  {const engs=sel.filter(e=>e.k==='u'&&!e.dead&&e.side===ME&&e.type==='eng');
    if(engs.length&&state==='play'){
      const hov=ptrMouse&&mouse.in?pickScreen(mouse.x,mouse.y,e=>e.k==='b'&&e.side!==ME&&!e.dead):null,tgts=new Set(engs.map(e=>e.cap).filter(Boolean)),now2=performance.now()/1000;
      for(const b of blds){
        if(b.dead||!BDEF[b.type].cap||ally(ME,b.side)||!seenBy0(b))continue;const rr_=ents.get(b.id),hot=b===hov||tgts.has(b),sc=(hot?1.45:1.1)*UIS;
        const p=toScreen(b.x,BTOP[b.type]+(rr_?rr_.g.position.y:0)+20,b.y);if(p.behind||p.x<-30||p.y<-30||p.x>W+30||p.y>H+30)continue;
        ox.save();ox.translate(p.x,p.y);ox.scale(sc,sc);
        for(let i=0;i<3;i++){const ph=(now2*1.6+i/3)%1,y=-14+i*9+ph*6,a=(hot?1:.75)*Math.sin(Math.PI*ph);
          ox.globalAlpha=Math.max(0,a);ox.beginPath();ox.moveTo(-9,y);ox.lineTo(9,y);ox.lineTo(0,y+8);ox.closePath();
          ox.fillStyle=b.side<0?'#8dff9f':'#5fd68a';ox.fill();ox.lineWidth=1.6;ox.strokeStyle='rgba(4,20,10,.85)';ox.stroke()}
        ox.restore();
      }
    }}
  if(drag&&(!drag.touch||drag.box)&&!place&&!drag.pl&&Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>5){
    ox.strokeStyle='#8dff9f';ox.lineWidth=Math.max(1,Math.round(UIS));ox.fillStyle='rgba(141,255,159,.1)';
    ox.fillRect(drag.sx,drag.sy,drag.x-drag.sx,drag.y-drag.sy);ox.strokeRect(drag.sx+.5,drag.sy+.5,drag.x-drag.sx,drag.y-drag.sy);
  }
}
/* the sun's shadow map is re-rendered every other frame (every third on slow devices) */
function shadowTick(){const sm=renderer.shadowMap;if(sm.autoUpdate)sm.autoUpdate=false;sm.needsUpdate=fcount%(lowFx?3:2)===0}
function draw(){
  if(!renderer)return;
  if(state==='menu'){menuFx(fdt);return}
  if(!world){renderScene();return}
  updWeather(fdt);CFX.uCfT.value+=fdt;{const c=CFX.uCfCl.value;c.x-=fdt*.0075;c.y+=fdt*.0034}if(waterAnim)WTU.uWTime.value+=fdt;
  updateCamera();syncEntities();syncProj();syncFx();syncSel();syncRange();syncGhost();
  curTick();
  cullTick();shadowTick();reflectTick();renderScene();
  drawOverlay();campMarks();if(fcount%3===0)drawMini();
}
/* the ground of the radar is the battlefield photographed from above (the picture of the lobby, tex/maps), darker than it is, so that everything on it
   stands out. The small relief of miniTerrain (ground.js) stands in until it is loaded */
let mmPhoto=null;
function radarPhoto(){const D=mmTerrain,im=new Image();mmPhoto=null;im.onload=()=>{if(mmTerrain!==D)return;const n=TOUCH?384:704,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(im,0,0,n,n);
  g.globalCompositeOperation='multiply';g.fillStyle='#a2abb0';g.fillRect(0,0,n,n);mmPhoto=c};im.src=mapImage(MAPS.indexOf(curMap))}
/* crystals on the radar: bright where they stand, bare earth where a field is mined out */
let mmCry=null,mmCryN=0;
function radarCrystals(){if(!mmCry||mmCry.width!==MW){mmCry=document.createElement('canvas');mmCry.width=mmCry.height=MW;mmCryN=0}if(mmCryN++%12)return mmCry;const g=mmCry.getContext('2d'),im=g.createImageData(MW,MH),d=im.data;
  for(let i=0;i<MW*MH;i++)if(cryMax[i]>0){const a=cryMem[i],o=i*4;if(a>0){d[o]=34;d[o+1]=226;d[o+2]=84;d[o+3]=120+90*Math.min(1,a/600)}else if(mmPhoto){d[o]=58;d[o+1]=50;d[o+2]=38;d[o+3]=190}}
  g.putImageData(im,0,0);return mmCry}
function drawMini(){
  const S=mm.width/MW,q=DESK?mm.width/320:1; /* q: dots, lines and signs grow with the radar */
  {const r=sides[ME].low?0:Math.round(yaw/(Math.PI/2))*(Math.PI/2);if(r!==mmRot){mmRot=r;mm.style.transform=`rotate(${r}rad)`}}
  if(sides[ME].low){
    mx.fillStyle='#050807';mx.fillRect(0,0,mm.width,mm.height);
    for(let i=0;i<500;i++){mx.fillStyle=`rgba(${120+Math.random()*80|0},${130+Math.random()*80|0},${120+Math.random()*60|0},${Math.random()*.18})`;mx.fillRect(Math.random()*mm.width,Math.random()*mm.height,2,1)}
    const cx=mm.width/2,cy=mm.height/2-14*q;mx.save();mx.translate(cx,cy);mx.scale(q,q);
    mx.fillStyle='#e6b043';mx.beginPath();mx.moveTo(4,-26);mx.lineTo(-14,4);mx.lineTo(-1,4);mx.lineTo(-6,26);mx.lineTo(14,-6);mx.lineTo(1,-6);mx.closePath();mx.fill();
    mx.strokeStyle='#ff5b44';mx.lineWidth=5;mx.beginPath();mx.arc(0,0,30,0,6.3);mx.moveTo(-21,-21);mx.lineTo(21,21);mx.stroke();mx.restore();
    if(((performance.now()/450)|0)%2===0){mx.fillStyle='#ff6a50';mx.font=`700 ${18*q}px Rajdhani,Arial Narrow,sans-serif`;mx.textAlign='center';mx.fillText('LOW POWER',cx,cy+56*q)}
    return;
  }
  mx.imageSmoothingEnabled=DESK||!!mmPhoto;mx.drawImage(mmPhoto||mmTerrain,0,0,mm.width,mm.height);mx.imageSmoothingEnabled=true;mx.drawImage(radarCrystals(),0,0,mm.width,mm.height);
  const bld=(b,sd)=>{const sk=skew(b.rot),B=sk?BDEF[b.type]:b,x=sk?-B.w/2*S:b.tx*S,y=sk?-B.h/2*S:b.ty*S;if(sk){mx.save();mx.translate(b.x/T*S,b.y/T*S);mx.rotate(b.rot*Math.PI/2)}
    mx.fillStyle='rgba(0,0,0,.65)';mx.fillRect(x-q,y-q,B.w*S+2*q,B.h*S+2*q);mx.fillStyle=TCOL(sd);mx.fillRect(x,y,B.w*S,B.h*S);if(sk)mx.restore()};
  for(const b of blds)if(b.side===ME)bld(b,ME);for(const m of memB.values())bld(m,m.side);
  /* a dark rim keeps units visible on the crystals, for a green player too */
  for(const u of units)if(seenBy0(u)){const x=u.x/T*S,y=u.y/T*S;mx.fillStyle='rgba(0,0,0,.6)';mx.fillRect(x-2*q,y-2*q,5*q,5*q);mx.fillStyle=TCOL(u.side);mx.fillRect(x-q,y-q,3*q,3*q)}
  mx.imageSmoothingEnabled=true;mx.drawImage(fogC,0,0,mm.width,mm.height);
  campRadar(S,q);
  alerts=alerts.filter(a=>time-a.t<12);
  for(const a of alerts){const ax=a.x/T*S,ay=a.y/T*S,k=((time-a.t0)*1.4)%1;
    mx.save();mx.translate(ax,ay);mx.scale(q,q);
    mx.strokeStyle=`rgba(255,80,60,${1-k})`;mx.lineWidth=2;mx.beginPath();mx.arc(0,0,4+k*12,0,6.3);mx.stroke();
    mx.fillStyle='#ff4a36';mx.beginPath();mx.moveTo(0,-9);mx.lineTo(6,2);mx.lineTo(-6,2);mx.closePath();mx.fill();
    mx.fillStyle='#fff';mx.fillRect(-.8,-6,1.6,4);mx.fillRect(-.8,-1.2,1.6,1.6);mx.restore()}
  /* the part of the battlefield on the screen: what the sidebar covers does not count */
  const vw=W-sideW(),cs=[[0,0],[vw,0],[vw,H],[0,H]].map(c=>screenToWorld(c[0],c[1])||{x:cam.x,y:cam.y});
  mx.strokeStyle='#fff';mx.lineWidth=q;mx.beginPath();cs.forEach((c,i)=>{const px=c.x/T*S,py=c.y/T*S;i?mx.lineTo(px,py):mx.moveTo(px,py)});mx.closePath();mx.stroke();
}
