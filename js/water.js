'use strict';
/* ---------- water: photo surface, rippling normals, sky and planar reflections, foam; frozen maps get photo ice ---------- */
let waterTex=null,waterAnim=false,shoreTex=null,waterMesh=null,waterBoxes=[];
const WATER_Y=-2.6;
const WTU={uWT:{value:null},uWN:{value:null},uIN:{value:null},uWTime:{value:0},uWOn:{value:0}};
(()=>{const L=new THREE.TextureLoader(),src={uWT:'tex/water_d.jpg',uWN:'tex/water_n.jpg',uIN:'tex/ice_n.jpg'},ks=Object.keys(src);let n=0;
  for(const k of ks){const t=L.load(src[k],()=>{if(++n===ks.length)WTU.uWOn.value=1});t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;WTU[k].value=t}})();
/* uRfl: the mirrored scene, uRflM: world position to its texture coordinates, uRflOn: 1 while it is being drawn, uSkyC: sky seen in the water */
const RFL={uRfl:{value:null},uRflM:{value:new THREE.Matrix4()},uRflOn:{value:0},uSkyC:{value:new THREE.Color()}};
function waterMat(M){
  const m=new THREE.MeshStandardMaterial({color:0xffffff,transparent:true,opacity:M.waterOp,roughness:M.ice?.2:.1,metalness:M.ice?.05:.12,envMapIntensity:M.ice?.6:.35,depthWrite:false});
  const tint=new THREE.Color(M.water),ice=M.ice?1:0;
  m.onBeforeCompile=sh=>{cfCompile(sh);Object.assign(sh.uniforms,WTU,RFL,G2()?GU:{},{uShore:{value:shoreTex},uWTint:{value:new THREE.Vector3(tint.r,tint.g,tint.b)},uIce:{value:ice}});
    sh.fragmentShader=(G2()&&ice?'precision highp sampler2DArray;\n#define CF_SNOW\nuniform sampler2DArray uGC,uGN;uniform vec4 uGT[11];uniform float uGL[11],uGZ[11];\n':'')+'uniform sampler2D uWT,uWN,uIN,uShore,uRfl;uniform float uWTime,uWOn,uIce,uRflOn;uniform vec3 uWTint,uSkyC;uniform mat4 uRflM;\n'+sh.fragmentShader
    .replace('#include <map_fragment>',`#include <map_fragment>
 float wD=texture2D(uShore,vCfW.xz/uCfSize).r;
 vec2 wUV=vCfW.xz/150.,wO1=vec2(uWTime*.010,uWTime*.004),wO2=vec2(-uWTime*.006,uWTime*.009),wUV2=mat2(.8,-.6,.6,.8)*wUV*1.37+vec2(.31,.67);
 vec4 wN1=vec4(.5),wN2=vec4(.5);
 if(uCfQ>.5){wN1=texture2D(uNz,vCfW.xz/900.+wO1*.6);wN2=texture2D(uNz,vCfW.zx/210.+wO2);}
 vec3 wC;float wE=wD;
 float wSn=0.;vec2 wSs=vec2(0.);
 /* ice: clear and dark with milky patches and pressure cracks, whiter at the banks, snow blown over it */
 if(uIce>.5){vec2 p=vCfW.xz;vec4 a=texture2D(uNz,p/560.),b=texture2D(uNz,p.yx/190.+.3),c=texture2D(uNz,p/67.+.6);
  wC=mix(vec3(.085,.150,.185),vec3(.20,.30,.345),a.r*.55+b.g*.5);wC=mix(wC,vec3(.33,.43,.47),smoothstep(.45,.85,b.r*.55+c.g*.45)*.6);
  float k1=texture2D(uNz,p/930.+(b.rg-.5)*.035).b,k2=texture2D(uNz,p.yx/330.+(c.rg-.5)*.03+.17).b,k3=texture2D(uNz,p/104.+(c.rg-.5)*.05).b;
  wC=mix(wC,vec3(.52,.61,.65),clamp(smoothstep(.62,.98,k1)*.85+smoothstep(.70,1.,k2)*.55+smoothstep(.72,1.,k3)*.22,0.,1.));wC*=1.-smoothstep(.40,.62,k1)*smoothstep(.98,.70,k1)*.35;
  wC=mix(vec3(.46,.53,.57),wC,smoothstep(.0,.30,wD+(c.r-.5)*.16));
  wSn=smoothstep(.47,.70,a.g*.50+b.g*.30+c.r*.20+(1.-smoothstep(.0,.42,wD))*.20);vec3 sc=vec3(.50,.53,.58);
#ifdef CF_SNOW
  {vec4 s=texture(uGC,vec3(p*uGZ[0]/${G_TILE}.,uGL[0]));sc=s.rgb*uGT[0].rgb*.93;wSn=smoothstep(.28,.72,wSn+(s.a-.5)*.7*(1.-abs(wSn*2.-1.)));wSs=(texture(uGN,vec3(p*uGZ[0]/${G_TILE}.,uGL[0])).rg*2.-1.)*1.5*wSn;}
#endif
  wC=mix(wC,sc,wSn);}
 else{wC=(texture2D(uWT,wUV+wO1).rgb+texture2D(uWT,wUV2+wO2).rgb)*.5;wC*=mix(vec3(1.),uWTint/vec3(.311,.423,.561),.45);
   if(uCfQ>.5){wE=wD-wN2.g*.06-texture2D(uNz,vCfW.xz/64.+.5).r*.14;wC=mix(uWTint*vec3(1.10,1.02,.78)*.50,uWTint*vec3(.62,.78,.80)*(.20+wN1.r*.16),smoothstep(.0,.60,wE));wC=mix(vec3(dot(wC,vec3(.3,.5,.2))),wC,.72);}
   else{float l=dot(wC,vec3(.33));wC=mix(uWTint*vec3(1.05,1.02,.80)*.52,uWTint*vec3(.60,.80,.90)*.34,smoothstep(.0,.55,wD))*(.55+l*1.5);}}
 float wF=uIce>.5?0.:smoothstep(.16,.02,wD)*smoothstep(.25,.6,dot(texture2D(uWT,wUV*2.3+wO2*1.5).rgb,vec3(.33)));
 if(uCfQ>.5&&uIce<.5)wF=smoothstep(.0,.025,wE)*smoothstep(.11,.025,wE)*smoothstep(.34,.62,texture2D(uNz,vCfW.xz/25.+wO2*3.1).g*.55+texture2D(uNz,vCfW.xz/61.+wO2*2.6).b*.6)*.62*smoothstep(.42,.66,texture2D(uNz,vCfW.xz/370.+.7).g);
 diffuseColor.rgb=mix(diffuseColor.rgb*uWTint,mix(wC,vec3(.86,.9,.92),wF*.7),uWOn);
 diffuseColor.a=mix(diffuseColor.a,uIce>.5?.97:clamp(mix(uCfQ>.5?.52:.45,.95,smoothstep(.0,uCfQ>.5?.5:.45,wE))+wF*.4,0.,1.),uWOn);if(uCfQ>.5&&uIce<.5)diffuseColor.a*=smoothstep(.0,.045,wE);`)
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 vec3 wn=vec3(0.,0.,1.);
 if(uWOn>.5){vec3 n1,n2;
  if(uIce>.5){n1=texture2D(uIN,wUV*1.4).xyz*2.-1.;n1.xy=n1.xy*.34*(1.-wSn);n2=n1;}
  else{n1=texture2D(uWN,wUV*4.9+wO1*4.1).xyz*2.-1.;n2=texture2D(uWN,wUV2*4.3+wO2*4.1).xyz*2.-1.;n2.xy=n2.xy*mat2(.8,-.6,.6,.8);
   if(uCfQ>.5){vec3 n3=texture2D(uWN,wUV*13.7-wO2*11.).xyz*2.-1.;n1+=n3*.6;vec2 l1=texture2D(uWN,wUV*1.15+wO1*1.9).xy*2.-1.,l2=texture2D(uWN,wUV2*.83-wO1*1.5).xy*2.-1.;n1.xy+=(l1+l2)*(.35+wN1.g*1.1);}}
  wn=normalize(n1+n2);wn.xy*=uIce>.5?.8:uCfQ>.5?.40:.45;
  /* ripples darker on the side turned away from the light, or the water looks like glass from this steep */
  if(uIce<.5&&uCfQ>.5)diffuseColor.rgb*=1.+clamp((wn.x*.55+wn.y*.8)*3.4,-.5,1.1);
  vec3 tx=(viewMatrix*vec4(1.,0.,0.,0.)).xyz,tz=(viewMatrix*vec4(0.,0.,1.,0.)).xyz;
  tx=normalize(tx-normal*dot(normal,tx));tz=normalize(tz-normal*dot(normal,tz));
  normal=normalize(tx*wn.x+tz*wn.y+normal*wn.z);if(uIce>.5)normal=normalize(normal+(viewMatrix*vec4(wSs.x,0.,wSs.y,0.)).xyz);}`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness,.9,wSn);')
    /* reflections go on after tone mapping, because the mirrored scene is already tone mapped */
    .replace('#include <tonemapping_fragment>',`#include <tonemapping_fragment>
 if(uCfQ>.5){float mk=smoothstep(.12,.3,dot(uWTint,vec3(.333))),fr=pow(1.-clamp(dot(geometry.normal,geometry.viewDir),0.,1.),3.);
  vec3 rc=uSkyC;float ra=uIce>.5?(.07+fr*.5)*(1.-wSn):.06+fr*.7;
  if(uRflOn>.5){vec4 q=uRflM*vec4(vCfW,1.);vec2 uv=q.xy/q.w+wn.xy*(uIce>.5?.012:.03);vec4 r=texture2D(uRfl,clamp(uv,.002,.998));vec2 ed=min(uv,1.-uv);r.a*=smoothstep(-.06,0.,min(ed.x,ed.y));
   rc=mix(uSkyC,r.rgb,r.a);ra=mix(ra,uIce>.5?(.22+fr*.5)*(1.-wSn):.42+fr*.5,r.a);}
  ra*=mk*(1.-wF*.8)*smoothstep(0.,.1,wD+.03);gl_FragColor.rgb=mix(gl_FragColor.rgb,rc,ra);gl_FragColor.a=mix(gl_FragColor.a,1.,ra);}`)};
  m.customProgramCacheKey=()=>'cfwater';
  return m;
}
function buildWater(){
  waterTex=null;waterMesh=null;waterBoxes=[];if(shoreTex){shoreTex.dispose();shoreTex=null}const M=curMap;waterAnim=false;if(M.chasm||!ter.some(t=>t===2))return;
  /* depth map: how far the river bed sits below the water line (shallows are lighter and see-through, foam at the shore) */
  const R=TOUCH?256:GFX==='low'?512:1024,c=document.createElement('canvas');c.width=c.height=R;const x=c.getContext('2d'),img=x.createImageData(R,R);
  for(let j=0;j<R;j++)for(let i=0;i<R;i++){const k=ter[((j+.5)/R*MH|0)*MW+((i+.5)/R*MW|0)],d=k!==2&&k!==5?0:Math.max(0,Math.min(1,(WATER_Y-hAt((i+.5)/R*WW,(j+.5)/R*WH))/9)),o=(j*R+i)*4;img.data[o]=img.data[o+1]=img.data[o+2]=d*255;img.data[o+3]=255}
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
   It is redrawn on the frames that do not redraw the sun's shadows, so the two costs never land on the same frame,
   except when the view has jumped to another place. ---------- */
let rflRT=null,rflAge=1e9;const rflAt=new THREE.Vector3();
const rflCam=new THREE.PerspectiveCamera(),rflPM=new THREE.Matrix4(),rflFr=new THREE.Frustum(),rflPl=new THREE.Plane(),rflQ=new THREE.Vector4(),
  rflBias=new THREE.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function reflectTick(){
  rflAge++;
  if(!reflectOn()||!waterMesh){RFL.uRflOn.value=0;return}
  rflPM.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);rflFr.setFromProjectionMatrix(rflPM);
  if(!waterBoxes.some(b=>rflFr.intersectsBox(b))){RFL.uRflOn.value=0;return}
  const e=camera.matrixWorld.elements;if(RFL.uRflOn.value&&rflAge<4&&renderer.shadowMap.needsUpdate&&Math.abs(e[12]-rflAt.x)+Math.abs(e[13]-rflAt.y)+Math.abs(e[14]-rflAt.z)<60)return;
  rflAt.set(e[12],e[13],e[14]);
  const w=Math.max(2,W*renderer.getPixelRatio()>>1),h=Math.max(2,H*renderer.getPixelRatio()>>1);
  if(!rflRT)rflRT=new THREE.WebGLRenderTarget(w,h,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,format:THREE.RGBAFormat});
  if(rflRT.width!==w||rflRT.height!==h)rflRT.setSize(w,h);
  /* mirror the camera in the plane y = WATER_Y */
  const c=rflCam;c.position.set(e[12],2*WATER_Y-e[13],e[14]);
  c.up.set(e[4],-e[5],e[6]);c.lookAt(e[12]-e[8],2*WATER_Y-(e[13]-e[9]),e[14]-e[10]);c.updateMatrixWorld();c.matrixWorldInverse.copy(c.matrixWorld).invert();
  c.near=camera.near;c.far=camera.far;c.projectionMatrix.copy(camera.projectionMatrix);
  RFL.uRflM.value.copy(rflBias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
  /* cut everything below the water line off with a slanted near plane */
  rflPl.set(_Y,-(WATER_Y+.3)).applyMatrix4(c.matrixWorldInverse);
  const p=c.projectionMatrix.elements,cp=rflQ.set(rflPl.normal.x,rflPl.normal.y,rflPl.normal.z,rflPl.constant),
    q=new THREE.Vector4((Math.sign(cp.x)+p[8])/p[0],(Math.sign(cp.y)+p[9])/p[5],-1,(1+p[10])/p[14]);
  cp.multiplyScalar(2/cp.dot(q));p[2]=cp.x;p[6]=cp.y;p[10]=cp.z+1;p[14]=cp.w;c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  const hide=[waterMesh,fxGroup,wxPts,aoM,ghost,exitMk,...noMirror].filter(o=>o&&o.visible),sm=renderer.shadowMap,nu=sm.needsUpdate,bg=scene.background,hd=CFX.uCfHdr.value,cc=renderer.getClearColor(new THREE.Color()),ca=renderer.getClearAlpha();
  /* only what stands beside water can show up in it */
  for(const g of entGroup.children)if(g.visible&&!waterNear(g.position.x,g.position.z))hide.push(g);
  const part=[];for(const b of BATCH)if(b.im.visible){if(!b.nWet)hide.push(b.im);else if(b.nWet<b.im.count){part.push([b.im,b.im.count]);b.im.count=b.nWet}}
  for(const o of hide)o.visible=false;sm.needsUpdate=false;scene.background=null;CFX.uCfHdr.value=0;RFL.uRflOn.value=0;
  try{renderer.setRenderTarget(rflRT);renderer.setClearColor(0x000000,0);renderer.clear();renderer.render(scene,c);RFL.uRfl.value=rflRT.texture;RFL.uRflOn.value=1;rflAge=0}
  finally{renderer.setRenderTarget(null);renderer.setClearColor(cc,ca);scene.background=bg;sm.needsUpdate=nu;CFX.uCfHdr.value=hd;for(const o of hide)o.visible=true;for(const [im,n] of part)im.count=n}
}
