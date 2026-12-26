'use strict';
/* ---------- post-processing: ambient occlusion, volumetric fog, bloom, colour grading, anti-aliasing ----------
   Quality levels: high = all effects, medium = bloom + grading + FXAA, low = plain render. */
const GFX_LEVELS=[['high','High'],['medium','Medium'],['low','Low']];
let GFX='high';try{GFX=localStorage.getItem('cf-gfx')||(TOUCH?'medium':'high')}catch(e){}
if(!GFX_LEVELS.some(g=>g[0]===GFX))GFX='high';
let composer=null,aoPass=null,bloomPass=null,gradePass=null,fxaaPass=null,postOK=false;

/* gfxLite: High without its three costliest extras (water mirror, fog shafts, distance-softened shadows). The frame-rate check in
   main.js turns it on first, before it falls back to Medium. */
let gfxLite=false,postHDR=false;
const softSun=()=>GFX==='high'&&!gfxLite,reflectOn=()=>GFX==='high'&&!gfxLite&&postOK;

const POST_VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const POST_Z=`#include <packing>
    uniform sampler2D tDepth;uniform vec2 uRes;uniform float uNear,uFar;varying vec2 vUv;
    float vz(vec2 uv){return -perspectiveDepthToViewZ(texture2D(tDepth,uv).x,uNear,uFar);}
    float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}`;
/* everything here works from the depth buffer alone (no second scene render) */
const ATM={tDepth:{value:null},uRes:{value:new THREE.Vector2(1,1)},uNear:{value:30},uFar:{value:6000}};
/* screen-space ambient occlusion at half size; depth is stored beside it so the blur can respect edges */
const AOShader={
  uniforms:Object.assign({uProj:{value:1},uRadius:{value:14}},ATM),vertexShader:POST_VS,
  fragmentShader:POST_Z+`uniform float uProj,uRadius;
    void main(){
      /* sample at the centre of a full-size pixel: this pass is half size, so its own centres fall between them */
      vec2 c=(floor(vUv*uRes-.25)+.5)/uRes;float d=vz(c);vec2 pk=vec2(floor(d/uFar*255.)/255.,fract(d/uFar*255.));
      if(d>uFar*.6){gl_FragColor=vec4(1.,pk,1.);return;}
      /* local depth slope (per pixel) so flat or sloped ground never occludes itself */
      vec2 px=1./uRes;float dxa=vz(c+vec2(px.x,0.))-d,dxb=d-vz(c-vec2(px.x,0.)),dya=vz(c+vec2(0.,px.y))-d,dyb=d-vz(c-vec2(0.,px.y));
      vec2 g=vec2(abs(dxa)<abs(dxb)?dxa:dxb,abs(dya)<abs(dyb)?dya:dyb);
      float rpx=clamp(uRadius*uProj*.5*uRes.y/d,2.,88.),ang=ign(gl_FragCoord.xy)*6.2832,occ=0.;
      for(int i=0;i<12;i++){float fi=float(i),r=(fi+.5)/12.,a=ang+fi*2.39996;
        vec2 op=floor(vec2(cos(a),sin(a))*rpx*r+.5);float s=vz(c+op*px),dz=(d+dot(g,op))-s;
        occ+=smoothstep(.6,2.6,dz)*(1.-smoothstep(uRadius*.6,uRadius*2.,dz));}
      gl_FragColor=vec4(1.-occ/12.,pk,1.);}`
};
/* volumetric fog at half size: eight steps along each view ray through a layer of drifting ground mist. Each step looks up the
   sun's shadow map, so buildings, cliffs and trees cut shafts through it. r = sky light added, g = sunlight added, b = how much of the scene
   still shows (the two colours are multiplied in by the last pass) */
