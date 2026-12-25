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
   uCfPen: how fast the sun's shadows soften with distance. uCfWet: rain-soaked ground. uCfCaus: caustics on river beds. */
const CFX={uNz:{value:NZ_TEX},uCfQ:{value:0},uCfHdr:{value:0},uCfPen:{value:0},uCfWet:{value:0},uCfCaus:{value:0},uCfT:{value:0},
  uCfDirt:{value:new THREE.Vector3(.4,.35,.26)},uCfCov:{value:new THREE.Vector4(.4,.4,.3,0)}};
const SHADE_PARS=`uniform sampler2D uNz;uniform float uCfQ,uCfHdr,uCfWet,uCfCaus,uCfT;uniform vec3 uCfDirt;uniform vec4 uCfCov;
vec3 cfToView(vec3 d){return normalize((viewMatrix*vec4(d,0.)).xyz);}
/* light passing through thin material: soft wrap on the shaded side plus a glow when looking toward the sun */
vec3 cfSSS(vec3 L,vec3 V,vec3 N,vec3 sun,vec3 tint){float d=dot(N,L),w=clamp((d+.6)/1.6,0.,1.)-clamp(d,0.,1.),b=pow(clamp(dot(V,-normalize(L+N*.35)),0.,1.),3.);return sun*tint*(w*.6+b*1.3);}
`;
/* runs after the lights are summed: a sky-coloured rim where a surface turns away from the camera (fresnel) */
const SHADE_RIM=`
#if NUM_HEMI_LIGHTS > 0
 if(uCfQ>.5){float cfF=pow(1.-clamp(dot(geometry.normal,geometry.viewDir),0.,1.),3.);
  reflectedLight.indirectSpecular+=hemisphereLights[0].skyColor*cfF*(.5+.5*dot(geometry.normal,cfToView(vec3(0.,1.,0.))))*(1.-roughnessFactor*.55)*CF_RIM;}
#endif`;
/* percentage-closer soft shadows: crisp where an object touches the ground, softer the further the shadow falls.
   Replaces three.js's fixed-width filter while uCfPen is above 0. */
(()=>{const k='shadowmap_pars_fragment',head='float getShadow( sampler2D shadowMap',src=THREE.ShaderChunk[k],at=src.indexOf(head),mark='if ( frustumTest ) {',m=src.indexOf(mark,at),tail=/#endif\s*\}\s*return shadow;/;
  if(at<0||m<0||!tail.test(src.slice(m))){console.warn('soft shadows unavailable');return}
  const pcss=`
float cfSoft(sampler2D map,vec2 size,vec3 c){
  float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,bl=0.,n=0.;
  float s0=7./size.x;
  for(int i=0;i<8;i++){float f=float(i),t=a+f*2.39996,r=sqrt((f+.5)/8.)*s0;float z=unpackRGBAToDepth(texture2D(map,c.xy+vec2(cos(t),sin(t))*r));
    if(z<c.z-r*.4){bl+=z;n+=1.;}}
  if(n<.5)return 1.;
  float w=clamp((c.z-bl/n)*uCfPen,1.1/size.x,9./size.x),s=0.;
  for(int i=0;i<16;i++){float f=float(i),t=a+f*2.39996,r=sqrt((f+.5)/16.)*w;s+=texture2DCompare(map,c.xy+vec2(cos(t),sin(t))*r,c.z-r*.4);}
  return s/16.;
}
`;
  THREE.ShaderChunk[k]=(src.slice(0,at)+pcss+src.slice(at,m)+mark+'\n if(uCfPen>0.){shadow=cfSoft(shadowMap,shadowMapSize,shadowCoord.xyz);}else{'+src.slice(m+mark.length).replace(tail,'#endif\n}}\nreturn shadow;'))
    .replace('#ifdef USE_SHADOWMAP','#ifdef USE_SHADOWMAP\nuniform float uCfPen;')})();
