import fs from 'fs';import zlib from 'zlib';const bo=fs.readFileSync('/root/v18/bonecos.js','utf8');const rad=Math.PI/180;
let nF=[],nH=[],lf=[],lh=[];const tot={};
for(const mp of['de_dust2','de_ancient','de_cache']){const b=zlib.gunzipSync(fs.readFileSync(`/root/g3d/m/${mp}.c3d.gz`)),W=(await WebAssembly.instantiate(fs.readFileSync('/root/v18site/busca/sim.wasm'))).instance.exports;let p=W.pede(b.length);new Uint8Array(W.memory.buffer,p,b.length).set(b);W.carrega(p,b.length);const sai=n=>new Float32Array(W.memory.buffer,W.sai(),n);
 const src=bo.slice(bo.indexOf('const CEGA='),bo.indexOf('// fogo: regra'));const{cegaDe,danoHE}=new Function('W','sai','rad','BN',src+';return{cegaDe,danoHE}')(W,sai,rad,()=>[]);
 const D=JSON.parse(fs.readFileSync(`/tmp/med/${mp}.json`));
 for(const f of D.fl)for(const q of f.P){if(q[7])continue;const s=cegaDe(f.q,[q[0],q[1],q[2]+64.06-18.01*q[5]],q[3],q[4]);nF.push([s,q[6]]);lf.push([mp,f.q.map(Math.round).join(),q.slice(0,3).map(Math.round).join(),+s.toFixed(2),+q[6].toFixed(2)])}
 for(const h of D.he){const at=h.P.find(q=>q[7]===h.a);for(const q of h.P){if(q[7]!==h.a&&at&&q[6]===at[6])continue;const s=Math.min(q[5],danoHE(h.q,q,72-18*q[3],q[4]>0));if(s>0||q[8]>0){nH.push([s,q[8],q[7]===h.a]);lh.push([mp,h.q.map(Math.round).join(),Math.round(Math.hypot(h.q[0]-q[0],h.q[1]-q[1],h.q[2]-q[2])),s,q[8],q[4],q[5],q[3]])}}}}
const st=(n,L)=>{const e=L.map(([a,b])=>Math.abs(a-b)).sort((a,b)=>a-b);console.log(n,L.length,'mediana',e[e.length>>1].toFixed(3),'p90',e[Math.floor(e.length*.9)].toFixed(3),'max',e.at(-1).toFixed(2))};
st('bang, quem devia ou foi cegado',nF.filter(([a,b])=>a>.05||b>.05));console.log('cegou e previ que não',nF.filter(([a,b])=>a<.05&&b>.3).length,'previ e não cegou',nF.filter(([a,b])=>a>.3&&b<.05).length,'acerto <=.1s',nF.filter(([a,b])=>(a>.05||b>.05)&&Math.abs(a-b)<=.1).length);
st('HE',nH);console.log('exatos ±1',nH.filter(([a,b])=>Math.abs(a-b)<=1).length);
console.log(lf.filter(l=>Math.abs(l[3]-l[4])>.15).slice(0,40).map(l=>l.join(' ')).join('\n'));console.log(lh.map(l=>l.join(' ')).join('\n'));
