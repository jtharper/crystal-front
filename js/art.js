'use strict';
/* ---------- Blender-made models with baked textures (sources in /blender) ----------
   models/NAME.glb     one mesh per moving part, plus empty nodes marking points (steam vents, crystal tanks...)
   models/NAME_c.webp  colour with dirt, wear and soft shadowing painted in; alpha = finish: 0 bare metal, .5 paint, 1 team paint
   models/NAME_n.jpg   red/green = normal, blue = roughness
   models/NAME_c2.webp, NAME_n2.jpg   the same at half size (see artHalf)
   models/NAME_e.webp  light: rgb = lamps in their own colour, alpha = lamps in the team colour
   Unit and building models are named TYPE_v, TYPE_s, TYPE_h (Vanguard, Syndicate, Helix) or TYPE_n (neutral). */
const ART={m:{},asked:{},failed:{},mats:{}},ART_VER={};
/* every model that exists (tools/build-web.mjs checks this list and publishes exactly these files) */
const ART_LIST=('airfield_h airfield_s airfield_v arty_h arty_s arty_v barracks_h barracks_s barracks_v bomber_h bomber_s bomber_v buggy_h buggy_s buggy_v c_flats c_office c_ruin c_tower c_works eng_h eng_s eng_v factory_h factory_s factory_v gren_h gren_s gren_v guard_h guard_s guard_v gunship_h gunship_s gunship_v harv_h harv_s harv_v htank_h htank_s htank_v m_mesa m_rocks mcv_h mcv_s mcv_v missile_h missile_s missile_v mlrs_h mlrs_s mlrs_v n_adobe2 n_adobe n_barn n_corner n_flats n_gas n_house n_shops n_villa outpost_h outpost_s outpost_v p_barrier p_bridge p_container p_crates p_drums p_fence p_fuel_depot p_lamp p_pillbox p_pole p_quay p_remains p_traps p_water_tower p_wreck_cars p_wreck_tank p_wreck_truck power_h power_s power_v radar_n refinery_h refinery_s refinery_v rifle_h rifle_s rifle_v rift_h rocket_h rocket_s rocket_v shield_v shrine_h shrine_s shrine_v sniper_h sniper_s sniper_v spike_n stank_s tank_h tank_s tank_v tech_h tech_s tech_v turret_h turret_s turret_v yard_h yard_s yard_v').split(/\s+/),ART_SET=new Set(ART_LIST);
const ART_NEU={spike:1,radar:1},artName=(type,f)=>type+'_'+(f<0||ART_NEU[type]?'n':'vsh'[f>>4]);
/* the model of a unit or building once it has loaded, else null (the caller then falls back to the older look) */
const artKey=(type,f)=>{const k=artName(type,f);return ART.m[k]?k:null};
const artURL=f=>'models/'+f+(ART_VER[f]?'?v='+ART_VER[f]:'');
/* a download that tries again: one lost packet must not cost the player a model */
async function artGet(u){for(let i=0;;i++){try{const r=await fetch(u);if(r.ok||r.status===404||i>1){if(!r.ok)throw Object.assign(new Error(u+' '+r.status),{end:true});return r}}catch(e){if(e.end||i>1)throw e}await new Promise(ok=>setTimeout(ok,500+i*1500))}}
/* Full-size textures only where the graphics card can pack them (pack.js). Half size on phones and on Low graphics, and for
   units where nobody could see the difference: soldiers are so small that they get more than one texture pixel per pixel however close
   the camera comes, vehicles only on very small windows. */
const artHalf=key=>{const u=UDEF[key.replace(/_[vshn]$/,'')];return TOUCH||GFX==='low'||!PACK.on||!!u&&(u.armor==='inf'||innerHeight*Math.min(1.5,devicePixelRatio||1)<700)};
/* Download a picture and put it into texture t, packed if possible, halved if asked. The copy in main memory is freed as soon as the
   graphics card has it. A single pixel takes its place, for the moment after the card has lost everything (artRetex then fetches it
   again): grey paint for the surface of a model, nothing at all for lamps, leaves and marks on the ground. */