/* rocks: chipped relief from noise projected along all three axes, weathered bands, and sand, snow or moss settled on top */
function rockCompile(sh){cfCompile(sh);
  sh.fragmentShader=sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec3 cfWN=vec3(0.,1.,0.);float cfH=.5;
 if(uCfQ>.5){cfWN=normalize(cross(dFdx(vCfW),dFdy(vCfW)));vec3 bw=abs(cfWN);bw/=bw.x+bw.y+bw.z;vec3 q=vCfW/62.;
  vec4 nx=texture2D(uNz,q.zy),ny=texture2D(uNz,q.xz),nz=texture2D(uNz,q.xy),n=nx*bw.x+ny*bw.y+nz*bw.z;
  vec4 f=texture2D(uNz,q.zy*3.7)*bw.x+texture2D(uNz,q.xz*3.7)*bw.y+texture2D(uNz,q.xy*3.7)*bw.z;
  cfH=n.r*.65+f.g*.35;
  float band=texture2D(uNz,vec2(vCfW.y/70.+n.g*.12,.37)).r;
  diffuseColor.rgb*=.86+cfH*.75+(band-.5)*.5;
  float cov=smoothstep(.5,1.05,cfWN.y+(n.g-.5)*1.5+(f.r-.5)*.5)*uCfCov.a;
  diffuseColor.rgb=mix(diffuseColor.rgb,uCfCov.rgb*(.75+f.r*.5),cov);diffuseColor.rgb*=1.-uCfWet*.3;}`)
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n if(uCfQ>.5)roughnessFactor=mix(clamp(1.12-cfH*.55,.45,1.),.3,uCfWet*.7);')
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 if(uCfQ>.5){vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),tA=cross(sy,normal),tB=cross(normal,sx);float dt=dot(sx,tA);
  float k=9.*min(1.,500./length(vViewPosition));normal=normalize(abs(dt)*normal-k*sign(dt)*(dFdx(cfH)*tA+dFdy(cfH)*tB));}`)}
/* leaves: clumps of light and dark, ragged outlines, and sunlight shining through */
function leafCompile(sh){cfCompile(sh);
  sh.fragmentShader=sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 float cfLf=.5;if(uCfQ>.5){vec2 q=vec2(vCfW.x+vCfW.y*.63,vCfW.z-vCfW.y*.58);cfLf=texture2D(uNz,q/74.).a*.7+texture2D(uNz,q.yx/31.).a*.3;diffuseColor.rgb*=.5+cfLf*1.05;}`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 if(uCfQ>.5){float nv=abs(dot(normalize(normal),normalize(vViewPosition)));if(cfLf<.62*(1.-smoothstep(.05,.6,nv)))discard;
  normal=normalize(normal+cfToView(vec3(cfLf-.5,.25,.5-cfLf))*.55);}`)
  .replace('#include <aomap_fragment>',`#include <aomap_fragment>
#if NUM_DIR_LIGHTS > 0
 if(uCfQ>.5)reflectedLight.directDiffuse+=cfSSS(directionalLights[0].direction,geometry.viewDir,geometry.normal,mix(directionalLights[0].color,directLight.color,.55),diffuseColor.rgb*vec3(1.5,1.35,.55)*(.5+cfLf*.7));
#endif`)}
/* crystal: dark, dense base and bright thin tips, light scattering inside, veins, and a glassy edge */
function crystalCompile(sh){cfCompile(sh);
  sh.vertexShader='varying float vCy;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vCy=position.y/1.6;');
  sh.fragmentShader='varying float vCy;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 float cfVn=0.;if(uCfQ>.5){cfVn=texture2D(uNz,vec2(vCfW.x+vCfW.z,vCfW.y*.7-vCfW.x*.4)/38.).b;diffuseColor.rgb*=mix(vec3(.22,.14,.42),vec3(.95,.85,1.),smoothstep(-.05,1.05,vCy));}`)
  .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 if(uCfQ>.5)totalEmissiveRadiance*=.12+pow(clamp(vCy,0.,1.),1.6)*.95+cfVn*.8;`)
  .replace('#include <aomap_fragment>',`#include <aomap_fragment>
#if NUM_DIR_LIGHTS > 0
 if(uCfQ>.5){float e=pow(1.-abs(dot(geometry.normal,geometry.viewDir)),2.5);
  reflectedLight.directDiffuse+=cfSSS(directionalLights[0].direction,geometry.viewDir,geometry.normal,mix(directionalLights[0].color,directLight.color,.4),vec3(.5,.13,.8)*(.15+vCy*.6));
  reflectedLight.indirectSpecular+=vec3(.75,.55,1.)*e*.4;}
#endif`)}
/* which cover settles on rocks, dirt colour and wetness for the current map and weather (called from applyBiome) */
function shadeBiome(){const M=curMap,k=pickWx==='storm'?wxKind():'';
  CFX.uCfDirt.value.set(M.dirt[0]/255*.72,M.dirt[1]/255*.72,M.dirt[2]/255*.72);if(M.ice)CFX.uCfDirt.value.set(.62,.66,.72);
  if(M.ice)CFX.uCfCov.value.set(.86,.9,.96,.92);else if(M.dry)CFX.uCfCov.value.set(M.gb[0]/255*.85,M.gb[1]/255*.85,M.gb[2]/255*.85,.6);else CFX.uCfCov.value.set(M.moss[0]/255*1.05,M.moss[1]/255*1.05,M.moss[2]/255*.95,.6);
  CFX.uCfWet.value=k==='rain'?1:0;
  /* the crater's "water" is a dark chasm: no caustics there, and none under ice */
  const w=new THREE.Color(M.water);CFX.uCfCaus.value=M.ice||w.r+w.g+w.b<.5?0:pickWx==='night'?.5:pickWx==='storm'?.25:1}
