'use strict';
/* ---------- lifelike surface shading, shared by every lit material (render.js hooks it in through cfCompile) ----------
   procedural noise, roughness variation, soft sun shadows, light through leaves and crystal, rim light, wet ground, caustics.
   All of it is cosmetic: nothing here is read by the simulation, and nothing here draws from rng().
   Everything is switched by uniforms, so changing the quality level never recompiles a shader. */
/* one tileable noise texture feeds every effect: r and g = soft fractal noise, b = bright web (caustics), a = leaf-sized clumps */
const NZ_TEX=(()=>{
  const N=256,D=new Uint8Array(N*N*4),h=(x,y,s)=>{let n=Math.imul(x,374761393)^Math.imul(y,668265263)^Math.imul(s,1274126177);n=Math.imul(n^n>>>13,1274126177);return ((n^n>>>16)>>>0)/4294967296};
  const val=(x,y,p,s)=>{const fx=x*p/N,fy=y*p/N,ix=Math.floor(fx),iy=Math.floor(fy),u=fx-ix,v=fy-iy,a=u*u*(3-2*u),b=v*v*(3-2*v),jx=(ix+1)%p,jy=(iy+1)%p;
    return (h(ix,iy,s)*(1-a)+h(jx,iy,s)*a)*(1-b)+(h(ix,jy,s)*(1-a)+h(jx,jy,s)*a)*b};
  const fbm=(x,y,p,s)=>{let t=0,a=.5;for(let o=0;o<5;o++){t+=a*val(x,y,p<<o,s+o);a*=.5}return t/.96875};
  /* distances to the two nearest scattered points */
  const cell=(x,y,p,s)=>{const fx=x*p/N,fy=y*p/N,ix=Math.floor(fx),iy=Math.floor(fy);let a=9,b=9;
    for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const cx=(ix+i+p)%p,cy=(iy+j+p)%p,d=Math.hypot(ix+i+h(cx,cy,s)-fx,iy+j+h(cx,cy,s+1)-fy);if(d<a){b=a;a=d}else if(d<b)b=d}return [a,b]};
  const by=v=>Math.max(0,Math.min(255,v*255));
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){const o=(y*N+x)*4,r=fbm(x,y,4,11),g=fbm(x,y,6,47);
    D[o]=by((r-.5)*1.9+.5);D[o+1]=by((g-.5)*1.9+.5);
    const [a,b]=cell(x+(r-.5)*26,y+(g-.5)*26,9,83),w=1-Math.min(1,(b-a)/.42);D[o+2]=by(w*w*w);
    D[o+3]=by(1.15-cell(x,y,30,131)[0]*1.35)}
  const t=new THREE.DataTexture(D,N,N,THREE.RGBAFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t})();
/* uCfQ: 1 = these effects on (High, Medium), 0 = plain shading (Low). uCfHdr: extra brightness of glowing parts for bloom.
   uCfPen: how fast the sun's shadows soften with distance. uCfWet: rain-soaked ground. uCfSnw: snow lies on the towns. uCfCaus: caustics on river beds.
   uCfCl: shadows of clouds that drift over the land: where they are (x, y), how large (z), how dark (w, 0 = none). */
const CFX={uNz:{value:NZ_TEX},uCfQ:{value:0},uCfHdr:{value:0},uCfPen:{value:0},uCfWet:{value:0},uCfCaus:{value:0},uCfT:{value:0},uCfCl:{value:new THREE.Vector4(0,0,1/1500,0)},
  /* uCfTb: where crystal grows (ground.js), uCfTbK: how strongly it lights what stands in it */
  uCfTb:{value:null},uCfTbK:{value:0},uCfDirt:{value:new THREE.Vector3(.4,.35,.26)},uCfSnw:{value:0},uCfCov:{value:new THREE.Vector4(.4,.4,.3,0)},
  /* light thrown by explosions and shots (fx.js): place and reach, colour, how many */
  uFxL:{value:[0,1,2,3].map(()=>new THREE.Vector4())},uFxC:{value:[0,1,2,3].map(()=>new THREE.Vector3())},uFxN:{value:0}};
