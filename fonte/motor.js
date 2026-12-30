// pintura de cada arma: a mesma arma com pinturas diferentes vira nomes repetidos em wd, e sk[n] = [pintura, semente, desgaste] ou 0
function pinturas(C){const wd=[...C.active_weapon_name.d],n0=wd.length,sk=wd.map(()=>0),base=wd.map((_,i)=>i),M=new Map,I=C.weapon_skin_id,S=C.weapon_paint_seed,F=C.weapon_float;
 return{wd,sk,pele:i=>{const q=C.active_weapon_name.c[i];if(q===4294967295)return-1;const p=I&&I[i];if(!(p>0&&p<1e5))return q;const s=Math.trunc(S&&S[i]||0),f=Math.max(0,Math.min(1,+(F&&F[i]||0).toFixed(5))),k=q+'|'+p+'|'+s+'|'+f;let n=M.get(k);if(n==null){M.set(k,n=wd.length);wd.push(wd[q]);sk.push([p,s,f]);base.push(q)}return n},
  // a pintura às vezes chega um instante depois da arma: o pedaço sem ela pega a do mesmo trecho
  firma:w=>{for(let a=0;a<w.length;){let b=a+1,c=w[a]>=n0?w[a]:-1;while(b<w.length&&w[b]>=0&&w[a]>=0&&base[w[b]]===base[w[a]]){if(c<0&&w[b]>=n0)c=w[b];b++}if(c>=0)for(let i=a;i<b;i++)if(w[i]>=n0)c=w[i];else w[i]=c;a=b}return w}}}
