// colisão mais leve: solda vértices, tira triângulo repetido e simplifica por camada com erro máximo em unidades do jogo
import fs from 'fs';import {MeshoptSimplifier as S} from '/root/vis/nm/node_modules/meshoptimizer/meshopt_simplifier.js';await S.ready;
const [,,ent,sai,e0='0.12',e8='1']=process.argv,b=fs.readFileSync(ent),n=b.length/40,dv=new DataView(b.buffer,b.byteOffset,b.length),G=new Map;
for(let i=0;i<n;i++){const a=b[i*40+36];if(a===6||a===7)continue;(G.get(a)||G.set(a,[]).get(a)).push(i)}
const out=[];for(const[a,L]of G){const V=new Map,P=[],I=[],R=new Set;let rep=0;
 for(const i of L){const q=[];for(let k=0;k<3;k++){const p=[0,1,2].map(j=>Math.round(dv.getFloat32(i*40+k*12+j*4,true)*64)),h=((p[0]+2**20)*2**21+(p[1]+2**20))*2**11+0,c=h+'_'+p[2];let v=V.get(c);if(v===undefined){v=P.length/3;V.set(c,v);P.push(p[0]/64,p[1]/64,p[2]/64)}q.push(v)}
  if(q[0]===q[1]||q[1]===q[2]||q[0]===q[2])continue;const s=[...q].sort((x,y)=>x-y).join();if(R.has(s)){rep++;continue}R.add(s);I.push(...q)}
 const err=a===8||a===2?+e8:+e0,[J,er]=S.simplify(new Uint32Array(I),new Float32Array(P),3,0,err,['ErrorAbsolute']);console.log('camada',a,L.length,'repetidos',rep,'->',J.length/3,'erro',er);
 for(let i=0;i<J.length;i+=3){const r=Buffer.alloc(40);for(let k=0;k<3;k++)for(let j=0;j<3;j++)r.writeFloatLE(P[J[i+k]*3+j],k*12+j*4);r[36]=a;out.push(r)}}
fs.writeFileSync(sai,Buffer.concat(out));
