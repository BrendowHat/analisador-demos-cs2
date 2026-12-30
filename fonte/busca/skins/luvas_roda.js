// node luvas_roda.js ids(virgula|tudo) desgastes(virgula) tamanho parte total -> /root/w/lv/r/<id>_<desgaste*100>_<modo>.rgba
const {chromium}=require('playwright'),fs=require('fs'),http=require('http');
const [ids,wv,TM,pa=0,to=1]=process.argv.slice(2),D=JSON.parse(fs.readFileSync('/root/w/lv/jobs.json')),W=wv.split(',').map(Number);
const J=D.J.filter(j=>ids==='tudo'||ids.split(',').includes(j.id)).filter((_,i)=>i%to==pa).filter(j=>ids!=='tudo'||!fs.existsSync(`/root/w/sk/l/p${j.id}_2.bin`));
fs.mkdirSync('/root/w/lv/r',{recursive:true});
const sv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url);if(q.method==='POST'){const f=fs.createWriteStream('/root/w/lv/r'+u);q.pipe(f).on('finish',()=>r.end('ok'));return}if(u==='/'){r.setHeader('content-type','text/html');return r.end('<canvas></canvas>')}const f='/root/w/lv/t'+u;fs.existsSync(f)?fs.createReadStream(f).pipe(r):(r.statusCode=404,r.end())}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('console',m=>console.log(m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERRO',e.message));
 await p.goto('http://127.0.0.1:'+sv.address().port+'/');
 const t0=Date.now();await p.evaluate(async({J,S,W,TM})=>{
  const c=document.createElement('canvas');c.width=c.height=TM;const g=c.getContext('webgl2'),N=1024,D2=g.TEXTURE_2D,DA=g.TEXTURE_2D_ARRAY;
  const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS)){const l=g.getShaderInfoLog(x);const n=+(/0:(\d+)/.exec(l)||[])[1];console.log(l.slice(0,500),'\n>>',s.split('\n')[n-1]?.slice(0,300));throw Error('shader')}return x};
  const PR={},prog=q=>{if(PR[q])return PR[q];const p=g.createProgram();g.attachShader(p,sh(g.VERTEX_SHADER,`#version 300 es
out vec2 uv;void main(){vec2 u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;uv=u;gl_Position=vec4(u*2.-1.,0.,1.);}`));g.attachShader(p,sh(g.FRAGMENT_SHADER,S[q]));g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));return PR[q]=p};
  const im=async(t,n)=>{const r=await fetch('/'+t.slice(0,-5)+'.png');if(!r.ok){console.log('sem',t);return null}return createImageBitmap(await r.blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none',...(n?{resizeWidth:n,resizeHeight:n,resizeQuality:'high'}:{})})};
  g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
  const o=g.createTexture(),f=g.createFramebuffer();g.activeTexture(g.TEXTURE2);g.bindTexture(D2,o);g.texStorage2D(D2,1,g.RGBA8,TM,TM);g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,D2,o,0);g.viewport(0,0,TM,TM);const px=new Uint8Array(TM*TM*4);
  for(const j of J){const P=prog(j.novo);g.useProgram(P);const u=n=>g.getUniformLocation(P,n);
   const L=[...new Set(Object.entries(j.t).filter(([n])=>n!=='g_tTintId').map(x=>x[1]))],A=g.createTexture();g.activeTexture(g.TEXTURE0);g.bindTexture(DA,A);g.texStorage3D(DA,11,g.RGBA8,N,N,L.length);const I=await Promise.all(L.map(t=>im(t,N)));I.forEach((x,i)=>x&&g.texSubImage3D(DA,0,0,0,i,N,N,1,g.RGBA,g.UNSIGNED_BYTE,x));I.forEach(x=>x&&x.close());g.generateMipmap(DA);g.texParameteri(DA,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
   for(const n in j.t)if(n!=='g_tTintId')g.uniform1f(u('L_'+n),L.indexOf(j.t[n]));g.uniform1i(u('Z'),0);g.uniform1i(u('g_tTintId'),1);
   let ti=null;if(j.novo){ti=g.createTexture();g.activeTexture(g.TEXTURE1);g.bindTexture(D2,ti);const x=j.t.g_tTintId&&await im(j.t.g_tTintId);if(x)g.texImage2D(D2,0,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,x);else g.texImage2D(D2,0,g.RGBA8,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));g.texParameteri(D2,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(D2,g.TEXTURE_MAG_FILTER,g.NEAREST);
    g.uniform3fv(u('X'),j.vs.X);g.uniform4fv(u('Uv'),j.vs.uv);g.uniform2fv(u('Pd'),j.vs.pd)}
   for(const n in j.u){const[t,x]=j.u[n],l=u(n);if(!l)continue;t==='mat4'?g.uniformMatrix4fv(l,false,x):t==='float'?g.uniform1f(l,x[0]):t==='int'?g.uniform1i(l,x[0]):t==='ivec4'?g.uniform4iv(l,x.slice(0,4)):g['uniform'+t[3]+'fv'](l,x.slice(0,+t[3]))}
   for(const w of W){g.uniform1f(u('g_fWearProgress'),j.novo?(w<=.0031308?w*12.92:1.055*w**(1/2.4)-.055):w**(j.ex||1));for(const m of[0,1,2,3]){g.uniform1i(u('g_nOutputMode'),m);g.drawArrays(g.TRIANGLES,0,3);g.readPixels(0,0,TM,TM,g.RGBA,g.UNSIGNED_BYTE,px);await fetch(`/${j.id}_${Math.round(w*100)}_${m}.rgba`,{method:'POST',body:px})}}
   g.deleteTexture(A);if(ti)g.deleteTexture(ti);const e=g.getError();if(e)console.log('gl',j.id,e)}
 },{J,S:D.S,W,TM:+TM}).catch(e=>console.log('FALHA',e.message.slice(0,600)));
 console.log(J.length,'em',Date.now()-t0,'ms');await b.close();sv.close()});
