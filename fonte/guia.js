// Treino do CS2: anotações de mapa no mesmo formato dos guias oficiais da Valve
function montaGuia(mapa,itens){
 const id=()=>crypto.randomUUID(),q=s=>'"'+String(s).replace(/[\\"]/g,"'").replace(/\s+/g,' ').trim()+'"',f=v=>{const s=(+v).toFixed(6).replace(/0+$/,'');return s.endsWith('.')?s+'0':s},v3=a=>`[ ${a.map(f).join(', ')} ]`,txt=(k,t,s,a,b)=>`\t\t${k} = \n\t\t{\n\t\t\tText = ${q(t)}\n\t\t\tFontSize = ${s}\n\t\t\tFadeInDist = ${f(a)}\n\t\t\tFadeOutDist = ${f(b)}\n\t\t\tShowBackground = true\n\t\t}\n`;
 let n=0,o='';const no=(sub,i,pos,ang,extra,off,face,t,d,fd)=>{o+=`\tMapAnnotationNode${n++} = \n\t{\n\t\tEnabled = true\n\t\tType = "grenade"\n\t\tId = "${i}"\n\t\tSubType = "${sub}"\n\t\tPosition = ${v3(pos)}\n\t\tAngles = ${v3(ang)}\n\t\tVisiblePfx = true\n${sub==='main'?'\t\tColor = [ 255, 255, 255 ]\n':''}\t\tTextPositionOffset = ${v3(off)}\n\t\tTextFacePlayer = ${face}\n\t\tTextHorizontalAlign = "center"\n\t\tRevealOnSuccess = false\n${txt('Title',t,fd[0],fd[1],fd[2])}${txt('Desc',d,75,fd[3],fd[2])}${extra}\t}\n`};
 for(const g of itens){const m=id(),[p,y]=g.ang,r=Math.PI/180,olho=g.agachado?46.05:64.06,alvo=[g.pos[0]+100*Math.cos(p*r)*Math.cos(y*r),g.pos[1]+100*Math.cos(p*r)*Math.sin(y*r),g.pos[2]+olho-100*Math.sin(p*r)];
  no('main',m,g.pos,[0,y,0],`\t\tStreakLimitGuidesOn = 2\n\t\tStreakLimitGuidesOff = 2\n\t\tJumpThrow = ${!!g.pulo}\n\t\tGrenadeType = "${g.tipo}"\n`,[0,0,60],true,g.titulo,g.onde,[125,600,40,300]);
  no('aim_target',id(),alvo,[p,y,0],`\t\tMasterNodeId = "${m}"\n`,[0,0,30],false,g.titulo,g.como,[125,50,-1,50]);
  no('destination',id(),g.cai,[p,y,0],`\t\tMasterNodeId = "${m}"\n\t\tDistanceThreshold = ${f(g.raio)}\n`,[0,0,0],false,'','',[75,50,-1,50])}
 return`<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n\tMapName = "${mapa}"\n\tWorkshopSubmissionID = ""\n\tScreenText = \n\t{\n\t}\n${o}}\n`}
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
