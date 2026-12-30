// do que é feita cada superfície do mapa, para a bala saber que marca, poeira e som fazer. Só o que não é concreto entra: cubos de 32 unidades, em ordem, com a diferença entre um e o próximo
// uso: node paredes.mjs <pasta com meshoptimizer> <busca/> <mattipo.json> <saida>
import fs from 'fs';import zlib from 'zlib';
const[,,NM,B,MT,OUT]=process.argv,{MeshoptDecoder}=await import(NM+'/meshoptimizer/meshopt_decoder.mjs');await MeshoptDecoder.ready;const C=32,T=JSON.parse(fs.readFileSync(MT));
const CL=t=>t==null?-1:/^Metal|SolidMetal|ChainLink|Ladder/.test(t)?1:/^Wood/.test(t)?2:/Dirt|Sand|Gravel|Mud|Grass/.test(t)?3:/^Tile/.test(t)?4:/Glass/.test(t)?5:/Carpet|Cardboard|Plastic|Rubber|Foliage|Ceiling/.test(t)?6:0;
const H={},P=[];let of=0;
for(const m of 'ancient anubis cache dust2 inferno mirage nuke overpass train vertigo'.split(' ')){
 const b=zlib.gunzipSync(fs.readFileSync(B+`/de_${m}.lev`)),n=b.readUInt32LE(4),h=JSON.parse(b.subarray(8,8+n));let o=8+n;const Q=h.tam.map(k=>{const r=new Uint8Array(b.subarray(o,o+k));o+=k;return r});
 const v=new Uint8Array(h.nv*h.sz),i=new Uint8Array(h.ni*4);MeshoptDecoder.decodeVertexBuffer(v,h.nv,h.sz,Q[0]);MeshoptDecoder.decodeIndexBuffer(i,h.ni,4,Q[1]);const I=new Uint32Array(i.buffer),D=new DataView(v.buffer),mk=b.readUInt32LE(0);
 const p=k=>[0,1,2].map(a=>D.getUint16(k*h.sz+a*2,true)/65535*h.ex),W=Math.ceil(h.ex/C)+1,cel=new Map,ms=h.mat.map(q=>CL(T[q.n]));let ruim=0;
 for(let t=0;t<I.length;t+=3){const mt=D.getUint16(I[t]*h.sz+6,true)&511;if(mt>=ms.length){ruim++;continue}const c=ms[mt];if(c<0||h.mat[mt].al===2&&c!==5)continue;const a=p(I[t]),d=p(I[t+1]),e=p(I[t+2]),u=d.map((x,j)=>x-a[j]),w=e.map((x,j)=>x-a[j]),A=Math.hypot(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0])/2;if(A<2)continue;
  const s=Math.min(400,Math.ceil(Math.max(Math.hypot(...u),Math.hypot(...w),Math.hypot(...u.map((x,j)=>x-w[j])))/14)),q=A/(s*s);for(let y=0;y<s;y++)for(let x=0;x<s-y;x++)for(const f of x+y<s-1?[1/3,2/3]:[1/3]){const U=(x+f)/s,V=(y+f)/s,k=[0,1,2].map(j=>Math.floor((a[j]+u[j]*U+w[j]*V)/C)),z=(k[2]*W+k[1])*W+k[0];let l=cel.get(z);if(!l)cel.set(z,l=new Float32Array(7));l[c]+=q}}
 const K=[];for(const[z,l]of cel){let g=0;for(let j=1;j<7;j++)if(l[j]>l[g])g=j;if(g&&l[g]>60)K.push([z,g])}K.sort((a,b)=>a[0]-b[0]);const by=[];let ant=0;for(const[z,g]of K){let x=(z-ant)*8+g;ant=z;while(x>127){by.push(x%128+128);x=Math.floor(x/128)}by.push(x)}
 H['de_'+m]=[of,by.length,h.mn.map(x=>+x.toFixed(2)),W];of+=by.length;P.push(Buffer.from(by));const c=[0,0,0,0,0,0,0];K.forEach(k=>c[k[1]]++);console.log(m,mk.toString(16),h.v,'ruim',ruim,K.length,by.length,c.join())}
const j=Buffer.from(JSON.stringify(H)),n=Buffer.alloc(4);n.writeUInt32LE(j.length);const z=zlib.gzipSync(Buffer.concat([n,j,...P]),{level:9});fs.writeFileSync(OUT,z);console.log(z.length)
