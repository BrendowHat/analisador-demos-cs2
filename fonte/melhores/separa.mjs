// dos grupos de junta.mjs, as candidatas de TR mais repetidas, uma por lugar onde cai: node separa.mjs grupos.json saida.json
// Nome provisório com os lugares do jogo. Revise os nomes antes de escreve.mjs; escolhe.mjs descarta as que o simulador não repete.
import fs from 'fs';const[,,ent,saida]=process.argv,{G,partidas}=JSON.parse(fs.readFileSync(ent)),H=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),MAX={smoke:14,fire:5,flash:5},K={smoke:'Smoke',fire:'Molotov',flash:'Bang'},O=[],c={};
for(const g of G){if(g.side!=='T'||!MAX[g.k]||(c[g.k]||0)>=MAX[g.k]||g.partidas<Math.max(3,partidas*.12)||H(g.pos,g.l)<350||!g.conf)continue;if(O.some(o=>o.k===g.k&&H(o.cai,g.l)<170&&Math.abs(o.cai[2]-g.l[2])<100))continue;c[g.k]=(c[g.k]||0)+1;O.push({nome:`${K[g.k]} ${g.para}, de ${g.de}`,k:g.k,de:g.pos.slice(0,2).map(Math.round),cai:g.l.map(Math.round),em:g.partidas,vezes:g.n})}
fs.writeFileSync(saida,JSON.stringify(O).replaceAll('},','},\n'));