const ART_DOT=[0,.5].map(a=>{const c=document.createElement('canvas');c.width=c.height=1;const x=c.getContext('2d');x.fillStyle='rgba(128,128,128,'+a+')';x.fillRect(0,0,1,1);return c});
async function artFill(t,f,half){
  let m=null,im=null;try{const b=await (await artGet(artURL(f))).blob();m=await packFile(b,half);if(!m)im=await picDecode(b,half)}catch(e){console.warn('texture fallback',f,e)}
  if(!m&&!im)im=await new Promise((ok,no)=>new THREE.ImageLoader().load(artURL(f),ok,undefined,no));
  const dot=ART_DOT[/^[a-su-z].*_[cn]2?\.\w+$/.test(f)?1:0],set=(o,L)=>{t.isCompressedTexture=!!L;t.format=L?THREE.RGBA_BPTC_Format:THREE.RGBAFormat;t.mipmaps=L||[];t.generateMipmaps=!L;t.image=o};
  t.dispose();set(m?{width:m[0].width,height:m[0].height}:im,m);t.size=t.image.width;
  t.onUpdate=()=>{if(G2()){const g=renderer.getContext();g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAX_LEVEL,t.mipmaps.length?t.mipmaps.length-1:1000)}if(t.image.close)t.image.close();set(dot)};
  t.anisotropy=TOUCH||GFX==='low'?1:ANISO;t.needsUpdate=true;return t}
function artTex(f,half){const t=new THREE.Texture();t.flipY=false;t.minFilter=THREE.LinearMipmapLinearFilter;return artFill(t,f,half)}
const artPics=(key,half)=>[[key+(half?'_c2':'_c')+'.webp'],[key+(half?'_n2':'_n')+'.jpg'],[key+'_e.webp',half]];
/* the size that fits has changed (graphics quality, window), or the graphics card has lost all of them (all): fetch the textures
   again, model by model in the background */
let artRetexP=Promise.resolve();
function artRetex(all){return artRetexP=artRetexP.then(async()=>{await PACK.ready;
  for(const key of Object.keys(ART.m)){const A=ART.m[key],half=artHalf(key);if(!all&&A.half===half)continue;A.half=half;
    await Promise.all(artPics(key,half).map((p,i)=>artFill(A['cne'[i]],...p))).catch(e=>{A.half=null;console.warn('textures',key,e)});if(all)artReady(key)}})}
{let t=0;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>artRetex(),1500)})}
/* surface shader: team paint, bare metal and lamps from the baked maps, plus the dust, snow and wetness of the current map. Where the
   normal map hardly differs from its blurred copy (nC) the copy is used: the squares left by the compression show in the glint of smooth shells */
const ART_MAP=`
 vec4 aC=texture2D(map,vUv);float aTm=clamp(aC.a*2.-1.,0.,1.),aMt=clamp(1.-aC.a*2.,0.,1.);vec3 aNr=texture2D(normalMap,vUv).xyz;float aRg=aNr.b;
 vec3 aB=mix(aC.rgb,aC.rgb*uTeam*1.25,aTm);float aSn=0.;
 if(uCfQ>.5){vec4 n1=texture2D(uNz,(vObj.xz+vObj.yy*vec2(.7,.5))/64.),n2=texture2D(uNz,vObj.zy/23.+.3),n3=texture2D(uNz,vObj.xz/5.2+vObj.yy*vec2(.23,.17));
  float up=smoothstep(.45,.9,vUp),sd=1.-smoothstep(.2,.55,abs(vUp));
  /* paint: bleached and blotchy in the large; chipped down to primer and steel along edges and seams, where the relief bends */
  aB*=1.+(n1.g-.5)*.30+(n2.r-.5)*.18+(n3.g-.5)*.14;aB=mix(aB,vec3(dot(aB,vec3(.34,.5,.16)))*1.10,aTm*.30*smoothstep(.40,.80,n1.r));
  float ed=smoothstep(.05,.20,length(aNr.xy-.5)),ch=smoothstep(.60,.72,n3.r*.56+n2.g*.22+ed*.24)*(.40+.32*aTm)*(1.-aMt);aB=mix(aB,vec3(.22,.21,.20)*(.6+n3.g*.9),ch);aMt=max(aMt,ch*.55);aRg=mix(aRg,.52,ch*.6);
  /* rain has washed soot down the walls and left dark rims where it stood on the roofs */
  float st=smoothstep(.46,.80,texture2D(uNz,vec2((vObj.x+vObj.z)*.085,vObj.y*.011+vObj.x*.003)).r)*sd*smoothstep(2.,16.,vObj.y);aB*=1.-st*.40;
  float pu=up*smoothstep(.07,.0,abs(n1.r*.7+n2.g*.3-.52));aB*=1.-pu*.20-up*smoothstep(.55,.85,n1.g)*.22;
  float du=(smoothstep(.45,.8,n1.r*.65+n2.g*.35)*(.10+.42*(1.-smoothstep(1.,14.,vObj.y)))+up*smoothstep(.42,.78,n1.g*.5+n3.g*.5)*.22)*(1.-uCfWet*.7);
  aB=mix(aB,uCfDirt*(.75+dot(aB,vec3(.33))*.5),du);aRg=clamp(aRg+du*.3+st*.15-uCfWet*.22,.05,1.);
  /* snow on roofs, ledges and floors of the towns, blown up against the walls */
  if(uSnow*uCfSnw>0.){float q=n1.r*.42+n1.g*.30+n3.g*.28;aSn=max(smoothstep(.45,.85,vUp)*smoothstep(.36,.47,q),.75*smoothstep(5.,.5,vObj.y+q*7.-2.5)*(1.-up));aB=mix(aB,vec3(.74,.80,.89)*(.82+q*.36),aSn);aMt*=1.-aSn;aRg=mix(aRg,.72,aSn);}}
 if(uDmg>0.){vec4 n1=texture2D(uNz,vObj.xz/41.+vObj.yy/57.),n2=texture2D(uNz,vObj.zy/17.+vObj.xx/29.);
  float s=smoothstep(.95-uDmg*.75,1.05-uDmg*.5,n1.g*.6+n2.r*.5);aB=mix(aB,vec3(.045,.04,.036)*(.6+n2.g),s*.92);aRg=mix(aRg,.95,s);aMt*=1.-s*.8;}
 diffuseColor.rgb*=aB;`;
