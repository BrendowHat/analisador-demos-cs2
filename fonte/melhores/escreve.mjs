// insta.json (de insta.mjs) -> busca/melhores/<mapa>.json: um jeito por spawn e alvo, só miras com folga de meio grau ou mais
import fs from 'fs';import{RAIZ}from'./sim.mjs';const[,,mapa,alvos,insta]=process.argv,A=JSON.parse(fs.readFileSync(alvos)),R=JSON.parse(fs.readFileSync(insta));
const O={v:1,insta:A.map((a,i)=>({nome:a.nome,de:R.filter(r=>r.a===i&&r.g>=.5).filter((r,j,L)=>L.findIndex(z=>z.sp===r.sp)===j).map(({a,...r})=>r)})).filter(a=>a.de.length)};
fs.mkdirSync(RAIZ+'busca/melhores',{recursive:true});fs.writeFileSync(`${RAIZ}busca/melhores/${mapa}.json`,JSON.stringify(O));console.log(O.insta.map(a=>`${a.nome}: ${a.de.map(r=>r.sp).join(', ')}`).join('\n'));
