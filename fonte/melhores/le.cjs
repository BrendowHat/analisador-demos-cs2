// lê uma demo com o mesmo motor do site e guarda só as granadas e o resultado dos rounds: node le.cjs partida.dem saida.json
const fs=require('fs'),vm=require('vm'),F=__dirname+'/../',[,,dem,out]=process.argv;globalThis.postMessage=()=>{};
vm.runInThisContext(fs.readFileSync(F+'leitor/demoparser2.js','utf8')+'\n'+fs.readFileSync(F+'motor.js','utf8')+'\n;globalThis.wb=wasm_bindgen;globalThis.an=analisar');
(async()=>{await wb({module_or_path:fs.readFileSync(F+'leitor/demoparser2_bg.wasm')});const D=new wb.Demo(new Uint8Array(fs.readFileSync(dem)));D.efeitos=null;const d=an(D,()=>{},JSON.parse(fs.readFileSync(F+'radares.json')));
 const S=new Set;for(const r of d.rounds)for(const p of r.pl)if(p.side==='T')S.add(p.x[0]+','+p.y[0]);
 fs.writeFileSync(out,JSON.stringify({map:d.map,teams:d.teams,players:d.players.map(p=>p.n),nasc:[...S],rounds:d.rounds.map(r=>({n:r.n,win:r.win,eq:r.eq,bomb:r.bomb&&{t:r.bomb.t,site:r.bomb.site},kills:r.kills.map(k=>[k.t,k.a,k.v])})),nades:d.nades.map(({f,v,tc,path,...n})=>n)}));console.log(dem.split('/').pop(),d.map,d.teams.join(' x '),d.rounds.length,'rounds',d.nades.length,'granadas')})().catch(e=>{console.error(dem,e.message);process.exit(1)});