function artCompile(U,sq,con){return sh=>{cfCompile(sh);Object.assign(sh.uniforms,U);
  sh.vertexShader='attribute float hgt;\nvarying vec3 vObj;\nvarying float vUp;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vObj=vec3(position.x,hgt,position.z);vUp=normal.y;');
  sh.fragmentShader='varying vec3 vObj;\nvarying float vUp;\nuniform sampler2D tE;\nuniform vec3 uTeam,uGlow;\nuniform float uPow,uDmg,uSnow;\n'+sh.fragmentShader
    .replace('#include <map_fragment>',ART_MAP)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=aRg*roughness;')
    .replace('#include <metalnessmap_fragment>','float metalnessFactor=aMt*.92+metalness*(1.-aMt);')
    .replace('#include <normal_fragment_maps>','vec2 aNx=aNr.xy;if(uCfQ>.5){vec2 nC=texture2D(normalMap,vUv,2.2).xy;aNx=mix(nC,aNx,smoothstep(.015,.05,distance(nC,aNx)));}vec3 mapN;mapN.xy=(aNx*2.-1.)*normalScale*(1.-aSn*.75);mapN.z=sqrt(max(0.,1.-dot(mapN.xy,mapN.xy)));normal=perturbNormal2Arb(-vViewPosition,normal,mapN,faceDirection);')
    .replace('#include <emissivemap_fragment>',`vec4 aE=texture2D(tE,vUv);float aV=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
 /* inside crystal and slurry the light drifts slowly through clouds and veins */
 if(uCfQ>.5){float cy=smoothstep(.02,.08,aE.g-max(aE.r,aE.b)*1.3);if(cy>0.){float q=texture2D(uNz,vObj.xz/46.+vec2(uCfT*.006,uCfT*.004)+vObj.yy*.03).r,k=texture2D(uNz,vObj.xz/15.-q*.3+vObj.yy*.06).b;aE.rgb*=mix(1.,.30+1.1*smoothstep(.25,.8,q)+k*.9,cy);}}
 totalEmissiveRadiance+=(aE.rgb*1.35+uGlow*aE.a*1.55)*uPow*(.34+.76*aV*aV);`);
  /* a building under construction (buildup.js) */
  if(con)sh.fragmentShader=sh.fragmentShader.replace(' diffuseColor.rgb*=aB;',CON_MAP).replace('*uPow*(.34+.76*aV*aV);','*uPow*(.34+.76*aV*aV)+cnC*cnG;').replace('void main() {',CON_PARS+'void main() {');
  if(sq){sh.vertexShader=sqVS(sh.vertexShader,1);sh.fragmentShader='varying float vDk;\n'+sh.fragmentShader.replace('diffuseColor.rgb*=aB;','diffuseColor.rgb*=aB*(1.-vDk);')}}}
