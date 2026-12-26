'use strict';
/* ---------- water: photo surface, rippling normals, sky and planar reflections, foam; frozen maps get photo ice ---------- */
let waterTex=null,waterAnim=false,shoreTex=null,waterMesh=null,waterBoxes=[];
const WATER_Y=-2.6;
const WTU={uWT:{value:null},uWN:{value:null},uIT:{value:null},uIN:{value:null},uWTime:{value:0},uWOn:{value:0}};
(()=>{const L=new THREE.TextureLoader(),src={uWT:'tex/water_d.jpg',uWN:'tex/water_n.jpg',uIT:'tex/ice_d.jpg',uIN:'tex/ice_n.jpg'},ks=Object.keys(src);let n=0;
  for(const k of ks){const t=L.load(src[k],()=>{if(++n===ks.length)WTU.uWOn.value=1});t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;WTU[k].value=t}})();
/* uRfl: the mirrored scene, uRflM: world position to its texture coordinates, uRflOn: 1 while it is being drawn, uSkyC: sky seen in the water */
const RFL={uRfl:{value:null},uRflM:{value:new THREE.Matrix4()},uRflOn:{value:0},uSkyC:{value:new THREE.Color()}};
function waterMat(M){
  const m=new THREE.MeshStandardMaterial({color:0xffffff,transparent:true,opacity:M.waterOp,roughness:M.ice?.32:.1,metalness:M.ice?.05:.12,envMapIntensity:M.ice?.6:.55,depthWrite:false});
  const tint=new THREE.Color(M.water),ice=M.ice?1:0;
  m.onBeforeCompile=sh=>{cfCompile(sh);Object.assign(sh.uniforms,WTU,RFL,{uShore:{value:shoreTex},uWTint:{value:new THREE.Vector3(tint.r,tint.g,tint.b)},uIce:{value:ice}});
    sh.fragmentShader='uniform sampler2D uWT,uWN,uIT,uIN,uShore,uRfl;uniform float uWTime,uWOn,uIce,uRflOn;uniform vec3 uWTint,uSkyC;uniform mat4 uRflM;\n'+sh.fragmentShader
    .replace('#include <map_fragment>',`#include <map_fragment>
 float wD=texture2D(uShore,vCfW.xz/uCfSize).r;
 vec2 wUV=vCfW.xz/230.,wO1=vec2(uWTime*.010,uWTime*.004),wO2=vec2(-uWTime*.006,uWTime*.009),wUV2=mat2(.8,-.6,.6,.8)*wUV*1.37+vec2(.31,.67);
 vec4 wN1=vec4(.5),wN2=vec4(.5);
 if(uCfQ>.5){wN1=texture2D(uNz,vCfW.xz/900.+wO1*.6);wN2=texture2D(uNz,vCfW.zx/310.+wO2);}
 vec3 wC;float wE=wD;
 if(uIce>.5){wC=mix(texture2D(uIT,wUV*1.4).rgb,texture2D(uIT,wUV2*.9).rgb,.35)*vec3(1.02,1.05,1.1);
  if(uCfQ>.5){float sn=smoothstep(.42,.75,wN1.r*.65+wN2.g*.35+(1.-smoothstep(.1,.5,wD))*.3);wC=mix(vec3(dot(wC,vec3(.333)))*vec3(.62,.8,.9)*(.8+wN2.r*.3),vec3(.72,.77,.83),sn);}}
 else{wC=(texture2D(uWT,wUV+wO1).rgb+texture2D(uWT,wUV2+wO2).rgb)*.5;wC*=mix(vec3(1.),uWTint/vec3(.311,.423,.561),.45);
   if(uCfQ>.5){wE=wD-wN2.g*.06-texture2D(uNz,vCfW.xz/97.+.5).r*.14;wC=mix(uWTint*vec3(.98,1.02,.86)*.62,uWTint*vec3(.62,.80,.92)*(.30+wN1.r*.22),smoothstep(.0,.62,wE))*(.86+wC.g*.32);}
   else wC=mix(wC*1.05+vec3(.02,.05,.04),wC*.62,smoothstep(.0,.6,wD));}
 float wF=uIce>.5?0.:smoothstep(.16,.02,wD)*smoothstep(.25,.6,dot(texture2D(uWT,wUV*2.3+wO2*1.5).rgb,vec3(.33)));
 if(uCfQ>.5&&uIce<.5)wF=smoothstep(.0,.03,wE)*smoothstep(.13,.03,wE)*smoothstep(.30,.62,texture2D(uNz,vCfW.xz/74.+wO2*1.6).g*.6+texture2D(uNz,vCfW.xz/120.+wO2*2.).b*.55)*.75;
 diffuseColor.rgb=mix(diffuseColor.rgb*uWTint,mix(wC,vec3(.86,.9,.92),wF*.7),uWOn);
 diffuseColor.a=mix(diffuseColor.a,uIce>.5?.97:clamp(mix(uCfQ>.5?.52:.45,.95,smoothstep(.0,uCfQ>.5?.5:.45,wE))+wF*.4,0.,1.),uWOn);if(uCfQ>.5&&uIce<.5)diffuseColor.a*=smoothstep(.0,.045,wE);`)
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 vec3 wn=vec3(0.,0.,1.);
 if(uWOn>.5){vec3 n1,n2;
  if(uIce>.5){n1=texture2D(uIN,wUV*1.4).xyz*2.-1.;n2=n1;}
  else{n1=texture2D(uWN,wUV*2.3+wO1*2.2).xyz*2.-1.;n2=texture2D(uWN,wUV2*2.1+wO2*2.2).xyz*2.-1.;n2.xy=n2.xy*mat2(.8,-.6,.6,.8);
   if(uCfQ>.5){vec3 n3=texture2D(uWN,wUV*5.3-wO2*5.).xyz*2.-1.;n1+=n3*.6;}}
  wn=normalize(n1+n2);wn.xy*=uIce>.5?.8:.62+.5*smoothstep(.1,.8,wD);
  vec3 tx=(viewMatrix*vec4(1.,0.,0.,0.)).xyz,tz=(viewMatrix*vec4(0.,0.,1.,0.)).xyz;
  tx=normalize(tx-normal*dot(normal,tx));tz=normalize(tz-normal*dot(normal,tz));
  normal=normalize(tx*wn.x+tz*wn.y+normal*wn.z);}`)
    /* reflections go on after tone mapping, because the mirrored scene is already tone mapped */
    .replace('#include <tonemapping_fragment>',`#include <tonemapping_fragment>
 if(uCfQ>.5){float mk=smoothstep(.12,.3,dot(uWTint,vec3(.333))),fr=pow(1.-clamp(dot(geometry.normal,geometry.viewDir),0.,1.),3.);
  vec3 rc=uSkyC;float ra=uIce>.5?.05+fr*.4:.1+fr*.75;
  if(uRflOn>.5){vec4 q=uRflM*vec4(vCfW,1.);vec2 uv=q.xy/q.w+wn.xy*(uIce>.5?.012:.03);vec4 r=texture2D(uRfl,clamp(uv,.002,.998));
   rc=mix(uSkyC,r.rgb,r.a);ra=mix(ra,uIce>.5?.2+fr*.5:.42+fr*.5,r.a);}
  ra*=mk*(1.-wF*.8)*smoothstep(0.,.1,wD+.03);gl_FragColor.rgb=mix(gl_FragColor.rgb,rc,ra);gl_FragColor.a=mix(gl_FragColor.a,1.,ra);}`)};
  m.customProgramCacheKey=()=>'cfwater';
  return m;
}
function buildWater(){
  waterTex=null;waterMesh=null;waterBoxes=[];if(shoreTex){shoreTex.dispose();shoreTex=null}if(!ter.some(t=>t===2))return;const M=curMap;
  /* depth map: how far the river bed sits below the water line (shallows are lighter and see-through, foam at the shore) */
  const R=TOUCH?256:512,c=document.createElement('canvas');c.width=c.height=R;const x=c.getContext('2d'),img=x.createImageData(R,R);
  for(let j=0;j<R;j++)for(let i=0;i<R;i++){const d=Math.max(0,Math.min(1,(WATER_Y-hAt((i+.5)/R*WW,(j+.5)/R*WH))/9)),o=(j*R+i)*4;img.data[o]=img.data[o+1]=img.data[o+2]=d*255;img.data[o+3]=255}
  x.putImageData(img,0,0);shoreTex=new THREE.CanvasTexture(c);shoreTex.flipY=false;shoreTex.minFilter=shoreTex.magFilter=THREE.LinearFilter;shoreTex.generateMipmaps=false;
  waterAnim=!M.ice;
  const wm=new THREE.Mesh(new THREE.PlaneGeometry(WW,WH),waterMat(M));
  wm.rotation.x=-Math.PI/2;wm.position.set(WW/2,WATER_Y,WH/2);wm.receiveShadow=true;wm.renderOrder=2;world.add(wm);waterMesh=wm;
  /* where the water is, in 8x8-tile blocks, to skip the mirrored view when no water is on screen */
  const B=8;for(let by=0;by<MH;by+=B)for(let bx=0;bx<MW;bx+=B){let has=false;
    for(let y=by;y<Math.min(MH,by+B)&&!has;y++)for(let x2=bx;x2<Math.min(MW,bx+B);x2++)if(ter[y*MW+x2]===2){has=true;break}
    if(has)waterBoxes.push(new THREE.Box3(new THREE.Vector3((bx-1)*T,WATER_Y-1,(by-1)*T),new THREE.Vector3((bx+B+1)*T,WATER_Y+1,(by+B+1)*T)))}
}
/* ---------- planar reflection (High): the scene is drawn once more, mirrored in the water plane, at half size.
   It is redrawn on the frames that do not redraw the sun's shadows, so the two costs never land on the same frame. ---------- */
let rflRT=null,rflAge=1e9;
const rflCam=new THREE.PerspectiveCamera(),rflPM=new THREE.Matrix4(),rflFr=new THREE.Frustum(),rflPl=new THREE.Plane(),rflQ=new THREE.Vector4(),
  rflBias=new THREE.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function reflectTick(){
  rflAge++;
  if(!reflectOn()||!waterMesh){RFL.uRflOn.value=0;return}
  rflPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);rflFr.setFromProjectionMatrix(rflPM);
  if(!waterBoxes.some(b=>rflFr.intersectsBox(b))){RFL.uRflOn.value=0;return}
  if(RFL.uRflOn.value&&rflAge<4&&renderer.shadowMap.needsUpdate)return;
  const w=Math.max(2,W*renderer.getPixelRatio()>>1),h=Math.max(2,H*renderer.getPixelRatio()>>1);
  if(!rflRT)rflRT=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,format:THREE.RGBAFormat});
  if(rflRT.width!==w||rflRT.height!==h)rflRT.setSize(w,h);
  /* mirror the camera in the plane y = WATER_Y */
  const c=rflCam,e=camera.matrixWorld.elements;c.position.set(e[12],2*WATER_Y-e[13],e[14]);
  c.up.set(e[4],-e[5],e[6]);c.lookAt(e[12]-e[8],2*WATER_Y-(e[13]-e[9]),e[14]-e[10]);c.updateMatrixWorld();c.matrixWorldInverse.copy(c.matrixWorld).invert();
  c.near=camera.near;c.far=camera.far;c.projectionMatrix.copy(camera.projectionMatrix);
  RFL.uRflM.value.copy(rflBias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
  /* cut everything below the water line off with a slanted near plane */
  rflPl.set(_Y,-(WATER_Y+.3)).applyMatrix4(c.matrixWorldInverse);
  const p=c.projectionMatrix.elements,cp=rflQ.set(rflPl.normal.x,rflPl.normal.y,rflPl.normal.z,rflPl.constant),
    q=new THREE.Vector4((Math.sign(cp.x)+p[8])/p[0],(Math.sign(cp.y)+p[9])/p[5],-1,(1+p[10])/p[14]);
  cp.multiplyScalar(2/cp.dot(q));p[2]=cp.x;p[6]=cp.y;p[10]=cp.z+1;p[14]=cp.w;c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  const hide=[waterMesh,fxGroup,wxPts,aoM,ghost,exitMk,...noMirror].filter(o=>o&&o.visible),sm=renderer.shadowMap,nu=sm.needsUpdate,bg=scene.background,hd=CFX.uCfHdr.value,cc=renderer.getClearColor(new THREE.Color()),ca=renderer.getClearAlpha();
  for(const o of hide)o.visible=false;sm.needsUpdate=false;scene.background=null;CFX.uCfHdr.value=0;RFL.uRflOn.value=0;
  try{renderer.setRenderTarget(rflRT);renderer.setClearColor(0x000000,0);renderer.clear();renderer.render(scene,c);RFL.uRfl.value=rflRT.texture;RFL.uRflOn.value=1;rflAge=0}
  finally{renderer.setRenderTarget(null);renderer.setClearColor(cc,ca);scene.background=bg;sm.needsUpdate=nu;CFX.uCfHdr.value=hd;for(const o of hide)o.visible=true}
}
