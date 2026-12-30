// Quais spawns alcançam cada alvo sem sair do lugar: node insta.mjs de_mirage alvos.json saida.json
// alvos.json: [{"nome":"Janela","q":[x,y,z],"r":40}]. Testa parado, pulo, W+pulo e agachado com pulo, com o botão esquerdo e com os dois; guarda a mira com mais folga.
import fs from 'fs';import{Worker,isMainThread,workerData,parentPort}from'worker_threads';import{fileURLToPath}from'url';import{abre,spawns}from'./sim.mjs';
const JEITOS=[0,2,3,7],rad=Math.PI/180;
if(isMainThread){const[,,mapa,alvos,saida]=process.argv,A=JSON.parse(fs.readFileSync(alvos)),T=[];for(let s=0;s<spawns(mapa).T.length;s++)A.forEach((_,a)=>T.push([s,a]));
 const R=[];let i=0;await Promise.all(Array.from({length:4},()=>new Promise((ok,no)=>{const w=new Worker(fileURLToPath(import.meta.url),{workerData:{mapa,A}});w.on('error',no);w.on('message',m=>{if(m)R.push(...m);if(i<T.length)w.postMessage(T[i++]);else{w.terminate();ok()}})})));
 R.sort((a,b)=>a.a-b.a||a.sp-b.sp||b.g-a.g);fs.writeFileSync(saida,JSON.stringify(R));
 A.forEach((q,a)=>{console.log(q.nome);for(const r of R.filter(r=>r.a===a))console.log(`  TR ${r.sp}: ${['parado','agachado','pulo','W+pulo',,,,'agachado+pulo'][r.t]}${r.f<1?', dois botões':''}, folga ${r.g}°, ${r.s} s, mira ${r.pit} ${r.yaw}, cai ${r.q}`)})
}else{const{mapa,A}=workerData,{W,sai,alvo,chao}=await abre(mapa),S=spawns(mapa).T;
 parentPort.on('message',([s,a])=>{const o=S[s],p=[o[0],o[1],chao(...o)],q=A[a].q;alvo([[...q,A[a].r||40]]);const y=Math.atan2(q[1]-p[1],q[0]-p[0])/rad,O=[];
  for(const f of[1,.5])for(const t of JEITOS){const n=W.busca(...p,0,t,f,y-12,y+12,.7),r=sai(n*9),C=[];for(let j=0;j<n;j++){const h=r.subarray(j*9,j*9+9);if(!C.some(c=>Math.hypot(c[0]-h[0],c[1]-h[1])<1))C.push(h)}
   let b=null;for(const h of C.slice(0,60))if(W.refina(...p,0,h[0],h[1],t,f)){const z=sai(12);if(!b||z[9]>b[9]+.01||Math.abs(z[9]-b[9])<.01&&z[7]<b[7])b=z}
   if(b)O.push({a,sp:s+1,p,t,f,yaw:+(((b[0]+540)%360)-180).toFixed(2),pit:+b[1].toFixed(2),g:+b[9].toFixed(2),s:+b[7].toFixed(1),b:b[8],mr:b[10],q:[...b.slice(4,7)].map(Math.round)})}
  parentPort.postMessage(O)});parentPort.postMessage(null)}