/* one material per model, player colour and state. o.pow: lamps 0..1, o.dmg: soot 0..1, o.sq: soldiers of a squad (squad.js) */
const artEnv=s=>.9*(typeof WXE==='number'?s<0?WXE*WXE:WXE:1);
function artMat(key,s,o){o=o||{};const pw=o.pow==null?1:o.pow,dm=o.dmg||0,sq=!!o.sq,k=key+'|'+s+'|'+pw+'|'+dm+(sq?'|sq':'');if(ART.mats[k])return ART.mats[k];
  const A=ART.m[key],C=COLORS[s]||null,U={tE:{value:A.e},uTeam:{value:new THREE.Color(C?C.dark:0x8a8576)},uGlow:{value:new THREE.Color(C?C.ge:0xffc878)},uPow:{value:pw},uDmg:{value:dm},uSnow:{value:s<0?1:0}};
  const m=new THREE.MeshStandardMaterial({map:A.c,normalMap:A.n,roughness:1,metalness:.12,envMapIntensity:artEnv(s),skinning:!!A.rig&&!sq});if(sq)U.uBn={value:A.rig.at};
  m.onBeforeCompile=artCompile(U,sq);m.customProgramCacheKey=()=>sq?'squad':'art';m.userData.art={key,s,o:{pow:pw,dmg:dm},U};
  /* keep the shader hooks when the game clones materials (stealth fade, build ghost) */
  const ob=m.onBeforeCompile,ck=m.customProgramCacheKey;m.clone=function(){const c=THREE.MeshStandardMaterial.prototype.clone.call(this);c.onBeforeCompile=ob;c.customProgramCacheKey=ck;c.clone=this.clone;c.userData.art=null;return c};
  return ART.mats[k]=m}
function artLoad(key){
  if(ART.asked[key])return ART.asked[key];
  const geo=artGet(artURL(key+'.glb')).then(r=>r.arrayBuffer()).then(b=>new Promise((ok,no)=>new THREE.GLTFLoader().parse(b,'',ok,no)));geo.catch(()=>{});
  return ART.asked[key]=PACK.ready.then(()=>{const half=artHalf(key);return Promise.all([geo,half,...artPics(key,half).map(p=>artTex(...p))])}).then(([g,half,c,n,e])=>{
    const A={c,n,e,half,parts:[],pts:{}};
    for(const o of g.scene.children){const p=o.position;if(!o.isMesh){A.pts[o.name]=[p.x,p.y,p.z];continue}
      const q=o.geometry,P=q.attributes.position,h=new Float32Array(P.count);for(let i=0;i<P.count;i++)h[i]=P.getY(i)+p.y;
      q.setAttribute('hgt',new THREE.BufferAttribute(h,1));q.computeBoundingSphere();q.computeBoundingBox();A.parts.push({name:o.name,geo:q,at:p.clone()})}
    if(A.parts.some(p=>p.name==='shinL')){const lo=A.parts.filter(p=>p.name.startsWith('lo_')).map(p=>({name:p.name.slice(3),geo:p.geo,at:p.at}));A.parts=A.parts.filter(p=>!p.name.startsWith('lo_'));A.rig=artRig(A.parts);if(lo.length)A.rig.lo=artRig(lo).geo}
    ART.m[key]=A;if(artHalf(key)!==half)artRetex();return A}).catch(e=>{ART.failed[key]=1;console.warn('model failed to load: '+key,e);return null})}
