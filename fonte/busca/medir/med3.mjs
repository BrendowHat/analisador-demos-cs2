import fs from 'fs';import zlib from 'zlib';const TT={smoke:0,flash:1,fire:2,he:3};const O=[];
for(const[mp,nj]of[['de_dust2','n1'],['de_ancient','n2'],['de_cache','n4']]){const b=zlib.gunzipSync(fs.readFileSync(`m/${mp}.c3d.gz`)),W=(await WebAssembly.instantiate(fs.readFileSync('/root/v18site/busca/sim.wasm'))).instance.exports;let p=W.pede(b.length);new Uint8Array(W.memory.buffer,p,b.length).set(b);W.carrega(p,b.length);const sai=n=>new Float32Array(W.memory.buffer,W.sai(),n);
for(const n of JSON.parse(fs.readFileSync(nj+'.json'))){if(!(n.k in TT))continue;const q=n.dbg.pl.filter(Boolean).find(q=>q[0]===n.dbg.t0);if(!q||n.air||n.duck||Math.hypot(q[6],q[7])>3||![0,.5,1].includes(n.ts))continue;const tj=n.dbg.tj;
 W.caminho(q[1],q[2],q[3],TT[n.k],q[5],q[4],0,n.ts);const d=sai(6)[5]-tj[0][3];if(Math.abs(sai(6)[3]-tj[0][1])>.2||Math.abs(sai(6)[4]-tj[0][2])>.2)continue;
 const T=(x,y,h,m=7)=>W.varrer(x,y,q[3]+30,0,0,-80,h,h||.01,m)?[q[3]+30-80*sai(4)[0]-h,...sai(4).slice(1,4)]:null;
 const g=T(q[1],q[2],.05);const g8=T(q[1],q[2],0);const G=[];for(const r of[4,8,12,16])for(let a=0;a<8;a++){const t=T(q[1]+Math.cos(a*Math.PI/4)*r,q[2]+Math.sin(a*Math.PI/4)*r,.05);G.push(t?q[3]-t[0]:99)}
 const H={};for(const h of[1,2,4,6,8,10,12,14,16]){const f=W.varrer(q[1],q[2],q[3]+40,0,0,-90,h,.5,7);H[h]=f?+(q[3]-(q[3]+40-90*sai(1)[0]-.5)).toFixed(3):null}
 O.push({mp,d:+d.toFixed(3),pt:g&&+(q[3]-g[0]).toFixed(3),n:g&&g.slice(1),G,H,q:q.slice(1,4)})}}
fs.writeFileSync('/tmp/med/z.json',JSON.stringify(O));console.log(O.length);