const SHADE_PARS=`uniform sampler2D uNz,uCfTb;uniform float uCfTbK,uCfQ,uCfHdr,uCfWet,uCfCaus,uCfT,uCfSnw;uniform vec3 uCfDirt;uniform vec4 uCfCov,uCfCl,uFxL[4];uniform vec3 uFxC[4];uniform float uFxN;
float cfCloud(vec2 p){vec2 q=texture2D(uNz,p*uCfCl.z+uCfCl.xy).rg;return 1.-uCfCl.w*smoothstep(.45,.66,q.r*.72+q.g*.28);}
vec3 cfToView(vec3 d){return normalize((viewMatrix*vec4(d,0.)).xyz);}
vec3 cfFlash(vec3 p,vec3 n){vec3 s=vec3(0.);for(int i=0;i<4;i++){if(float(i)>=uFxN)break;vec3 d=uFxL[i].xyz-p;float q=dot(d,d)/(uFxL[i].w*uFxL[i].w);if(q<1.){float a=1.-q;s+=uFxC[i]*a*a/(1.+9.*q)*(.3+.7*max(0.,dot(n,cfToView(normalize(d)))));}}return s;}
/* light passing through thin material: soft wrap on the shaded side plus a glow when looking toward the sun */
vec3 cfSSS(vec3 L,vec3 V,vec3 N,vec3 sun,vec3 tint){float d=dot(N,L),w=clamp((d+.6)/1.6,0.,1.)-clamp(d,0.,1.),b=pow(clamp(dot(V,-normalize(L+N*.35)),0.,1.),3.);return sun*tint*(w*.6+b*1.3);}
`;
/* runs after the lights are summed: a sky-coloured rim where a surface turns away from the camera (fresnel) */
const SHADE_RIM=`
#if NUM_DIR_LIGHTS > 0
 if(uCfCl.w>0.){float c=cfCloud(vCfW.xz);reflectedLight.directDiffuse*=c;reflectedLight.directSpecular*=c;}
#endif
#if NUM_HEMI_LIGHTS > 0
 if(uFxN>.5)reflectedLight.directDiffuse+=diffuseColor.rgb*cfFlash(vCfW,geometry.normal);
 if(uCfQ>.5){float cfF=pow(1.-clamp(dot(geometry.normal,geometry.viewDir),0.,1.),3.);
  /* green light from a crystal field, strongest from below. The ground has looked that up already */
  if(uCfTbK>0.){float g=CF_TB;if(g>.02)reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(.07,.62,.20)*g*uCfTbK*(.60-.48*dot(geometry.normal,cfToView(vec3(0.,1.,0.))))*smoothstep(70.,8.,vCfW.y);}
  reflectedLight.indirectSpecular+=hemisphereLights[0].skyColor*cfF*(.5+.5*dot(geometry.normal,cfToView(vec3(0.,1.,0.))))*(1.-roughnessFactor*.55)*CF_RIM;}
#endif`;
/* percentage-closer soft shadows: crisp where an object touches the ground, softer the further the shadow falls.
   Replaces three.js's fixed-width filter while uCfPen is above 0. */
(()=>{const k='shadowmap_pars_fragment',head='float getShadow( sampler2D shadowMap',src=THREE.ShaderChunk[k],at=src.indexOf(head),mark='if ( frustumTest ) {',m=src.indexOf(mark,at),tail=/#endif\s*\}\s*return shadow;/;
  if(at<0||m<0||!tail.test(src.slice(m))){console.warn('soft shadows unavailable');return}
  const pcss=`
float cfSoft(sampler2D map,vec2 size,vec3 c){
  float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,bl=0.,n=0.;
  /* how far to look for what casts the shadow: the same distance on the ground whatever the size of the shadow map */
  float k=max(1.,2048./size.x),s0=.0034*k;
  for(int i=0;i<8;i++){float f=float(i),t=a+f*2.39996,r=sqrt((f+.5)/8.)*s0;float z=unpackRGBAToDepth(texture2D(map,c.xy+vec2(cos(t),sin(t))*r));
    if(z<c.z-r*.4){bl+=z;n+=1.;}}
  if(n<.5)return 1.;
  float w=clamp((c.z-bl/n)*uCfPen,1.1/size.x,.0044*k),s=0.;
  /* outer points first: where the first four are dark as well, deep in a shadow, the rest is not worth looking at */
  for(int i=0;i<16;i++){float f=float(i),t=a+f*2.39996,r=sqrt((15.5-f)/16.)*w;s+=texture2DCompare(map,c.xy+vec2(cos(t),sin(t))*r,c.z-r*.4);if(i==3&&n>7.5&&s<.01)return 0.;}
  return s/16.;
}
`;
  THREE.ShaderChunk[k]=(src.slice(0,at)+pcss+src.slice(at,m)+mark+'\n if(uCfPen>0.){shadow=cfSoft(shadowMap,shadowMapSize,shadowCoord.xyz);}else{'+src.slice(m+mark.length).replace(tail,`#endif
}}
/* every block of two by two pixels shares its samples: four times as many, so wide soft edges have no grain */
#if __VERSION__ >= 300
 if(uCfPen>0.){vec2 cq=mod(floor(gl_FragCoord.xy),2.)-.5;shadow-=dFdx(shadow)*cq.x;shadow=clamp(shadow-dFdy(shadow)*cq.y,0.,1.);}
#endif
return shadow;`))
    .replace('#ifdef USE_SHADOWMAP','#ifdef USE_SHADOWMAP\nuniform float uCfPen;')})();