// luvas de cada jogador: [modelo, pintura, semente, desgaste] ou 0. E o código de mira de cada um: [[round em que passou a usar, código], ...]
function luvasDe(D,R,ids){const L=ids.map(()=>0),M=ids.map(()=>[]);try{const T=R.map(r=>Math.max(1,r.s+320)),B=D.ticks(['crosshair_code','glove_item_idx','glove_paint_id','glove_paint_seed','glove_paint_float'],Int32Array.from([...new Set(T)].sort((a,b)=>a-b))),s=B.steamid,K=B.crosshair_code,G=B.glove_paint_id;for(let i=0;i<B.tick.length;i++){const j=s.c[i]===4294967295?-1:ids.indexOf(s.d[s.c[i]]),p=G?G[i]:0;if(j>=0&&K){const c=K.d[K.c[i]],m=M[j];if(c&&(!m.length||m[m.length-1][1]!==c))m.push([m.length?T.indexOf(B.tick[i]):0,c])}if(j>=0&&!L[j]&&p>0&&B.glove_item_idx[i]>0)L[j]=[B.glove_item_idx[i],p,Math.trunc(B.glove_paint_seed[i]||0),+(B.glove_paint_float[i]||0).toFixed(5)]}}catch(e){}return[L,M]}
// Lê a demo e devolve a partida pronta para o site. Roda num Web Worker.
function analisar(D, avisa, mapas){
 const TR=64,STEP=16,O=m=>m instanceof Map?Object.fromEntries(m):m;
 const map=O(D.header()).map_name||'?',zlim=mapas[map]?.z;
 avisa(25,'Lendo rounds, mortes e tiros');
 const NM=['round_freeze_end','round_end','round_officially_ended','begin_new_match','cs_win_panel_match','weapon_fire','smokegrenade_detonate','flashbang_detonate','hegrenade_detonate','inferno_startburn','decoy_started','smokegrenade_expired','inferno_expire','player_hurt','player_death','bomb_begindefuse','bomb_planted','bomb_defused','bomb_exploded','bomb_pickup','bomb_dropped'];
 const ev={};for(const n of NM)ev[n]=[];for(const e of D.events(NM,['X','Y','last_place_name'],['is_warmup_period']))  {const o=O(e);(ev[o.event_name]||=[]).push(o)}
 const num=v=>typeof v==='bigint'?Number(v):v,T=e=>num(e.tick);
 for(const n in ev)ev[n].sort((a,b)=>T(a)-T(b));
 // rounds: ignora aquecimento, faca e reinícios
 const live=ev.round_freeze_end.filter(e=>!e.is_warmup_period).map(T),nm=ev.begin_new_match.map(T).filter(t=>live.some(f=>f>t)),ini=nm.length?nm[nm.length-1]:0,fe=[...new Set(live.filter(t=>t>ini))];
 const W=w=>w===2||w==='2'||w==='T'?'T':w===3||w==='3'||w==='CT'?'CT':null,R=[],fim=ev.cs_win_panel_match.map(T);
 fe.forEach((f,i)=>{const nx=fe[i+1]??Infinity;let e=ev.round_end.find(q=>T(q)>f&&T(q)<nx),et,win,why;
  if(e){et=T(e);win=W(e.winner);why=String(e.reason??'')}else{const p=fim.find(t=>t>f&&t<nx);if(p==null)return;et=p;const x=ev.bomb_exploded.find(q=>T(q)>f&&T(q)<=p),d=ev.bomb_defused.find(q=>T(q)>f&&T(q)<=p);win=x?'T':d?'CT':null;why=''}
  const o=ev.round_officially_ended.map(T).find(t=>t>=et);R.push({n:R.length+1,s:f,e:et,x:Math.min(o??et+320,et+320,nx-1),win,why})});
 if(!R.length)throw Error('Não achei nenhum round completo nessa demo.');
 const rnd=t=>R.find(r=>r.s<=t&&t<=r.x),rt=(r,t)=>Math.round((t-r.s)/TR*100)/100;
 const GK={weapon_smokegrenade:'smoke',weapon_flashbang:'flash',weapon_hegrenade:'he',weapon_molotov:'fire',weapon_incgrenade:'fire',weapon_decoy:'decoy'};
 const th=ev.weapon_fire.filter(e=>GK[e.weapon]&&rnd(T(e)));
 const need=new Set;for(const r of R)for(let t=r.s;t<=r.x;t+=STEP)need.add(t);
 for(const e of th)for(let t=T(e)-128;t<T(e)+12;t++)need.add(t);for(const e of ev.flashbang_detonate)if(rnd(T(e)))for(let t=T(e)-2;t<T(e)+6;t++)need.add(t);
 avisa(45,'Lendo as posições dos jogadores');
 const C=D.ticks(['X','Y','Z','yaw','pitch','health','team_num','active_weapon_name','is_airborne','velocity_X','velocity_Y','flash_duration','last_place_name','duck_amount','m_flThrowStrength','team_clan_name','current_equip_value','inventory','armor_value','has_helmet','has_defuser','balance','FORWARD','LEFT','BACK','RIGHT','JUMP','DUCK','is_walking','FIRE','RIGHTCLICK','is_in_reload','is_scoped','zoom_lvl','item_def_idx','weapon_skin_id','weapon_paint_seed','weapon_float'],Int32Array.from([...need].filter(t=>t>0).sort((a,b)=>a-b)));
 const str=(c,i)=>c&&c.c[i]!==4294967295?c.d[c.c[i]]:null,n=C.tick.length,sid=C.steamid,ids0=[],seen=new Map;
 const row=new Map;for(let i=0;i<n;i++){const s=sid.c[i];if(s===4294967295||sid.d[s]==='0')continue;row.set(C.tick[i]*256+s,i)}
 const code={};sid.d.forEach((s,i)=>code[s]=i);const at=(t,s)=>row.get(t*256+code[s]);
 // jogadores e times: o time é definido pelo lado em que estava em cada round
 const P=new Map;R.forEach((r,ri)=>{for(const s of sid.d){const i=at(r.s,s);if(i==null)continue;const tm=C.team_num[i];if(tm!==2&&tm!==3)continue;if(!P.has(s))P.set(s,{r:ri,tm,clan:str(C.team_clan_name,i)||'',name:str(C.name,i)||'?'})}});
 // troca de lado: compara a maioria com o primeiro round
 const base=new Map([...P].filter(([,p])=>p.r===0).map(([s,p])=>[s,p.tm])),swap=R.map(r=>{let k=0;for(const[s,tm]of base){const i=at(r.s,s);if(i!=null)k+=C.team_num[i]===tm?1:-1}return k<0});
 for(const p of P.values())p.t=(p.tm===2)!==swap[p.r]?0:1;
 const nome=k=>{const m={};for(const p of P.values())if(p.t===k&&p.clan&&!/^(terrorist|counter-?terrorist|ct|t)s?$/i.test(p.clan))m[p.clan]=(m[p.clan]||0)+1;return Object.entries(m).sort((a,b)=>b[1]-a[1])[0]?.[0]};
 let teams=[nome(0)||'Time 1',nome(1)||'Time 2'];if(teams[0]===teams[1])teams=['Time 1','Time 2'];
 const ids=[...P.keys()].sort((a,b)=>P.get(a).t-P.get(b).t||P.get(a).name.localeCompare(P.get(b).name)),ix=Object.fromEntries(ids.map((s,i)=>[s,i])),side=(r,j)=>(P.get(ids[j]).t===0)!==swap[r.n-1]?'T':'CT';
 // a mesma arma com pinturas diferentes vira nomes repetidos na lista; sk guarda a pintura de cada um: [pintura, semente, desgaste]
 const{wd,sk,pele,firma}=pinturas(C),[luvas,miras]=luvasDe(D,R,ids),rle=a=>{const o=[];a.forEach((v,i)=>{if(!o.length||o[o.length-1][1]!==v)o.push([i,v])});return o};
 for(const r of R){r.team={T:swap[r.n-1]?1:0,CT:swap[r.n-1]?0:1};r.eq={T:0,CT:0};r.pl=[];r.kills=[];r.shots=[];r.fc=[];r.hu=[];r.df=[];
  ids.forEach((s,j)=>{const x=[],y=[],a=[],h=[],w=[],z=[];let l=null;for(let t=r.s;t<=r.x;t+=STEP){const i=at(t,s)??l;if(i==null){x.push(0);y.push(0);a.push(0);h.push(0);w.push(-1);z.push(0);continue}const ok=at(t,s)!=null;l=i;x.push(Math.round(C.X[i]));y.push(Math.round(C.Y[i]));a.push(Math.round(C.yaw[i]));h.push(ok?C.health[i]||0:0);w.push(pele(i));z.push(zlim!=null&&C.Z[i]<zlim?1:0)}
   const i0=at(r.s,s);if(i0!=null)r.eq[side(r,j)]+=C.current_equip_value[i0]||0;const p={side:side(r,j),x,y,a,h:rle(h),w:rle(firma(w))};if(zlim!=null)p.z=rle(z);r.pl.push(p)})}
 // kit: armas e granadas (sem a faca), colete, capacete, kit de desarme e dinheiro, só quando mudam
 const KD=C.inventory?C.inventory.d.map(k=>k?k.split('|').filter(x=>x&&!/knife|karambit|bayonet|daggers|navaja|talon/i.test(x)):[]):[];
 if(C.inventory)for(const r of R)ids.forEach((s,j)=>{const k=[],a=[],m=[];let l=null;for(let t=r.s;t<=r.x;t+=STEP){const i=at(t,s)??l;if(i==null){k.push(-1);a.push(0);m.push(0);continue}l=i;const q=C.inventory.c[i];k.push(q===4294967295?-1:q);a.push((C.armor_value[i]||0)+(C.has_helmet[i]?1000:0)+(C.has_defuser[i]?10000:0));m.push(C.balance[i]||0)}const p=r.pl[j];p.k=rle(k);p.ar=rle(a);p.m=rle(m)});
 // recarregando (1) e luneta aberta (2 ou 4): o 3D usa para a animação e a mira
 if(C.is_in_reload)for(const r of R)ids.forEach((s,j)=>{const f=[];for(let t=r.s;t<=r.x;t+=STEP){const i=at(t,s);f.push(i==null?0:(C.is_in_reload[i]?1:0)|(C.is_scoped&&C.is_scoped[i]?C.zoom_lvl[i]>1?4:2:0))}r.pl[j].f=rle(f)});
 const uid=e=>String(e.user_steamid??''),aid=e=>String(e.attacker_steamid??'');
 for(const k of ev.player_death){const r=rnd(T(k)),v=ix[uid(k)];if(!r||v==null)continue;const a=ix[aid(k)]??null;r.kills.push({t:rt(r,T(k)),a,v,w:k.weapon,hs:k.headshot?1:0,sm:k.thrusmoke?1:0,x:Math.round(k.user_X),y:Math.round(k.user_Y),ax:a==null||k.attacker_X==null?null:Math.round(k.attacker_X),ay:a==null||k.attacker_Y==null?null:Math.round(k.attacker_Y),as:ix[String(k.assister_steamid??'')]??null,fa:k.assistedflash?1:0})}
 for(const k of ev.weapon_fire){const r=rnd(T(k)),j=ix[uid(k)];if(r&&j!=null&&!GK[k.weapon]){const f=/knife|bayonet/.test(k.weapon);(f?r.fc:r.shots).push([rt(r,T(k)),j])}}
 // cada tiro como o servidor fez: para onde a bala saiu (já com o coice), o coice da mira nesse instante, a velocidade dele e o quanto a bala podia abrir. Ângulos em centésimos de grau, abertura em décimos de milésimo
 {let F=[];try{F=D.events(['fire_bullets'],[],[]).map(O)}catch(e){}if(F.length){const pt=['Angle.x','Angle.y','AngleVel.x','AngleVel.y'].map(a=>'CCSPlayerPawn.m_aimPunch'+a),K=new Map;let B={};try{B=D.ticks(['CCSPlayerPawn.m_aimPunchAngle','CCSPlayerPawn.m_aimPunchAngleVel'],Int32Array.from([...new Set(F.map(T))].sort((a,b)=>a-b)));const bs=B.steamid;for(let i=0;i<B.tick.length;i++)if(bs.c[i]!==4294967295)K.set(B.tick[i]+'|'+bs.d[bs.c[i]],i)}catch(e){B={}}
  const por={},c2=v=>Math.round((v||0)*100);for(const f of F)if(f.angles_x!=null)(por[ix[uid(f)]]||=[]).push(f);
  for(const r of R)for(const q of r.shots){const t=r.s+q[0]*TR,L=por[q[1]]||[];let a=0,b=L.length;while(a<b){const m=a+b>>1;T(L[m])<t-1.6?a=m+1:b=m}const f=L[a];if(!f||T(f)>t+1.6)continue;const i=K.get(T(f)+'|'+uid(f));q.push(c2(f.angles_x),c2(((f.angles_y+540)%360+360)%360-180),...pt.map(k=>i==null||!B[k]?0:c2(B[k][i])),Math.round(((f.inaccuracy||0)+(f.spread||0))*1e4))}}}
 // morte: o empurrão que o servidor deu no corpo e onde, contado a partir do pé de quem morreu
 {const L=[];for(const k of ev.player_death){const r=rnd(T(k)),v=ix[uid(k)];if(r&&v!=null)L.push([T(k),uid(k),r.kills.find(q=>q.v===v&&q.t===rt(r,T(k))),k])}
  if(L.length)try{const f='CCSPlayerPawn.m_vRagdollDamageForce',p='CCSPlayerPawn.m_vRagdollDamagePosition',B=D.ticks([f,p,'X','Y','Z'],Int32Array.from([...new Set(L.map(l=>l[0]))].sort((a,b)=>a-b))),bs=B.steamid,K=new Map;for(let i=0;i<B.tick.length;i++)if(bs.c[i]!==4294967295)K.set(B.tick[i]+'|'+bs.d[bs.c[i]],i);
   if(B[f+'.x'])for(const[t,s,k]of L){const i=K.get(t+'|'+s);if(i==null||!k)continue;const F=['.x','.y','.z'].map(a=>B[f+a][i]),P=['.x','.y','.z'].map((a,j)=>B[p+a][i]-B['XYZ'[j]][i]);if(F.every(Number.isFinite)&&Math.hypot(...F)>1&&Math.hypot(...P)<150)k.fo=[...F,...P].map(Math.round)}}catch(e){}}
 // para os sons: quem levou, de quem, e se foi na cabeça (1), com colete (2), de faca (4) ou facada forte (8); e quem começou a desarmar
 for(const h of ev.player_hurt){const r=rnd(T(h)),v=ix[uid(h)],a=ix[aid(h)]??-1,k=/knife|bayonet/.test(h.weapon);if(r&&v!=null&&!/inferno|molotov|incgrenade|hegrenade/.test(h.weapon))r.hu.push([rt(r,T(h)),v,a,(h.hitgroup==='head'?1:0)+(num(h.dmg_armor)>0?2:0)+(k?4:0)+(k&&num(h.dmg_health)>=55?8:0)])}
 for(const b of ev.bomb_begindefuse){const r=rnd(T(b)),j=ix[uid(b)];if(r&&j!=null)r.df.push([rt(r,T(b)),j])}
 for(const b of ev.bomb_planted){const r=rnd(T(b)),j=ix[uid(b)];if(r&&j!=null)r.bomb={t:rt(r,T(b)),x:Math.round(b.user_X),y:Math.round(b.user_Y),site:/A$/.test(b.user_last_place_name||'')?'A':/B$/.test(b.user_last_place_name||'')?'B':'?',p:j}}
 const be=[...ev.bomb_pickup.map(b=>[T(b),1,ix[uid(b)]??null,0,0]),...ev.bomb_dropped.filter(b=>b.user_X!=null).map(b=>[T(b),0,ix[uid(b)]??null,Math.round(b.user_X),Math.round(b.user_Y)])].sort((a,b)=>a[0]-b[0]);
 R.forEach((r,i)=>{const lo=i?R[i-1].e:0,p=be.filter(b=>b[0]>lo&&b[0]<=r.s);r.c4=(p.length?[[0,...p[p.length-1].slice(1)]]:[]).concat(be.filter(b=>b[0]>r.s&&b[0]<=r.x).map(b=>[rt(r,b[0]),...b.slice(1)]))});
 // dano real por round, sem contar o que passa da vida
 for(const r of R)r.dm=ids.map(()=>0);const dmg=ids.map(()=>0),hp=new Map;const util=[];
 for(const h of ev.player_hurt){const r=rnd(T(h)),v=ix[uid(h)],a=ix[aid(h)];if(!r||v==null)continue;const k=r.n+'|'+v,b=hp.get(k)??100,now=num(h.health)||0,d=Math.max(0,Math.min(b-now,num(h.dmg_health)??999));hp.set(k,now);if(a==null||P.get(ids[a]).t===P.get(ids[v]).t)continue;if(T(h)<=r.x){dmg[a]+=d;r.dm[a]+=d}util.push([T(h),a,h.weapon,d])}
 avisa(75,'Seguindo a trajetória das granadas');
 const G=D.grenades(),tn={CSmokeGrenadeProjectile:'smoke',CFlashbangProjectile:'flash',CHEGrenadeProjectile:'he',CMolotovProjectile:'fire',CDecoyProjectile:'decoy'},pr={},lst={};
 for(let i=0;i<G.tick.length;i++){const k=tn[str(G.grenade_type,i)],x=G.x[i];if(!k||x!==x)continue;const s=str(G.steamid,i),q=k+s+'|'+G.grenade_entity_id[i],l=lst[q];if(l&&G.tick[i]-l[l.length-1]<=8&&G.tick[i]>=l[l.length-1])l.push(G.tick[i]);else{const m=lst[q]=[G.tick[i]];m.i=[];(pr[k+s]||=[]).push(m)}lst[q].i.push(i)}
 const pts=[];for(let i=0;i<n;i+=7)if(C.health[i]>0&&!C.is_airborne[i]&&str(C.last_place_name,i))pts.push(i);
 const place=(x,y)=>{const b=[];for(const i of pts){const d=(C.X[i]-x)**2+(C.Y[i]-y)**2;if(b.length<15||d<b[14][0]){let j=b.length;while(j&&b[j-1][0]>d)j--;b.splice(j,0,[d,i]);if(b.length>15)b.pop()}}const m={};for(const[,i]of b){const s=str(C.last_place_name,i);m[s]=(m[s]||0)+1}return Object.entries(m).sort((a,b)=>b[1]-a[1])[0]?.[0]||'?'};
 const det={smoke:ev.smokegrenade_detonate,flash:ev.flashbang_detonate,he:ev.hegrenade_detonate,fire:ev.inferno_startburn,decoy:ev.decoy_started},exp={smoke:ev.smokegrenade_expired,fire:ev.inferno_expire},N=[],reais=[],r2=v=>Math.round(v*100)/100;
 for(const e of th){const s=uid(e),t=T(e),r=rnd(t),k=GK[e.weapon],j=ix[s],q=at(t,s);if(j==null||q==null)continue;const c=(pr[k+s]||[]).find(c=>c[0]-t>=-4&&c[0]-t<=40);if(!c)continue;
  const t0=c[0],te=c[c.length-1],d=det[k].find(d=>uid(d)===s&&T(d)>t0&&T(d)<=te+10),ok=d&&k!=='decoy',td=ok?T(d):te,li=c.i[c.i.length-1],L=ok?[d.x,d.y,d.z]:[G.x[li],G.y[li],G.z[li]];
  const x=ok&&exp[k]?exp[k].find(u=>u.entityid===d.entityid&&T(u)>td&&T(u)<td+1600):null,path=[];c.forEach((tk,m)=>{if(tk<=td&&m%6===0)path.push([Math.round(G.x[c.i[m]]),Math.round(G.y[c.i[m]]),Math.round(G.z[c.i[m]])])});path.push(L.map(Math.round));
  let air=false;for(let u=t-1;u<=Math.max(t0,t);u++){const i=at(u,s);if(i!=null&&C.is_airborne[i])air=true}let st=q,sol=0;if(air)for(let u=t;u>=t-64;u--){const i=at(u,s);if(i!=null&&!C.is_airborne[i]){st=i;sol=t-u;break}}
  let ts=1;for(let u=t;u>=t-64;u--){const i=at(u,s),v=i==null?NaN:C.m_flThrowStrength[i];if(v===v){ts=v;break}}
  const o={k,p:j,side:side(r,j),r:r.n,t:rt(r,t),d:rt(r,td),e:x?rt(r,T(x)):null,path,l:L.map(Math.round),ok:ok?1:0,pos:[r2(C.X[st]),r2(C.Y[st]),r2(C.Z[st])],ang:[r2(C.pitch[q]),r2(C.yaw[q])],air:air?1:0,sp:Math.round(Math.hypot(C.velocity_X[st]||0,C.velocity_Y[st]||0)),duck:C.duck_amount[q]>.4?1:0,ts:r2(ts),...(air?{aj:sol}:{}),fr:place(C.X[st],C.Y[st]),to:place(L[0],L[1])};
  // teclas dos 2 s antes de soltar, em bits: W A S D pulo agachar andar esquerdo direito
  if(C.FORWARD){const KB=['FORWARD','LEFT','BACK','RIGHT','JUMP','DUCK','is_walking','FIRE','RIGHTCLICK'],q=[];for(let u=t-128;u<=t+8;u++){const i=at(u,s);let b=0;if(i!=null)KB.forEach((n,m)=>{if(C[n]&&C[n][i]===1)b|=1<<m});if(!q.length||q[q.length-1][1]!==b)q.push([u-t,b])}o.tc=q;
   let u=t;for(;u>t-128;u--){const i=at(u,s);if(i!=null&&!C.is_airborne[i]&&Math.hypot(C.velocity_X[i]||0,C.velocity_Y[i]||0)<8)break}const i=at(u,s);if(i!=null){const d=Math.hypot(C.X[i]-C.X[st],C.Y[i]-C.Y[st]);if(d>24)o.p0={t:u-t,pos:[r2(C.X[i]),r2(C.Y[i]),r2(C.Z[i])],d:Math.round(d),mv:u<=t-128?1:0}}}
  if(k==='flash'&&ok){o.en=[];o.al=[];ids.forEach((z,m)=>{let a=null,b=0;for(let u=td-2;u<=td+5;u++){const i=at(u,z);if(i==null||!(C.health[i]>0))continue;const f=C.flash_duration[i]||0;if(a==null)a=f;b=Math.max(b,f)}if(a!=null&&b>a+.05&&b>=1)(P.get(z).t!==P.get(s).t?o.en:o.al).push([m,Math.round(b*10)/10])})}
  if(k==='he'||k==='fire'){const re=k==='he'?/hegrenade/:/inferno|molotov|incgrenade/;o.dmg=util.filter(h=>h[1]===j&&re.test(h[2])&&h[0]>=td-1&&h[0]<=td+(k==='he'?2:512)).reduce((a,h)=>a+h[3],0)}
  if(ok&&(k==='smoke'||k==='fire'))reais.push([o,num(d.entityid),td,x?T(x):Math.min(r.x,td+(k==='smoke'?1410:450))]);N.push(o)}
 // o que o servidor gravou de cada smoke e de cada fogo: paredes e pontos de saída da fumaça, lugar e hora em que cada chama nasceu e apagou
 if(reais.length&&D.efeitos){avisa(82,'Lendo a forma real das smokes e do fogo');const Q=new Set;for(const[o,,a,b]of reais)if(o.k==='smoke')Q.add(Math.max(a+1,Math.min(a+300,b-2)));else for(let t=a;t<=b+8;t+=t<a+128?4:16)Q.add(t);
  const E=D.efeitos(Int32Array.from([...Q].sort((a,b)=>a-b))),por=new Map;for(const e of E){const l=por.get(e.id);l?l.push(e):por.set(e.id,[e])}
  for(const[o,id,a,b]of reais){const L=(por.get(id)||[]).filter(e=>e.t>=a&&e.t<=b+8&&(o.k==='smoke'?e.v:e.f));if(!L.length)continue;
   if(o.k==='smoke'){const v=cubos(L[L.length-1].v);if(v)o.v={p:[...L[L.length-1].p].map(r2),b:v}}
   else{const F=[];for(const e of L){const u=r2((e.t-a)/TR);for(let i=0;i*4<e.f.length;i++){const q=e.f.subarray(i*4,i*4+4),f=F[i];if(q[3]){if(!f)F[i]=[Math.round(q[0]),Math.round(q[1]),Math.round(q[2]),u,null];else if(f[4]!=null)f[4]=null}else if(f&&f[4]==null)f[4]=u}}const f=F.filter(Boolean);if(f.length)o.f=f}}}
 // movimento em 3D: 16 quadros por segundo de cada jogador, em colunas de diferenças (x, y, z em meias unidades; mira em centésimos; agachado + no ar + vivo)
 avisa(88,'Guardando os movimentos em 3D');
 {const S3=4,nt=[];for(const r of R)for(let t=r.s;t<=r.x;t+=S3)if(t>0)nt.push(t);const B=D.ticks(['X','Y','Z','yaw','pitch','duck_amount','is_airborne','health'],Int32Array.from(nt)),bs=B.steamid,cd={};bs.d.forEach((s,i)=>cd[s]=i);const rw=new Map;for(let i=0;i<B.tick.length;i++)if(bs.c[i]!==4294967295)rw.set(B.tick[i]*256+bs.c[i],i);
  const w16=v=>(v+32768&65535)-32768;for(const r of R){const q=Math.floor((r.x-r.s)/S3)+1;r.m3=ids.map(s=>{const o=new Int16Array(q*6),A=[0,0,0,0,0,0];let i=null;for(let k=0;k<q;k++){const z=rw.get((r.s+k*S3)*256+cd[s]),ok=z!=null;if(ok)i=z;const v=i==null?[0,0,0,0,0,0]:[B.X[i]*2,B.Y[i]*2,B.Z[i]*2,B.yaw[i]*100,B.pitch[i]*100,Math.round((B.duck_amount[i]||0)*100)+(B.is_airborne[i]?128:0)+(ok&&B.health[i]>0?256:0)].map(Math.round);for(let c=0;c<6;c++){o[c*q+k]=w16(v[c]-A[c]);A[c]=v[c]}}return o})}}
 for(const r of R){delete r.s0}
 return{v:2,kits:KD,map,step:STEP/TR,teams,players:ids.map((s,i)=>({n:P.get(s).name,t:P.get(s).t,dmg:dmg[i]})),weapons:wd,...(sk.some(x=>x)?{sk}:{}),...(luvas.some(x=>x)?{luvas}:{}),...(miras.some(x=>x.length)?{miras}:{}),rounds:R,nades:N}
}
// registro de cubos da smoke. Quadros de 7 ticks: índice e tamanho (u16), um byte de estado, um de partes (1: pontos de saída de 8 bytes; 2: blocos de 4x4x4, índice u16 e 64 bits de parede, tudo em ordem de Morton).
// Guarda só o que forma a nuvem (até 280 ticks): quantos pontos, x y z de cada um, e por bloco o índice, o quadro e os 64 bits
function cubos(b){const v=new DataView(b.buffer,b.byteOffset,b.length),S=[],B=[];let o=0;while(o+6<=b.length){const q=v.getUint16(o,true),n=v.getUint16(o+2,true),fim=o+4+n;if(n<2||fim>b.length)break;let p=o+6;const f=b[o+5];if(f&1){const c=b[p++];for(let i=0;i<c&&p+8<=fim;i++,p+=8)S.push(b[p],b[p+1],b[p+2])}if(f&2&&p+2<=fim){const c=v.getUint16(p,true);p+=2;for(let i=0;i<c&&p+10<=fim;i++,p+=10)if(q<=40)B.push(b[p],b[p+1],q,...b.subarray(p+2,p+10))}o=fim}
 return S.length&&B.length?btoa(String.fromCharCode(S.length/3,...S,...B)):null}