const FogShader={
  uniforms:Object.assign({uInv:{value:new THREE.Matrix4()},uCam:{value:new THREE.Vector3()},tSh:{value:null},uShM:{value:new THREE.Matrix4()},uShOn:{value:0},uNz:CFX.uNz,uT:CFX.uCfT,uDen:{value:.05},uTop:{value:120},uCfVis:CFU,uCfSize:CFZ,uCfEdge:CFE},ATM),vertexShader:POST_VS,
  fragmentShader:POST_Z+`uniform mat4 uInv,uShM;uniform vec3 uCam;uniform sampler2D tSh,uNz,uCfVis;uniform float uShOn,uT,uDen,uTop,uCfEdge;uniform vec2 uCfSize;
    void main(){
      vec4 w=uInv*vec4(vUv*2.-1.,texture2D(tDepth,vUv).x*2.-1.,1.);vec3 p1=w.xyz/w.w,dir=p1-uCam;
      if(dir.y>-1e-3||p1.y>uTop){gl_FragColor=vec4(0.,0.,1.,1.);return;}
      vec3 p0=uCam+dir*clamp((uTop-uCam.y)/dir.y,0.,1.),st=(p1-p0)/8.;float len=length(st),j=ign(gl_FragCoord.xy+3.7),T=1.;vec2 L=vec2(0.);
      for(int i=0;i<8;i++){vec3 p=p0+st*(float(i)+j);
        float n=texture2D(uNz,p.xz/1150.+vec2(uT*.006,uT*.0025)).r*.65+texture2D(uNz,p.zx/370.+vec2(-uT*.011,uT*.008)+p.y*.0012).g*.35;
        float dn=uDen/34.*exp(-max(p.y,-6.)/34.)*smoothstep(.22,.8,n)*2.*smoothstep(-26.,-8.,p.y),sh=1.;
        if(uShOn>.5){vec4 q=uShM*vec4(p,1.);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.&&q.z<1.)sh=step(q.z-.0015,unpackRGBAToDepth(texture2D(tSh,q.xy)));}
        float a=1.-exp(-dn*len);L+=T*a*vec2(1.,sh);T*=1.-a;}
      /* fog of war stays readable: little mist over ground that is not in view */
      vec2 uv=p1.xz/uCfSize,e=min(uv,1.-uv)*uCfSize/32.;float v=texture2D(uCfVis,uv).r;v=mix(min(v,uCfEdge),v,clamp(min(e.x,e.y)+1.,0.,1.));v=mix(.2,1.,v);
      gl_FragColor=vec4(L*v,mix(1.,T,v),1.);}`
};
/* evens out the grain of both, still at half size, without crossing depth edges. r, g, b = fog as above, a = ambient occlusion */
const BlurShader={
  uniforms:Object.assign({tAO:{value:null},tFog:{value:null},uFogOn:{value:0}},ATM),vertexShader:POST_VS,
  fragmentShader:POST_Z+`uniform sampler2D tAO,tFog;uniform float uFogOn;
    void main(){
      vec2 px=2./uRes;vec3 c=texture2D(tAO,vUv).rgb;float d=(c.g+c.b/255.)*uFar,ao=0.,ws=0.;vec3 fg=vec3(0.);
      for(int y=-2;y<=1;y++)for(int x=-2;x<=1;x++){vec2 u=vUv+vec2(float(x),float(y))*px;vec3 s=texture2D(tAO,u).rgb;
        float sd=(s.g+s.b/255.)*uFar,w=1./(.02+abs(sd-d)/d*28.);ao+=s.r*w;ws+=w;if(uFogOn>.5)fg+=texture2D(tFog,u).rgb*w;}
      gl_FragColor=uFogOn>.5?vec4(fg/ws,ao/ws):vec4(0.,0.,1.,ao/ws);}`
};
/* joins both to the full-size picture: the four nearest half-size pixels, weighted by how well their depth fits */
const AtmosShader={
  uniforms:Object.assign({tDiffuse:{value:null},tAO:{value:null},tFog:{value:null},uStrength:{value:.8},uAmb:{value:new THREE.Color()},uSunC:{value:new THREE.Color()}},ATM),vertexShader:POST_VS,
  fragmentShader:POST_Z+`uniform sampler2D tDiffuse,tAO,tFog;uniform float uStrength;uniform vec3 uAmb,uSunC;
    void main(){
      vec4 col=texture2D(tDiffuse,vUv);float d=vz(vUv),ws=0.;vec4 fg=vec4(0.);vec2 h=uRes*.5,px=1./h,b=floor(vUv*h-.5)+.5,f=vUv*h-b;
      for(int y=0;y<=1;y++)for(int x=0;x<=1;x++){vec2 o=vec2(float(x),float(y)),u=(b+o)*px,q=mix(1.-f,f,o);vec3 s=texture2D(tAO,u).rgb;
        float w=(q.x*q.y+.04)/(.02+abs((s.g+s.b/255.)*uFar-d)/d*28.);ws+=w;fg+=texture2D(tFog,u)*w;}
      fg/=ws;float ao=1.-(1.-fg.a)*uStrength;
      /* glowing and very bright pixels are light sources: they are not darkened */
      float m=max(col.r,max(col.g,col.b));ao=mix(ao,1.,smoothstep(1.,1.5,m));
      /* smoke lowers the alpha channel by how much it covers (fx.js): no contact shadows on top of it */
      ao=mix(1.,ao,clamp(col.a,0.,1.));
      col.rgb*=mix(1.,ao,smoothstep(uFar*.6,uFar*.3,d));col.rgb=col.rgb*fg.b+uAmb*fg.r+uSunC*fg.g;
      gl_FragColor=col;}`
};
/* film-style grade: crisper detail, a soft shoulder for highlights brighter than white, contrast, saturation, one tint for the lights and
   one for the shadows (LOOKS: every map has its own), vignette */
