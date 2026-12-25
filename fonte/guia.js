// Treino do CS2: anotações de mapa no mesmo formato dos guias oficiais da Valve
function montaGuia(mapa,itens){
 const id=()=>crypto.randomUUID(),q=s=>'"'+String(s).replace(/[\\"]/g,"'").replace(/\s+/g,' ').trim()+'"',f=v=>{const s=(+v).toFixed(6).replace(/0+$/,'');return s.endsWith('.')?s+'0':s},v3=a=>`[ ${a.map(f).join(', ')} ]`,COR={smoke:[235,235,240],flash:[255,226,90],molotov:[255,112,40],incendiary:[255,112,40],he:[150,230,70],decoy:[170,170,180]},txt=(k,t,s,a,b)=>`\t\t${k} = \n\t\t{\n\t\t\tText = ${q(t)}\n\t\t\tFontSize = ${s}\n\t\t\tFadeInDist = ${f(a)}\n\t\t\tFadeOutDist = ${f(b)}\n\t\t\tShowBackground = ${!!t}\n\t\t}\n`;
 let n=0,o='';const no=(sub,i,pos,ang,extra,off,face,t,d,fd,cor,tipo='grenade')=>{o+=`\tMapAnnotationNode${n++} = \n\t{\n\t\tEnabled = true\n\t\tType = "${tipo}"\n\t\tId = "${i}"\n\t\tSubType = "${sub}"\n\t\tPosition = ${v3(pos)}\n\t\tAngles = ${v3(ang)}\n\t\tVisiblePfx = true\n\t\tColor = [ ${cor.join(', ')} ]\n\t\tTextPositionOffset = ${v3(off)}\n\t\tTextFacePlayer = ${face}\n\t\tTextHorizontalAlign = "center"\n\t\tRevealOnSuccess = false\n${txt('Title',t,fd[0],fd[1],fd[2])}${txt('Desc',d,fd[4],fd[3],fd[2])}${extra}\t}\n`};
 const longe=itens.length>20?260:420;for(const g of itens){const m=id(),cor=COR[g.tipo],[p,y]=g.ang,r=Math.PI/180,olho=g.agachado?46.05:64.06,alvo=[g.pos[0]+100*Math.cos(p*r)*Math.cos(y*r),g.pos[1]+100*Math.cos(p*r)*Math.sin(y*r),g.pos[2]+olho-100*Math.sin(p*r)];
  no('main',m,g.pos,[0,y,0],`\t\tStreakLimitGuidesOn = 2\n\t\tStreakLimitGuidesOff = 2\n\t\tJumpThrow = ${!!g.pulo}\n\t\tGrenadeType = "${g.tipo}"\n`,[0,0,60+18*(g.nivel||0)],true,g.titulo,'',[85,longe,40,300,60],cor);
  no('aim_target',id(),alvo,[p,y,0],`\t\tMasterNodeId = "${m}"\n`,[0,0,30],false,g.titulo,g.como,[90,50,-1,50,60],cor);
  no('destination',id(),g.cai,[p,y,0],`\t\tMasterNodeId = "${m}"\n\t\tDistanceThreshold = ${f(g.raio)}\n`,[0,0,0],false,'','',[75,50,-1,50,75],cor);
  // em movimento: linha no chão do começo até onde solta. Cada ponto aponta para o seguinte e o CS2 põe a seta no último trecho
  if(g.fim){const C=[g.pos,...g.via,g.fim],I=C.map(id);C.forEach((c,i)=>no(i?'aim_target':'main',I[i],[c[0],c[1],c[2]+2],[90,0,0],I[i+1]?`\t\tMasterNodeId = "${I[i+1]}"\n`:'',[0,0,0],false,'','',[75,50,-1,50,75],cor,'line'));no('',id(),g.fim,[0,y,0],'',[0,0,45+18*(g.nivel||0)],true,g.pulo?'Pule e solte aqui':'Solte aqui','',[75,longe,40,300,60],cor,'position')}}
 return`<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n\tMapName = "${mapa}"\n\tWorkshopSubmissionID = ""\n\tScreenText = \n\t{\n\t}\n${o}}\n`}
// Limpa o treino: junta repetidas, tira as que ficam coladas (o jogo mostra as setas de todas juntas) e separa os textos em alturas
function arrumaGuia(L,modo,max){
 const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),U=[];
 const raio=modo==='tudo'?60:210;for(const g of [...L].sort((a,b)=>b.n-a.n)){const q=modo==='pac'?null:U.find(q=>q.tipo===g.tipo&&d(q.pos,g.pos)<raio&&Math.abs(q.pos[2]-g.pos[2])<(raio>60?90:40)&&d(q.cai,g.cai)<150);q?q.n+=g.n:U.push({...g})}
 let S=U;
 if(modo!=='tudo'&&modo!=='pac'){const nota=g=>g.n*2+(g.facil||0),X=[...U].sort((a,b)=>nota(b)-nota(a)),em=[];S=[];
  const cabe=g=>{let juntas=0;for(const q of S){const e=d(q.pos,g.pos);if(e>=70||Math.abs(q.pos[2]-g.pos[2])>=60)continue;if(e>10)return false;const dy=Math.abs(((q.ang[1]-g.ang[1])%360+540)%360-180),dp=Math.abs(q.ang[0]-g.ang[0]);if(Math.hypot(dy,dp)<25)return false;juntas++}return juntas<3};
  const cota=max?Math.ceil(max/new Set(X.map(g=>g.tipo)).size)+1:0,passa=c=>{for(const g of X){if(max&&S.length>=max)break;if(S.includes(g)||!cabe(g))continue;if(c&&S.filter(q=>q.tipo===g.tipo).length>=c)continue;if(max&&S.filter(q=>q.tipo===g.tipo&&d(q.cai,g.cai)<170).length>=2)continue;S.push(g)}};passa(cota);if(max)passa(0)}
 const T=['smoke','flash','molotov','incendiary','he','decoy'];S.sort((a,b)=>T.indexOf(a.tipo)-T.indexOf(b.tipo)||b.n-a.n);
 S.forEach((g,i)=>{const oc=S.slice(0,i).filter(q=>d(q.pos,g.pos)<130&&Math.abs(q.pos[2]-g.pos[2])<90).map(q=>q.nivel);let k=0;while(oc.includes(k))k++;g.nivel=k});
 return{S,fora:L.length-S.length}}
// O CS2 para em 300 marcas: parada usa 3; em movimento, mais a linha e o ponto de soltar
const marcas=g=>3+(g.fim?g.via.length+3:0),cabemNoCS=S=>{let s=0;return S.filter(g=>(s+=marcas(g))<=300)};
// F9 e F7: cada granada vira um apelido que leva até ela e aponta para a próxima
function montaLista(S){const W={smoke:'smokegrenade',flash:'flashbang',he:'hegrenade',molotov:'molotov',incendiary:'incgrenade',decoy:'decoy'},n=S.length,z=v=>(+v).toFixed(2);
 return S.map((g,i)=>`alias ad_${i+1} "setpos ${z(g.pos[0])} ${z(g.pos[1])} ${z(g.pos[2]+2)}; setang ${z(g.ang[0])} ${z(g.ang[1])} 0; give weapon_${W[g.tipo]}; alias ad_prox ad_${(i+1)%n+1}; alias ad_ant ad_${(i-1+n)%n+1}"`).join('\n')+`\nalias ad_prox ad_1\nalias ad_ant ad_${n}\n`}
// Combos: lugares de queda que o mesmo time atinge juntos, em até 8 s, em 2 rounds ou mais
function acharCombos(D,time,lado,noRound){
 const JAN=8,RA={smoke:170,flash:260,fire:200,he:220},P=[],N=D.nades.map((n,j)=>[n,j]).filter(([n])=>RA[n.k]&&n.side===lado&&D.players[n.p].t===time&&noRound(n.r)).sort((a,b)=>a[0].r-b[0].r||a[0].t-b[0].t);
 for(const[n,j]of N){let c=P.find(c=>c.k===n.k&&Math.hypot(c.x-n.l[0],c.y-n.l[1])<RA[n.k]&&Math.abs(c.z-n.l[2])<220);if(!c)P.push(c={k:n.k,x:n.l[0],y:n.l[1],z:n.l[2],q:new Map});if(!c.q.has(n.r))c.q.set(n.r,[]);c.q.get(n.r).push(j)}
 const V=P.filter(c=>c.q.size>1);
 // em cada round, a janela mais curta que tem uma granada de cada lugar
 const janela=(S,r)=>{let m=null;for(const j0 of S[0].q.get(r)||[]){const t0=D.nades[j0].t,L=[j0];let ok=true;for(const c of S.slice(1)){const g=(c.q.get(r)||[]).filter(j=>!L.includes(j)).sort((a,b)=>Math.abs(D.nades[a].t-t0)-Math.abs(D.nades[b].t-t0))[0];if(g==null){ok=false;break}L.push(g)}if(!ok)continue;const T=L.map(j=>D.nades[j].t),d=Math.max(...T)-Math.min(...T);if(d<=JAN&&(!m||d<m.d))m={r,d,L}}return m},usos=S=>[...S[0].q.keys()].map(r=>janela(S,r)).filter(Boolean);
 let nivel=[],todos=[];for(let a=0;a<V.length;a++)for(let b=a+1;b<V.length;b++){const u=usos([V[a],V[b]]);if(u.length>1)nivel.push({i:[a,b],u})}
 while(nivel.length){todos.push(...nivel);const nx=new Map;for(const c of nivel)for(let b=c.i[c.i.length-1]+1;b<V.length;b++){const i=[...c.i,b],k=i.join();if(nx.has(k)||i.length>7)continue;const u=usos(i.map(z=>V[z]));if(u.length>1)nx.set(k,{i,u})}nivel=[...nx.values()].slice(0,600)}
 // fica só o maior conjunto quando os menores acontecem nos mesmos rounds
 const f=todos.filter(c=>!todos.some(z=>z.i.length>c.i.length&&z.u.length>=c.u.length&&c.i.every(q=>z.i.includes(q))));
 f.sort((a,b)=>(b.i.length-1)*b.u.length-(a.i.length-1)*a.u.length||b.i.length-a.i.length);const saiu=[];for(const c of f){/* evita listar quase o mesmo combo */if(saiu.some(z=>{const m=c.i.filter(q=>z.i.includes(q)).length;return m/(c.i.length+z.i.length-m)>=.5}))continue;saiu.push(c);if(saiu.length>=12)break}
 return saiu.map(c=>{const u=c.u.sort((a,b)=>a.d-b.d).map(z=>({...z,L:z.L.sort((a,b)=>D.nades[a].t-D.nades[b].t)}));return{u,ex:u[0].L,time,lado,rs:u.map(z=>z.r).sort((a,b)=>a-b),v:u.filter(z=>D.rounds[z.r-1].win===lado).length}})}