/* soldiers: all parts joined into one mesh (one draw call), each part stiffly bound to its own bone. Parts called lo_... are a simpler copy for squads seen from far away */
const ART_BONES=['body','legL','shinL','legR','shinR','gun'],ART_BPAR=[-1,0,1,0,3,0];
function artRig(parts){
  const P=ART_BONES.map(n=>parts.find(p=>p.name===n)).map((p,i)=>p||{name:ART_BONES[i],at:new THREE.Vector3(),geo:null}),L=P.filter(p=>p.geo);
  const nv=L.reduce((a,p)=>a+p.geo.attributes.position.count,0),ni=L.reduce((a,p)=>a+p.geo.index.count,0);
  const pos=new Float32Array(nv*3),nrm=new Int8Array(nv*4),uv=new Uint16Array(nv*2),hgt=new Float32Array(nv),si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4),ix=new (nv>65535?Uint32Array:Uint16Array)(ni);let v=0,k=0;
  for(const p of L){const q=p.geo.attributes,n=q.position.count,b=P.indexOf(p),I=p.geo.index;
    for(let i=0;i<n;i++){const j=v+i;pos[j*3]=q.position.getX(i)+p.at.x;pos[j*3+1]=q.position.getY(i)+p.at.y;pos[j*3+2]=q.position.getZ(i)+p.at.z;
      nrm[j*4]=q.normal.getX(i)*127;nrm[j*4+1]=q.normal.getY(i)*127;nrm[j*4+2]=q.normal.getZ(i)*127;uv[j*2]=q.uv.getX(i);uv[j*2+1]=q.uv.getY(i);hgt[j]=pos[j*3+1];si[j*4]=b;sw[j*4]=255}
    for(let i=0;i<I.count;i++)ix[k++]=I.getX(i)+v;v+=n}
  const g=new THREE.BufferGeometry(),uvN=L[0].geo.attributes.uv.normalized;
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nrm,4,true));g.setAttribute('uv',new THREE.BufferAttribute(uv,2,uvN));
  g.setAttribute('hgt',new THREE.BufferAttribute(hgt,1));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4,true));
  g.setIndex(new THREE.BufferAttribute(ix,1));g.computeBoundingSphere();g.boundingSphere.radius*=1.15;g.computeBoundingBox();
  const bn=new Uint8Array(nv*4);for(let i=0;i<nv;i++)bn[i*4]=si[i*4];g.userData.bn=new THREE.BufferAttribute(bn,4);return {geo:g,at:P.map(p=>p.at.clone())}}
function artSoldier(g,A,m){
  const B=A.rig.at.map((p,i)=>{const b=new THREE.Bone();b.name=ART_BONES[i];b.position.copy(p);if(ART_BPAR[i]>0)b.position.sub(A.rig.at[ART_BPAR[i]]);return b});
  B.forEach((b,i)=>{if(i)B[ART_BPAR[i]].add(b)});
  const me=new THREE.SkinnedMesh(A.rig.geo,m);me.castShadow=me.receiveShadow=true;me.userData.keep=true;me.userData.rig=true;g.add(B[0]);g.add(me);g.updateMatrixWorld(true);me.bind(new THREE.Skeleton(B));return A.pts}
/* a copied soldier needs bones of its own, otherwise the whole army walks in step */
function artOwnBones(g){g.traverse(o=>{if(!o.isSkinnedMesh)return;const by={};g.traverse(b=>{if(b.isBone)by[b.name]=b});o.skeleton=new THREE.Skeleton(ART_BONES.map(n=>by[n]),o.skeleton.boneInverses)});return g}
function artFree(g){g.traverse(o=>{if(o.isSkinnedMesh&&o.skeleton&&o.skeleton.dispose)o.skeleton.dispose()})}
/* walk cycle: thighs swing, the knee of the leg coming forward bends. m = 0 standing .. 1 running */
function artWalk(r,ph,m,now){
  const s=Math.sin(ph),c=Math.cos(ph);r.legL.rotation.z=s*.66*m+.03;r.legR.rotation.z=-s*.66*m+.03;
  r.shinL.rotation.z=-(.10+1.05*Math.max(0,c))*m-.03;r.shinR.rotation.z=-(.10+1.05*Math.max(0,-c))*m-.03;
  if(r.gun){r.gun.rotation.y=Math.sin(ph)*.07*m;r.gun.rotation.z=-.10*m+Math.sin(now*1.4+r.e.id)*.016*(1-m)}
}

/* put a loaded model into group g. Every part except 'body' becomes a named group at its pivot; returns the marked points */
function artInto(g,key,s,o){const A=ART.m[key];if(!A)return null;const m=artMat(key,s,o);if(A.rig)return artSoldier(g,A,m);
  for(const p of A.parts){const me=new THREE.Mesh(p.geo,m);me.castShadow=me.receiveShadow=true;me.userData.keep=true;
    if(p.name==='body'){me.position.copy(p.at);g.add(me);continue}
    const gr=new THREE.Group();gr.name=p.name.split('.')[0].replace(/\d+$/,'');gr.position.copy(p.at);gr.add(me);g.add(gr)}
  return A.pts}