/* crystal: like cloudy green glass. What one sees inside (clouds, bright cracks) shifts with the view; the light sits deep in the
   body and gathers in the points; edges catch a thin line of light. All of a field breathes slowly */
function crystalCompile(sh){cfCompile(sh);
  sh.vertexShader='attribute vec4 cr;attribute float crh;varying vec4 vCr;varying float vCy;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vCy=crh;vCr=cr;');
  sh.fragmentShader='varying vec4 vCr;varying float vCy;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 float cfEd=min(min(vCr.x,vCr.y),vCr.z*1.5),cfLn=smoothstep(.075,.012,cfEd),cfHt=clamp(vCy,0.,1.),cfIn,cfCk;
 {vec3 cV=normalize(cameraPosition-vCfW);vec2 cu=vec2(vCr.x*.8+vCr.w*11.,vCfW.y*.052+vCr.w*3.)+vec2(dot(cV.xz,vec2(.6,.8)),cV.y)*.5;
  float v=texture2D(uNz,cu*vec2(.17,.21)).g,q=texture2D(uNz,cu.yx*vec2(.12,.34)+vCr.w*5.).r;cfCk=smoothstep(.30,.95,texture2D(uNz,cu*vec2(.42,.15)+.3).b)*(.35+.65*cfHt);
  cfIn=clamp(cfHt*.62+(v-.46)*1.5+(vCr.w-.5)*.55,0.,1.);
  vec3 c=mix(vec3(.002,.050,.020),vec3(.008,.22,.055),smoothstep(.05,.60,cfIn));c=mix(c,vec3(.060,.66,.105),smoothstep(.50,1.05,cfIn));
  c*=max(.28,.42+.92*vCr.w+(q-.5)*.95);diffuseColor.rgb*=mix(c,vec3(.26,.92,.26),clamp(cfLn*(.10+.45*cfHt)+cfCk*.25,0.,1.));}`)
  .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 totalEmissiveRadiance*=(.04+pow(cfIn,2.6)*1.45+cfCk*.42+cfLn*(.06+cfHt*.66))*max(1.,.65+uCfTbK*.40)*(.90+.16*sin(uCfT*1.1+vCfW.x*.031+vCfW.z*.023));`)
  .replace('#include <aomap_fragment>',`#include <aomap_fragment>
 reflectedLight.indirectDiffuse*=.30+.70*smoothstep(-.05,.5,cfHt);
#if NUM_DIR_LIGHTS > 0
 if(uCfQ>.5){float e=pow(1.-abs(dot(geometry.normal,geometry.viewDir)),3.);
  reflectedLight.directDiffuse+=cfSSS(directionalLights[0].direction,geometry.viewDir,geometry.normal,mix(directionalLights[0].color,directLight.color,.4),vec3(.02,.44,.09)*(.10+cfHt*.6));
  reflectedLight.indirectSpecular+=vec3(.28,1.,.38)*e*.20;}
#endif`)}
/* which cover settles on rocks, dirt colour and wetness for the current map and weather (called from applyBiome) */
function shadeBiome(){const M=curMap,k=pickWx==='storm'?wxKind():'';
  CFX.uCfDirt.value.set(M.dirt[0]/255*.72,M.dirt[1]/255*.72,M.dirt[2]/255*.72);if(M.ice)CFX.uCfDirt.value.set(.62,.66,.72);
  if(M.ice)CFX.uCfCov.value.set(.86,.9,.96,.92);else if(M.dry)CFX.uCfCov.value.set(M.gb[0]/255*.85,M.gb[1]/255*.85,M.gb[2]/255*.85,.6);else CFX.uCfCov.value.set(M.moss[0]/255*1.05,M.moss[1]/255*1.05,M.moss[2]/255*.95,.6);
  CFX.uCfWet.value=k==='rain'?1:0;CFX.uCfSnw.value=M.ice&&GFX!=='low'?1:0;
  /* clouds: large patches in clear weather, a torn cover in rain and snow, none in a sandstorm; faint in moonlight */
  const cl=CFX.uCfCl.value;cl.w=GFX==='low'?0:pickWx==='night'?.30:k==='sand'?0:k?.34:M.dry?.38:.46;
  CFX.uCfTbK.value=GFX==='low'||!CFX.uCfTb.value?0:pickWx==='night'?1.7:pickWx==='storm'?1.2:.85;MISTU.uK.value=GFX==='low'?0:pickWx==='night'?.30:.30;MISTU.uC.value.setRGB(...(pickWx==='night'?[.030,.20,.075]:pickWx==='storm'?[.10,.36,.17]:[.17,.52,.25]));
  /* the crater's "water" is a dark chasm: no caustics there, and none under ice */
  const w=new THREE.Color(M.water);CFX.uCfCaus.value=M.ice||w.r+w.g+w.b<.5?0:pickWx==='night'?.5:pickWx==='storm'?.25:1}
