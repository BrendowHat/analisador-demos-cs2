// abre o simulador do site (busca/sim.wasm) com a colisão de um mapa, fora do navegador
import fs from 'fs';import zlib from 'zlib';
export const RAIZ=new URL('../../',import.meta.url).pathname;
export async function abre(mapa){const W=(await WebAssembly.instantiate(fs.readFileSync(RAIZ+'busca/sim.wasm'))).instance.exports;let b=fs.readFileSync(`${RAIZ}busca/${mapa}.c3d`);if(b[0]===0x1f)b=zlib.gunzipSync(b);const p=W.pede(b.length);new Uint8Array(W.memory.buffer,p,b.length).set(b);W.carrega(p,b.length);
 const sai=n=>new Float32Array(W.memory.buffer,W.sai(),n).slice();
 return{W,sai,alvo(A,dz=70){const q=W.pede(A.length*16);new Float32Array(W.memory.buffer,q,A.length*4).set(A.flat());W.alvo(q,A.length,dz)},
 // chão embaixo de um spawn, igual a usaSpawn em busca.js
 chao(x,y,z){return W.varrer(x,y,z+38,0,0,-140,15.9,36,0b100000111)?z+38-140*sai(1)[0]-36+.03:z}}}
export function spawns(mapa){const s=fs.readFileSync(RAIZ+'lineups.html','utf8'),i=s.indexOf(`"${mapa}":{"sp":`);return JSON.parse(s.slice(s.indexOf('{"T"',i),s.indexOf(']]}',i)+3))}