const ART_BINX={harv_v:-5.6,harv_s:-5.6,harv_h:-5.6};
function artUnit(type,key,f){
  const g=new THREE.Group();let to=g;if(UDEF[type].air){to=new THREE.Group();to.name='air';g.add(to)}
  artInto(to,key,f&15);g.userData.art=key;if(type==='harv')addHeap(g,ART_BINX[key]);return g}
function artBld(type,key,f){
  const g=new THREE.Group(),p=artInto(g,key,f<0?-1:f&15);g.userData.art=key;
  g.userData.steam=['steam1','steam2','steam3','steam4'].filter(k=>p[k]).map(k=>p[k]);return g}
/* swap every baked material of a model for another state (lamps out, soot), only when the state changed */
function artState(r,s,pow,dmg){
  const k=pow+'|'+dmg;if(r.artSt===k)return;r.artSt=k;
  r.g.traverse(o=>{const a=o.isMesh&&o.material.userData&&o.material.userData.art;if(a)o.material=artMat(a.key,a.s,{pow,dmg})})}

/* a model arrived: forget the templates, icons and stand-ins made without it, so the real one is used from now on */
let artSettleT=0;
function artReady(key){
  const type=key.replace(/_[vshn]$/,''),f=n=>artName(type,n)===key,side=k=>+k.split(':')[2];
  for(const k of Object.keys(tmpl))if(k.split(':')[1]===type&&f(side(k)))delete tmpl[k];
  if(typeof thCache!=='undefined')for(const k of Object.keys(thCache))if(k.split(':')[0]===type)delete thCache[k];
  if(typeof ents!=='undefined'&&entGroup){
    for(const [id,r] of ents)if(r.e.type===type&&!r.g.userData.art&&f(skinOf(r.e.side))){entGroup.remove(r.g);ents.delete(id)}
    for(const [id,g] of memG){const m=memB.get(id);if(m&&m.type===type&&!g.userData.art){entGroup.remove(g);memG.delete(id)}}}
  clearTimeout(artSettleT);artSettleT=setTimeout(()=>{try{
    if(state==='play'&&typeof applyThumbs==='function')applyThumbs();
    startCheck();thumbPrewarm()}catch(e){console.warn(e)}},300);
}
function artAsk(key){if(ART.asked[key]||!ART_SET.has(key))return;artLoad(key).then(A=>{if(A)artReady(key);else startCheck()})}
/* models load per faction: neutral ones and the player's own at start, the others once a match needs them */
function artNeed(st){const sf='_'+'vsh'[st];for(const k of ART_LIST)if(k.endsWith(sf))artAsk(k)}
/* once the neutral models and the player's own faction are here (or after a few seconds at most) the build pictures are drawn */
let startCbs=[],thPreT=0;
const startOK=()=>{const sf='_'+'vsh'[typeof pickFac==='number'?pickFac:0];return ART_LIST.every(k=>!(k.endsWith(sf)||k.endsWith('_n'))||ART.m[k]||ART.failed[k])};
function startCheck(){if(startCbs.length&&startOK()){const cbs=startCbs;startCbs=[];cbs.forEach(f=>f())}}
function whenStartModels(fn,maxMs){let done=false;const go=()=>{if(done)return;done=true;fn()};startCbs.push(go);setTimeout(go,maxMs||6000);startCheck()}
/* draw the build-menu icons in the background while the player is on the menu, one per tick, so a match starts instantly */
function thumbPrewarm(){clearTimeout(thPreT);if(typeof thumb!=='function'||typeof btn==='undefined')return;
  const sk=(typeof pickFac==='number'?pickFac:0)*16+playerCol(),todo=Object.keys(btn).filter(t=>thCache[t+':'+sk+':180']===undefined&&!(def(t).fac!=null&&def(t).fac!==pickFac));
  const step=()=>{if(state!=='menu'||!todo.length)return;try{thumb(todo.shift(),sk,180)}catch(e){}thPreT=setTimeout(step,60)};thPreT=setTimeout(step,300)}
if(THREE.GLTFLoader){for(const k of ART_LIST)if(k.endsWith('_n'))artAsk(k);artNeed(typeof pickFac==='number'?pickFac:0)}