const GradeShader={
  uniforms:{tDiffuse:{value:null},uWarp:{value:[0,1,2,3,4,5].map(()=>new THREE.Vector4())},uWarpN:{value:0},uAsp:{value:1.78},uNz:CFX.uNz,uT:CFX.uCfT,uPx:{value:new THREE.Vector2(1/1280,1/720)},uSharp:{value:.6},uCurve:{value:.4},uSat:{value:1.06},uHi:{value:new THREE.Vector3(1,1,1)},uSh:{value:new THREE.Vector3(1,1,1)},uVig:{value:.32},uLift:{value:.02}},
  vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse,uNz;uniform vec4 uWarp[6];uniform vec3 uHi,uSh;uniform vec2 uPx;uniform float uWarpN,uAsp,uT,uSharp,uCurve,uSat,uVig,uLift;varying vec2 vUv;
    void main(){vec2 at=vUv;
      /* blast waves (w > 0: a ring that runs outwards) and hot air over fires (w < 0) bend what is behind them */
      for(int i=0;i<6;i++){if(float(i)>=uWarpN)break;vec4 q=uWarp[i];vec2 d=(vUv-q.xy)*vec2(uAsp,1.);float r=length(d);
        if(q.w>0.){float e=(r-q.z)/(.10*q.z+.012);if(abs(e)<2.)at-=d/max(r,1e-4)/vec2(uAsp,1.)*exp(-e*e*1.6)*e*q.w;}
        else if(r<q.z){float e=1.-r/q.z;vec2 n=texture2D(uNz,vec2(vUv.x*uAsp,vUv.y)*2.6+vec2(uT*.05,-uT*.42)).rg-.5;at+=n*e*e*q.w;}}
      vec3 c=texture2D(tDiffuse,at).rgb;
      {vec3 b=(texture2D(tDiffuse,at+vec2(uPx.x,0.)).rgb+texture2D(tDiffuse,at-vec2(uPx.x,0.)).rgb+texture2D(tDiffuse,at+vec2(0.,uPx.y)).rgb+texture2D(tDiffuse,at-vec2(0.,uPx.y)).rgb)*.25;c=max(c+clamp(c-b,-.09,.09)*uSharp,0.);}

      float m=max(c.r,max(c.g,c.b));if(m>.88){float k=.88+.12*(1.-exp(-(m-.88)/.12));c=mix(c*(k/m),vec3(k),smoothstep(1.1,3.5,m)*.55);}
      c=min(c,1.);c=mix(c,c*c*(3.-2.*c),uCurve);float l=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(l),c,uSat),0.);
      c*=mix(uSh,uHi,smoothstep(.02,.60,l));/* deep shade keeps a little blue light */ {float k=1.-min(l,1.);k*=k;c+=uSh*uSh*uLift*k*k;}vec2 q=vUv-.5;c*=1.-uVig*dot(q,q)*1.6;
      gl_FragColor=vec4(clamp(c,0.,1.),1.);}`
};
const pickMax=`uniform sampler2D tDiffuse;uniform float luminosityThreshold,smoothWidth;varying vec2 vUv;
    void main(){vec3 c=texture2D(tDiffuse,vUv).rgb;float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(min(c,vec3(6.))*smoothstep(luminosityThreshold,luminosityThreshold+smoothWidth,m),1.);}`;
class AtmosPass extends (THREE.Pass||class{}){
  constructor(){super();
    const rt=t=>new THREE.WebGLRenderTarget(1,1,{minFilter:t,magFilter:t,format:THREE.RGBAFormat,depthBuffer:false}),mt=s=>new THREE.ShaderMaterial({uniforms:s.uniforms,vertexShader:s.vertexShader,fragmentShader:s.fragmentShader,depthTest:false,depthWrite:false});
    this.aoRT=rt(THREE.NearestFilter);this.fogRT=rt(THREE.NearestFilter);this.blRT=rt(THREE.NearestFilter);this.ao=mt(AOShader);this.fog=mt(FogShader);this.blur=mt(BlurShader);this.mix=mt(AtmosShader);this.fsQuad=new THREE.FullScreenQuad(null)}
  setSize(w,h){ATM.uRes.value.set(w,h);const a=Math.max(1,w>>1),b=Math.max(1,h>>1);for(const t of [this.aoRT,this.fogRT,this.blRT])t.setSize(a,b)}
  dispose(){for(const o of [this.aoRT,this.fogRT,this.blRT,this.ao,this.fog,this.blur,this.mix])o.dispose()}
  pass(r,m,t){this.fsQuad.material=m;r.setRenderTarget(t);this.fsQuad.render(r)}
  render(r,w,rb){
    ATM.tDepth.value=rb.depthTexture;ATM.uNear.value=camera.near;ATM.uFar.value=camera.far;AOShader.uniforms.uProj.value=camera.projectionMatrix.elements[5];
    this.pass(r,this.ao,this.aoRT);
    const f=FogShader.uniforms,on=!gfxLite;
    if(on){const sm=sun.shadow.map;f.uInv.value.multiplyMatrices(camera.matrixWorld,camera.projectionMatrixInverse);f.uCam.value.setFromMatrixPosition(camera.matrixWorld);
      f.uTop.value=Math.max(120,camH+90);f.uShOn.value=sm?1:0;f.tSh.value=sm?sm.texture:null;f.uShM.value.copy(sun.shadow.matrix);this.pass(r,this.fog,this.fogRT)}
    const b=BlurShader.uniforms;b.tAO.value=this.aoRT.texture;b.tFog.value=this.fogRT.texture;b.uFogOn.value=on?1:0;this.pass(r,this.blur,this.blRT);
    const u=AtmosShader.uniforms;u.tDiffuse.value=rb.texture;u.tAO.value=this.aoRT.texture;u.tFog.value=this.blRT.texture;
    this.pass(r,this.mix,this.renderToScreen?null:w)}
}
/* 16-bit colour lets glowing parts stay brighter than white until the bloom pass has seen them (not on phones: too much memory traffic) */
function hdrOK(){try{return !TOUCH&&renderer.capabilities.isWebGL2&&(renderer.extensions.has('EXT_color_buffer_float')||renderer.extensions.has('EXT_color_buffer_half_float'))}catch(e){return false}}
/* fine shadows on High: four times as many points. Cards that struggle get the smaller map first (gfxLite) */
function shadowSize(){
  if(!renderer)return;const n=lowFx?512:TOUCH?1024:softSun()&&renderer.capabilities.maxTextureSize>=8192?4096:2048,m=sun.shadow.mapSize;
  if(m.x===n)return;m.set(n,n);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}
function freePost(){
  if(composer){composer.renderTarget1.dispose();composer.renderTarget2.dispose()}
  if(aoPass)aoPass.dispose();if(bloomPass)bloomPass.dispose();
}
function setupPost(){
  shadowSize();freePost();composer=null;aoPass=bloomPass=gradePass=fxaaPass=null;postOK=postHDR=false;CFX.uCfHdr.value=0;CFX.uCfQ.value=GFX==='low'?0:1;
  if(!renderer||GFX==='low'||!THREE.EffectComposer||!THREE.UnrealBloomPass||!THREE.FXAAShader)return;
  try{
    postHDR=hdrOK();
    const type=postHDR?THREE.HalfFloatType:THREE.UnsignedByteType,ao=GFX==='high',mk=()=>{const t=new THREE.WebGLRenderTarget(1,1,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,format:THREE.RGBAFormat,type});
      if(ao){t.depthTexture=new THREE.DepthTexture(1,1);t.depthTexture.type=THREE.UnsignedIntType}return t};
    composer=new THREE.EffectComposer(renderer,mk());composer.renderTarget2.dispose();composer.renderTarget2=mk();composer.readBuffer=composer.renderTarget2;
    composer.addPass(new THREE.RenderPass(scene,camera));
    if(GFX==='high'){aoPass=new AtmosPass();composer.addPass(aoPass)}
    bloomPass=new THREE.UnrealBloomPass(new THREE.Vector2(256,256),.38,.5,.94);composer.addPass(bloomPass);
    if(postHDR){for(const t of [bloomPass.renderTargetBright,...bloomPass.renderTargetsHorizontal,...bloomPass.renderTargetsVertical])t.texture.type=type;
      bloomPass.materialHighPassFilter.fragmentShader=pickMax;bloomPass.highPassUniforms.smoothWidth.value=.45}
    gradePass=new THREE.ShaderPass(GradeShader);composer.addPass(gradePass);
    fxaaPass=new THREE.ShaderPass(THREE.FXAAShader);composer.addPass(fxaaPass);
    postOK=true;postResize();
  }catch(e){console.warn('post-processing unavailable',e);composer=null;postOK=false}
}
function postResize(){
  if(!composer)return;const pr=renderer.getPixelRatio();composer.setPixelRatio(pr);composer.setSize(W,H);
  if(fxaaPass)fxaaPass.material.uniforms.resolution.value.set(1/(W*pr),1/(H*pr));if(gradePass)gradePass.uniforms.uPx.value.set(1/(W*pr),1/(H*pr));
}
/* the mood of every map: tint of the lights, tint of the shadows, saturation, contrast */
const LOOKS={valley:[[1.05,1.01,.92],[.90,.97,1.12],1.06,.42],dunes:[[1.07,1,.88],[.97,.95,1.06],1.04,.44],frost:[[.99,1.01,1.04],[.85,.95,1.16],.96,.40],canyon:[[1.08,.98,.87],[.98,.92,1.05],1.05,.46],
  delta:[[1.03,1.02,.93],[.87,.99,1.10],1.08,.42],bowl:[[1.07,.99,.87],[.98,.94,1.05],1.02,.46],cross:[[1.03,1.01,.95],[.88,.96,1.12],.98,.44],oasis:[[1.08,1.01,.86],[.92,.97,1.09],1.08,.42],
  crater:[[1.05,.97,.91],[.98,.91,1.06],.96,.50],lake:[[1.03,1.01,.95],[.86,.96,1.16],1.08,.42],sea:[[1.08,1.01,.87],[.95,.96,1.08],1.04,.42]};
/* weather and night change it */
function postGrade(){
  if(!gradePass)return;const u=gradePass.uniforms,L=LOOKS[curMap.key]||LOOKS.valley,nt=pickWx==='night',st=pickWx==='storm',m=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
  u.uHi.value.set(...(nt?m(L[0],[.96,1,1.08],.8):st?m(L[0],[1,1,1],.6):L[0]));u.uSh.value.set(...(nt?m(L[1],[.86,.95,1.18],.8):st?m(L[1],[.93,.98,1.06],.6):L[1]));
  u.uSat.value=L[2]*(st?.92:1);u.uCurve.value=L[3]*(nt?.6:st?.75:1);u.uVig.value=nt?.45:.34;u.uLift.value=nt?.006:.022;u.uSharp.value=GFX==='high'?.65:.45;
  if(bloomPass){bloomPass.strength=pickWx==="night"?.7:.38;bloomPass.threshold=pickWx==="night"?.8:.94;
    /* with 16-bit colour only light sources pass the threshold: snow, sand and white paint no longer glow */
    if(postHDR){bloomPass.strength=pickWx==='night'?.5:.34;bloomPass.threshold=1.02;CFX.uCfHdr.value=pickWx==='night'?1:pickWx==='storm'?.75:.55}}
  const f=FogShader.uniforms,k=pickWx==='storm'?wxKind():pickWx;
  f.uDen.value={clear:.05,night:.1,rain:.17,snow:.18,sand:.18}[k];
  const a=AtmosShader.uniforms;a.uAmb.value.copy(scene.fog.color).multiplyScalar(k==='night'?1.1:1.05);a.uSunC.value.copy(sun.color).multiplyScalar(k==='night'?.1:k==='clear'?.42:.22);
}
/* where blast waves and hot air are in the picture (fx.js keeps the lists) */
const _wv=new THREE.Vector3();
function postWarp(){
  const u=gradePass.uniforms,L=u.uWarp.value;let n=0;u.uNz.value=NZ_TEX;u.uT.value=CFX.uCfT.value;u.uAsp.value=W/H;
  const put=(x,y,z,r,w)=>{if(n>=L.length)return;_wv.set(x,y,z).applyMatrix4(camera.matrixWorldInverse);const d=-_wv.z;if(d<20)return;_wv.applyMatrix4(camera.projectionMatrix);if(Math.abs(_wv.x)>1.3||Math.abs(_wv.y)>1.3)return;
    const R=r*camera.projectionMatrix.elements[5]*.5/d;L[n++].set(_wv.x*.5+.5,_wv.y*.5+.5,R,w*R)};
  for(const q of fxWarps){const k=q.age/q.life;put(q.x,q.y,q.z,q.r*(.10+.90*Math.sqrt(k)),.16*q.k*(1-k)*(1-k))}
  for(const q of fxHaze)put(q.x,q.y,q.z,q.r,-.15);
  fxHaze.length=0;u.uWarpN.value=n;
}
function renderScene(){
  if(postOK&&composer){
    try{if(gradePass)postWarp();composer.render();return}catch(e){console.warn('post-processing failed, falling back',e);postOK=false}
  }
  renderer.render(scene,camera);
}
function setGfx(q){GFX=q;gfxLite=false;try{localStorage.setItem('cf-gfx',q)}catch(e){}setupPost();postGrade();if(world){groundNeed(curMap);groundUse(curMap,true);fxLoad();decalLoad();yardLoad()}artRetex();
  const b=document.getElementById('escGfx');if(b)b.textContent='Graphics: '+GFX_LEVELS.find(g=>g[0]===GFX)[1]}
