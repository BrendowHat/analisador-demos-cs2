// piso de cada mapa: para cada célula de 32 unidades, as alturas de chão e o material de cada uma
import {MeshoptDecoder} from '/root/som/n/node_modules/meshoptimizer/meshopt_decoder.mjs';import fs from 'fs';import zlib from 'zlib';
await MeshoptDecoder.ready;const B='/home/user/analisador-demos-cs2/busca/',C=32,out={},tot={};
for(const m of 'ancient anubis cache dust2 inferno mirage nuke overpass train vertigo'.split(' ')){
 const b=zlib.gunzipSync(fs.readFileSync(B+`de_${m}.vis`)),n=b.readUInt32LE(4),h=JSON.parse(b.subarray(8,8+n));let o=8+n;const P=h.tam.map(k=>{const r=new Uint8Array(b.subarray(o,o+k));o+=k;return r});
 const v=new Uint8Array(h.nv*h.sz),i=new Uint8Array(h.ni*4);MeshoptDecoder.decodeVertexBuffer(v,h.nv,h.sz,P[0]);MeshoptDecoder.decodeIndexBuffer(i,h.ni,4,P[1]);const I=new Uint32Array(i.buffer),D=new DataView(v.buffer);
 const p=k=>[0,1,2].map(a=>h.mn[a]+D.getUint16(k*h.sz+a*2,true)/65535*h.ex),cel=new Map,ar={};
 for(let t=0;t<I.length;t+=3){const mt=D.getUint16(I[t]*h.sz+6,true)&(h.v===2?511:65535),M=h.mat[mt];if(!M||M.al===2)continue;const a=p(I[t]),c=p(I[t+1]),d=p(I[t+2]),u=[c[0]-a[0],c[1]-a[1],c[2]-a[2]],w=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],N=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],L=Math.hypot(...N);if(!L||Math.abs(N[2])/L<.6)continue;
  ar[M.n]=(ar[M.n]||0)+Math.abs(N[2])/2;const x0=Math.min(a[0],c[0],d[0]),x1=Math.max(a[0],c[0],d[0]),y0=Math.min(a[1],c[1],d[1]),y1=Math.max(a[1],c[1],d[1]);const q=N[2];
  for(let X=Math.ceil(x0/C-.5);X<=Math.floor(x1/C-.5);X++)for(let Y=Math.ceil(y0/C-.5);Y<=Math.floor(y1/C-.5);Y++){const x=(X+.5)*C,y=(Y+.5)*C,e1=((c[0]-x)*(d[1]-y)-(c[1]-y)*(d[0]-x))/q,e2=((d[0]-x)*(a[1]-y)-(d[1]-y)*(a[0]-x))/q,e3=1-e1-e2;if(e1<-1e-6||e2<-1e-6||e3<-1e-6)continue;const k=X+','+Y;let l=cel.get(k);if(!l)cel.set(k,l=[]);l.push([e1*a[2]+e2*c[2]+e3*d[2],mt])}}
 out[m]={mat:h.mat.map(q=>q.n),cel:[...cel]};for(const k in ar)tot[k]=(tot[k]||0)+ar[k];console.error(m,cel.size)}
fs.writeFileSync('/root/som/chao_bruto.json',JSON.stringify(out));const T=Object.entries(tot).sort((a,b)=>b[1]-a[1]);console.log(T.length);console.log(T.slice(0,260).map(([k,v])=>k+' '+(v/1e4|0)).join(', '))
