'use strict';
/* ---------- textures squeezed on the graphics card (format BC7, computers only) ----------
   At full size the textures of two factions would fill about a gigabyte of graphics memory. BC7 keeps every 4 x 4 pixels in
   16 bytes, a quarter of that, without a loss the eye could see, and graphics cards read it faster too. The downloads stay small
   .webp and .jpg files: a helper (a worker with a WebGL context of its own, so the game never stutters from it) decodes each
   picture and turns it into BC7 with a shader, a few milliseconds each.
   At the start the helper packs a small test picture and unpacks it again. If that goes wrong, or the card does not know BC7,
   nothing is packed and art.js uses the half-size textures instead. */
const PACK={on:false,ready:null,w:null,n:0,jobs:new Map()};
/* a picture file, decoded off the main thread, halved if asked. Alpha is not transparency here, so colours must stay as they are */
async function picDecode(b,half){
  const o={premultiplyAlpha:'none',colorSpaceConversion:'none'},im=await createImageBitmap(b,o);if(!half||im.width<=256)return im;
  const h=await createImageBitmap(im,Object.assign({resizeWidth:im.width>>1,resizeHeight:im.height>>1,resizeQuality:'high'},o));im.close();return h}
/* the helper. It is handed over as text, so it can use nothing of the game but picDecode */
function packHelper(){
  const FS=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
uniform sampler2D uT;uniform int uLv;uniform ivec2 uO,uS;out uvec4 O;vec4 p[16];
/* nearest end point the format can store: seven bits per channel and one last bit shared by all four */
uvec4 store(vec4 e,out uint b){vec4 q=clamp(floor(e*.5+.5),0.,127.),r=clamp(floor(e*.5),0.,127.),d=q*2.-e,f=r*2.+1.-e;bool o=dot(f,f)<dot(d,d);b=o?1u:0u;return uvec4(o?r:q);}
/* put the sixteen pixels on the line between two end points, in sixteen steps; returns the error */
float fit(vec4 a,vec4 c,out uvec4 A,out uvec4 B,out uint pa,out uint pb,out uint id[16]){
 A=store(a,pa);B=store(c,pb);vec4 e=vec4(A)*2.+float(pa),d=vec4(B)*2.+float(pb)-e;float l=dot(d,d),er=0.;
 for(int i=0;i<16;i++){float k=l>0.?floor(clamp(dot(p[i]-e,d)/l,0.,1.)*15.+.5):0.;id[i]=uint(k);vec4 r=p[i]-e-d*(k/15.);er+=dot(r,r);}return er;}
void main(){
 ivec2 b=(ivec2(gl_FragCoord.xy)-uO)*4;vec4 m=vec4(0.);for(int i=0;i<16;i++){p[i]=texelFetch(uT,min(b+ivec2(i&3,i>>2),uS-1),uLv)*255.;m+=p[i]*.0625;}
 /* the line along which the pixels differ most */
 mat4 C=mat4(0.);for(int i=0;i<16;i++){vec4 d=p[i]-m;C+=outerProduct(d,d);}
 vec4 v=C[0][0]>C[1][1]?C[0]:C[1];if(max(C[2][2],C[3][3])>max(C[0][0],C[1][1]))v=C[2][2]>C[3][3]?C[2]:C[3];
 for(int i=0;i<5;i++){v=C*v;float s=max(max(abs(v.x),abs(v.y)),max(abs(v.z),abs(v.w)));if(s>0.)v/=s;}
 float n=dot(v,v),lo=0.,hi=0.;if(n>0.){v*=inversesqrt(n);for(int i=0;i<16;i++){float t=dot(p[i]-m,v);lo=min(lo,t);hi=max(hi,t);}}
 uvec4 A,B,A2,B2;uint pa,pb,qa,qb,id[16],jd[16];float er=fit(m+v*lo,m+v*hi,A,B,pa,pb,id);
 /* second try with the end points that suit those steps best */
 if(er>0.){float aa=0.,ab=0.,bb=0.;vec4 X=vec4(0.),Y=vec4(0.);for(int i=0;i<16;i++){float t=float(id[i])/15.,s=1.-t;aa+=s*s;ab+=s*t;bb+=t*t;X+=p[i]*s;Y+=p[i]*t;}
  float D=aa*bb-ab*ab;if(D>1e-3){float e2=fit(clamp((X*bb-Y*ab)/D,0.,255.),clamp((Y*aa-X*ab)/D,0.,255.),A2,B2,qa,qb,jd);if(e2<er){A=A2;B=B2;pa=qa;pb=qb;id=jd;}}}
 /* the first pixel must lie in the first half of the line */
 if(id[0]>7u){A2=A;A=B;B=A2;qa=pa;pa=pb;pb=qa;for(int i=0;i<16;i++)id[i]=15u-id[i];}
 O=uvec4(64u|A.r<<7|B.r<<14|A.g<<21|B.g<<28,B.g>>4|A.b<<3|B.b<<10|A.a<<17|B.a<<24|pa<<31,
  pb|id[0]<<1|id[1]<<4|id[2]<<8|id[3]<<12|id[4]<<16|id[5]<<20|id[6]<<24|id[7]<<28,id[8]|id[9]<<4|id[10]<<8|id[11]<<12|id[12]<<16|id[13]<<20|id[14]<<24|id[15]<<28);}`;
  let gl,U={};
  function start(){
    gl=new OffscreenCanvas(1,1).getContext('webgl2',{antialias:false,depth:false,alpha:false,powerPreference:'high-performance'});if(!gl)throw new Error('no WebGL');
    const P=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}'],[gl.FRAGMENT_SHADER,FS]]){
      const S=gl.createShader(t);gl.shaderSource(S,s);gl.compileShader(S);gl.attachShader(P,S);if(!gl.getShaderParameter(S,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(S))}
    gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(P));gl.useProgram(P);
    for(const k of ['uLv','uO','uS'])U[k]=gl.getUniformLocation(P,k);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE)}
  /* a picture with all its smaller sizes as BC7 blocks; null when its size does not suit */
  function pack(img){
    const w=img.width,h=img.height;if(w%4||h%4||w<16||h<16)return null;
    const W=w>>2,H=(h>>2)+(h>>3),src=gl.createTexture(),dst=gl.createTexture(),fb=gl.createFramebuffer();
    gl.bindTexture(gl.TEXTURE_2D,dst);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32UI,W,H);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,dst,0);
    gl.bindTexture(gl.TEXTURE_2D,src);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST_MIPMAP_NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    /* full size at the top, the smaller ones next to each other below; sizes that are no multiple of 4 are left out */
    const L=[];for(let i=0,a=w,b=h,x=0;a>=4&&b>=4&&a%4===0&&b%4===0;i++,a>>=1,b>>=1){const y=i?h>>2:0;L.push({x,y,w:a,h:b});
      gl.viewport(x,y,a>>2,b>>2);gl.uniform1i(U.uLv,i);gl.uniform2i(U.uO,x,y);gl.uniform2i(U.uS,a,b);gl.drawArrays(gl.TRIANGLES,0,3);if(i)x+=a>>2}
    const D=new Uint32Array(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA_INTEGER,gl.UNSIGNED_INT,D);
    const bad=gl.getError()||gl.isContextLost();gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(fb);gl.deleteTexture(src);gl.deleteTexture(dst);if(bad)throw new Error('error '+bad);
    return L.map(l=>{const n=(l.w>>2)*4,r=l.h>>2,o=new Uint32Array(n*r);for(let q=0;q<r;q++){const s=((l.y+q)*W+l.x)*4;o.set(D.subarray(s,s+n),q*n)}return {data:new Uint8Array(o.buffer),width:l.w,height:l.h}})}
  /* unpack one block (only the kind the shader writes) */
  function read(d,o){const v=new DataView(d.buffer,d.byteOffset+o,16),bit=(p,n)=>{let r=0;for(let i=0;i<n;i++)r|=(v.getUint8(p+i>>3)>>(p+i&7)&1)<<i;return r},E=[[],[]],out=[];
    if(bit(0,7)!==64)return null;for(let c=0;c<4;c++)for(let e=0;e<2;e++)E[e][c]=bit(7+c*14+e*7,7)*2+bit(63+e,1);
    for(let i=0;i<16;i++){const w=Math.round((i?bit(64+i*4,4):bit(65,3))*64/15);out.push(E[0].map((a,c)=>(a*(64-w)+E[1][c]*w+32)>>6))}return out}
  function test(){
    const n=16,im=new ImageData(n,n),d=im.data;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const o=(y*n+x)*4,t=(x+y)/(2*n-2);d[o]=40+t*180;d[o+1]=230-t*150;d[o+2]=90+t*40;d[o+3]=x<8?128:255}
    const L=pack(im);let worst=0;for(let y=0;y<4;y++)for(let x=0;x<4;x++)read(L[0].data,(y*4+x)*16).forEach((c,i)=>{const o=((y*4+(i>>2))*n+x*4+(i&3))*4;c.forEach((q,k)=>{worst=Math.max(worst,Math.abs(q-d[o+k]))})});
    if(L.length!==3||worst>12)throw new Error('test picture off by '+worst)}
  /* orders: up to four pictures at a time, so decoded ones do not pile up */
  const wait=[];let busy=0;
  async function next(){if(busy>3||!wait.length)return;busy++;const {id,b,half}=wait.shift();let m=null,why='';
    try{const im=await picDecode(b,half);m=pack(im);im.close()}catch(e){why=String(e)}
    postMessage({id,m,why,lost:gl.isContextLost()},m?m.map(l=>l.data.buffer):[]);busy--;next()}
  onmessage=e=>{wait.push(e.data);next()};
  try{start();test();postMessage({ok:true})}catch(e){postMessage({ok:false,why:String(e)})}
}
/* start the helper (again). PACK.ready settles as soon as it is known whether pictures can be packed, or after a while without an
   answer; should the answer come later, the textures loaded until then are exchanged for the better ones */
function packStart(){
  if(PACK.w)PACK.w.terminate();PACK.w=null;PACK.on=false;for(const f of [...PACK.jobs.values()])f(null);
  return PACK.ready=new Promise(ok=>{
    const no=why=>{if(why)console.warn('textures are not packed:',why);PACK.on=false;if(PACK.w)PACK.w.terminate();PACK.w=null;for(const f of [...PACK.jobs.values()])f(null);ok()};
    try{
      if(TOUCH||!G2()||typeof Worker!=='function'||typeof OffscreenCanvas!=='function'||typeof createImageBitmap!=='function'||!renderer.extensions.has('EXT_texture_compression_bptc'))return no();
      /* drawing without a graphics card: packing would only cost time (?pack: do it anyway, for tests) */
      const g=renderer.getContext(),x=g.getExtension('WEBGL_debug_renderer_info'),who=g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER);
      if(/swiftshader|llvmpipe|software|basic render/i.test(who)&&!/[?&]pack\b/.test(location.search))return no();
      const u=URL.createObjectURL(new Blob([picDecode+'\n('+packHelper+')()'],{type:'text/javascript'})),w=PACK.w=new Worker(u);let late=false;setTimeout(()=>{late=true;ok()},2500);
      w.onerror=e=>no(e.message||'helper failed');
      w.onmessage=({data:d})=>{if(d.id){if(d.why)console.warn('texture packing',d.why);const f=PACK.jobs.get(d.id);if(f)f(d);if(d.lost)no('graphics context lost');return}
        URL.revokeObjectURL(u);if(!d.ok)return no(d.why);PACK.on=true;ok();if(late)artRetex()}
    }catch(e){no(String(e))}})}
/* a picture file as BC7 blocks with all its smaller sizes, or null when it cannot be packed */
function packFile(b,half){if(!PACK.on)return Promise.resolve(null);
  return new Promise(ok=>{const id=++PACK.n,done=d=>{clearTimeout(t);PACK.jobs.delete(id);ok(d&&d.m)},t=setTimeout(done,20000);PACK.jobs.set(id,done);PACK.w.postMessage({id,b,half})})}
packStart();
