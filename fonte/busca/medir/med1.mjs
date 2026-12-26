import fs from 'fs';import zlib from 'zlib';
const WA=process.argv[2]||'/root/v18site/busca/sim.wasm',DET=process.argv[3];
const TT={smoke:0,flash:1,fire:2,molotov:2,he:3};const all=[];
for(const[mp,nj]of[['de_dust2','n1'],['de_ancient','n2'],['de_cache','n4']]){
 const b=zlib.gunzipSync(fs.readFileSync(`m/${mp}.c3d.gz`)),W=(await WebAssembly.instantiate(fs.readFileSync(WA))).instance.exports;let p=W.pede(b.length);new Uint8Array(W.memory.buffer,p,b.length).set(b);W.carrega(p,b.length);const sai=n=>new Float32Array(W.memory.buffer,W.sai(),n);
 for(const n of JSON.parse(fs.readFileSync(nj+'.json'))){if(!(n.k in TT)||n.ts==null)continue;const pl=n.dbg.pl.filter(Boolean),q=pl.find(q=>q[0]===n.dbg.t0);if(!q)continue;const sp=Math.hypot(q[6],q[7]);
  let t=n.duck?1:0;if(n.air){const vh=Math.max(...pl.filter(a=>a[8]&&a[0]<=n.dbg.t0).map(a=>Math.hypot(a[6],a[7])));if(vh>3)continue;t=n.duck?7:2}else if(sp>3)continue;if(q[9]>.01&&q[9]<.99)continue;
  const tj=n.dbg.tj;if(!tj||tj.length<8)continue;const k=W.caminho(q[1],q[2],n.air?n.pos[2]:q[3],TT[n.k],q[5],q[4],t,n.ts),c=Array.from(sai(k*3));
  all.push({mp,k:n.k,t,ts:n.ts,tj,c,n,q})}
}
fs.writeFileSync('/tmp/med/f.json',JSON.stringify(all.map(a=>({mp:a.mp,k:a.k,t:a.t,ts:a.ts,tj:a.tj,c:a.c,pos:a.n.pos,q:a.q,t0:a.n.dbg.t0}))));
const e0=all[0];console.log(all.length,'tj',e0.tj.length,JSON.stringify(e0.tj.slice(0,4)),'t0',e0.n.dbg.t0,'sim',e0.c.length/3,e0.c.slice(0,9));
const md=a=>{a=[...a].sort((x,y)=>x-y);return a.length?`${a.length} med ${a[a.length>>1].toFixed(1)} p75 ${a[Math.floor(a.length*.75)].toFixed(1)} p90 ${a[Math.floor(a.length*.9)].toFixed(1)} <30u ${Math.round(a.filter(x=>x<30).length/a.length*100)}%`:'-'};
for(const a of all){const f=a.tj.at(-1),L=a.c.length;a.e=Math.hypot(a.c[L-3]-f[1],a.c[L-2]-f[2],a.c[L-1]-f[3])}
const g=(n,f)=>{const m={};for(const a of all)(m[f(a)]||=[]).push(a.e);for(const k of Object.keys(m).sort())console.log(n,k,md(m[k]))};
console.log('todos',md(all.map(a=>a.e)));g('tipo',a=>a.k);g('jeito',a=>['parado','agachado','pulo',,,,,'agach+pulo'][a.t]);g('forca',a=>a.ts.toFixed(1));g('mapa',a=>a.mp);
