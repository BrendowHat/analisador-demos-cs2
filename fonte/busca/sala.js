// ---------- treino em grupo: até cinco pessoas no mesmo mapa. Os navegadores falam direto uns com os outros (WebRTC); o servidor público do PeerJS só apresenta cada par
// Cada um manda onde está e o que a mão faz (o mesmo formato do boneco que copia) e o arremesso de cada granada. A conta do voo, da smoke e do fogo é a mesma em todos, com o mesmo sorteio, então o resultado sai igual sem mandar o resultado
const SALA=(()=>{
 const VER=3,VAGAS='abcde',CORES={a:'#5fb4ff',b:'#69e573',c:'#ffd84a',d:'#ff9b45',e:'#cf95ff'},SINAL=(()=>{try{return localStorage.getItem('sinal')}catch(e){}})(),TICK=15.625,agoraP=()=>performance.now(),fin=Number.isFinite,sorte=n=>[...crypto.getRandomValues(new Uint8Array(n))].map(v=>'abcdefghjkmnpqrstuvwxyz23456789'[v%31]).join('');
 // S: a sala (cod, lado: a minha vaga, de a até e, tok). G: por vaga, a ligação com quem está nela (c) e o amigo (a). H: granadas de todos no último minuto, para quem chega depois ou volta do mapa ver as que ainda valem
 let S=null,G={},H=[],R=null,TV=null,suja=false,seguindo=false,NOME='',estS='',nPas=0;try{NOME=(localStorage.getItem('nome')||'').slice(0,20)}catch(e){}
 const link=()=>`${location.origin}${location.pathname}?mapa=${MAPA}${tQ('ver')}#sala=${S.cod}`,AM=()=>{const L=[];for(const l of VAGAS)if(G[l]&&G[l].a)L.push(G[l].a);return L},prontos=()=>AM().filter(a=>a.oi),nomeL=l=>G[l]&&G[l].a?G[l].a.nome:'',
  // o quadro de estratégias mora em outro arquivo e pode não estar na página
  tQ=f=>{try{return QD[f]()||''}catch(e){return''}},
  // outras partes do site que usam a mesma sala: recebe(m,p), entrou(p), saiu(p). p: {id: a vaga, nome, cor}
  canais={},paraC=(f,...x)=>{for(const n in canais)try{canais[n][f]&&canais[n][f](...x)}catch(e){console.error('sala',n,e)}};
 // ---------- apresentação, com a biblioteca do próprio PeerJS (o servidor deles recusa quem fala fora do formato). Cada um fica com a primeira vaga livre, e quem chega chama todas as outras
 const idV=(s,l)=>`cs2dupla-${s.cod}-${l}`,vagaDe=(s,id)=>{const m=/^cs2dupla-(\w+)-([a-e])$/.exec(id);return m&&m[1]===s.cod&&m[2]!==s.lado?m[2]:''},guardaS=s=>{try{sessionStorage.setItem('sala',JSON.stringify({cod:s.cod,lado:s.lado,tok:s.tok,dono:s.dono}))}catch(e){}};
 function abre(cod,novo){if(S)sai(1);let g=null;try{g=JSON.parse(sessionStorage.getItem('sala')||'null')}catch(e){}S=g&&g.cod===cod&&/^[a-e]$/.test(g.lado)&&typeof g.tok==='string'?{...g}:{cod,lado:'a',tok:sorte(16),dono:!!novo};S.novo=!novo;S.criei=!!novo;S.nq=S.nv=0;S.falta=new Set;S.fase='abrindo';G={};H=[];VI=vidaN();if(novo)paraC('sozinho');liga();painel()}
 let LIB=null;const lib=()=>LIB||(LIB=new Promise((f,x)=>{const e=document.createElement('script');e.src='busca/peerjs.min.js?v=1.5.5';e.onload=f;e.onerror=()=>{LIB=null;e.remove();x(Error('peerjs'))};document.head.append(e)}));
 const denovo=(s,ms)=>{clearTimeout(s.td);s.td=setTimeout(()=>S===s&&liga(),ms)},espera=s=>Math.min(30,2**++s.nq)*1000,semS=s=>{if(!AM().length&&s.nq>0){s.fase='semsinal';painel()}},vaga=(l)=>G[l]||(G[l]={l,c:null,a:null,erros:0});
 async function liga(){const s=S;if(s.peer){const p=s.peer;s.peer=null;p.destroy()}try{await lib()}catch(e){if(S===s){s.nq++;semS(s);denovo(s,espera(s))}return}if(S!==s||s.peer)return;
  const p=s.peer=new Peer(idV(s,s.lado),{token:s.tok,debug:0,...(SINAL?{host:'localhost',port:+SINAL,path:'/',secure:false}:{})}),meu=()=>S===s&&s.peer===p;let abriu=false;
  p.on('open',()=>{if(!meu())return;abriu=true;s.nq=s.nv=0;s.fase='ok';guardaS(s);if(s.criei&&s.lado==='a')s.criei=false;else for(const l of VAGAS)if(l!==s.lado&&!vaga(l).a)chama(l,1);setTimeout(()=>{if(S===s&&s.falta.size){s.falta.clear();sozinho()}},7000);painel()});
  p.on('connection',d=>{if(!meu())return;const l=vagaDe(s,d.peer);if(!l)return d.close();const x=vaga(l),n=String(d.metadata&&d.metadata.n).slice(0,20);if(d.label==='mv'){const c=x.c;if(c&&c.n===n)poeMv(x,c,d);else d.close();return}if(d.label!=='ev')return d.close();const c=x.c;
   // os dois chamaram ao mesmo tempo: vale a chamada de quem está na vaga de letra maior
   if(c&&!c.entra&&!x.a&&s.lado>l&&agoraP()-c.t0<4000)return d.close();if(x.a)caiu(x,1);novaC(x,{n,entra:true},d)});
  p.on('error',e=>{if(!meu())return;if(e.type==='unavailable-id'){s.peer=null;s.lado=VAGAS[(VAGAS.indexOf(s.lado)+1)%5];if(++s.nv<5)denovo(s,50);else{s.nv=0;s.lado='a';s.fase='cheia';painel();denovo(s,8000)}}
   else if(e.type==='peer-unavailable'){const m=/cs2dupla-\w+-[a-e]/.exec(e.message||''),l=m&&vagaDe(s,m[0]),x=l&&G[l];if(x&&x.c&&!x.c.entra&&!x.a){fechaC(x);x.erros=0;chegouR(l)}}else if(!abriu&&/^(network|server-error|socket-error|socket-closed)$/.test(e.type)){s.peer=null;const t=espera(s);semS(s);denovo(s,t)}});
  p.on('disconnected',()=>{if(!meu()||p.destroyed)return;clearTimeout(s.td);s.td=setTimeout(()=>{if(meu()&&p.disconnected&&!p.destroyed)p.reconnect()},espera(s));semS(s)})}
 // uma vaga respondeu, com gente ou vazia. Todas vazias: a sala é só minha por enquanto
 const chegouR=l=>{if(S.falta.delete(l)&&!S.falta.size)sozinho();painel()},sozinho=()=>{if(!AM().length){S.novo=false;paraC('sozinho')}painel()};
 // c: a ligação em pé ou tentando. ev: canal que garante a entrega, mv: canal das posições, em que uma atrasada não segura as outras
 function novaC(x,c,ev){const s=S;fechaC(x);x.c=c;c.t0=agoraP();c.ev=ev;const cai=()=>{if(S===s&&x.c===c)x.a?caiu(x):falhou(x)};ev.on('open',()=>{if(x.c===c)entrou(x,c)});ev.on('data',d=>leva1(x,c,d));ev.on('close',cai);ev.on('error',cai);c.tm=setTimeout(()=>{if(x.c===c&&!x.a)falhou(x)},15000);painel();return c}
 const poeMv=(x,c,d)=>{c.mv=d;d.on('data',v=>leva1(x,c,v))};
 function leva1(x,c,d){if(!S||x.c!==c||typeof d!=='string'||d.length>3e5)return;
  // mensagem grande chega em pedaços: +1 continua, +0 é o último
  if(d[0]==='+'){c.jt=(c.jt||'')+d.slice(2);if(c.jt.length>4e6){c.jt='';return}if(d[1]==='1'){if(x.a)x.a.ult=agoraP();return}d=c.jt;c.jt=''}let m;try{m=JSON.parse(d)}catch(e){return}try{recebe(x.a,m)}catch(e){console.error('sala',e)}}
 function chama(l,novo){const s=S,p=s.peer,x=vaga(l);if(!p||!p.open||x.a)return;const n=sorte(8),ev=p.connect(idV(s,l),{serialization:'raw',metadata:{n},label:'ev',reliable:true});if(!ev)return;if(novo)s.falta.add(l);novaC(x,{n},ev)}
 function fechaC(x){const c=x.c;if(!c)return;x.c=null;clearTimeout(c.tm);for(const d of[c.ev,c.mv])try{d&&d.close()}catch(e){}}
 const rechama=(x,s)=>{if(s.lado>x.l&&x.erros<4)setTimeout(()=>{if(S===s&&!x.a&&!x.c)chama(x.l)},1500)};
 // o outro estava lá e a ligação não subiu: a rede de um dos dois não deixa
 function falhou(x){const s=S;fechaC(x);x.erros++;s.falta.delete(x.l);painel();rechama(x,s)}
 function caiu(x,mudo){const s=S,a=x.a;fechaC(x);x.a=null;clearInterval(a.pg);if(a.oi){paraC('saiu',a.p);if(!mudo)aviso(`${a.nome} saiu da sala.`)}if(!mudo&&!a.tchau)rechama(x,s);painel();pede()}
 function sai(mudo){const s=S;if(!s)return;envia({q:'tchau'});const p=s.peer,X=Object.values(G);for(const x of X){if(x.a)clearInterval(x.a.pg);if(x.c)clearTimeout(x.c.tm)}S=R=null;G={};H=[];clearTimeout(s.td);if(p)setTimeout(()=>p.destroy(),200);$('amg').hidden=true;VI=vidaN();try{sessionStorage.removeItem('sala')}catch(e){}if(/^#sala=/.test(location.hash))history.replaceState(null,'',location.search);paraC('fim');if(!mudo)aviso('Você saiu da sala.');painel();pede()}
 // t: já em texto. Sem o canal das posições, elas vão pelo outro
 function poe1(x,t,ch){const c=x.c;if(!c||!x.a)return;const d=ch==='mv'&&c.mv&&c.mv.open?c.mv:c.ev;if(!d||!d.open||ch==='mv'&&d.dataChannel.bufferedAmount>4000)return;try{if(t.length<6e4)return d.send(t);for(let i=0;i<t.length;i+=6e4)d.send((i+6e4<t.length?'+1':'+0')+t.slice(i,i+6e4))}catch(e){}}
 const envia=(o,ch)=>{if(!S)return;const t=JSON.stringify(o);for(const l in G)poe1(G[l],t,ch)},para=(a,o)=>poe1(a.x,JSON.stringify(o));
 // ---------- ligados
 function entrou(x,c){clearTimeout(c.tm);const s=S;x.erros=0;if(!c.entra){const mv=s.peer&&s.peer.open&&s.peer.connect(idV(s,x.l),{serialization:'raw',metadata:{n:c.n},label:'mv',reliable:false});if(mv)poeMv(x,c,mv)}
  const a=x.a={x,l:x.l,cor:CORES[x.l],nome:'',st:'',mapa:'',pings:[],off:null,rtt:null,espera:[],L:[],fila:[],atr:60,D:120,e:{},ult:agoraP(),hp:100,cego:0,morto:null,fx:null,b:{p:[0,0,-9999],yaw:0,pit:0,ag:false,col:true,t:'T',k:'knife_default_t',sk:null,lv:null,sem:0,tr:[0,0,0,0],ac:[],nt0:0}};a.b.am=a;a.p={id:x.l,cor:a.cor,get nome(){return a.nome}};ANB.set(a.b,a.e);estS='';
  para(a,{q:'oi',v:VER,nome:NOME,mapa:MAPA,hp:VI.hp,...veste()});const pg=()=>para(a,{q:'p',a:agoraP()});for(let i=0;i<5;i++)setTimeout(()=>x.a===a&&pg(),i*60);a.n=0;a.pg=setInterval(()=>{const t=agoraP();if(t-a.ult>12000)return caiu(x);if(++a.n%4===0)pg();estado();if(a.n%2===0){const j=JSON.stringify(veste());if(a.eu&&a.eu!==j)para(a,{q:'eu',...veste()});a.eu=j}},500);
  setTimeout(()=>{if(x.a===a)for(const h of vale())para(a,fora(h))},500);chegouR(x.l)}
 const veste=()=>{const c=TN?EU.copia():{k:EU.cfg.p,lv:EU.cfg.lv.length?EU.cfg.lv:null,t:EU.cfg.lado,sk:null,sem:0};return{t:c.t,k:c.k,sk:c.sk,lv:c.lv,sem:c.sem}},
  // onde a pessoa está quando não está jogando
  estado=()=>{if(!AM().length)return;const e=[!W||!$('carga').hidden?'carrega':vista!=='3d'?'mapa':document.hidden?'fora':par||GX?'assiste':P3.voa?'voa':'',MAPA].join();if(e!==estS){estS=e;envia({q:'st',s:e.split(',')[0],m:MAPA})}};document.addEventListener('visibilitychange',()=>estado());
 const DIZ={carrega:'carregando o mapa',mapa:'no mapa 2D',fora:'em outra janela',assiste:'assistindo um lineup',voa:'voando'},ARMAS=()=>EU.nomes,trinca=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(fin)?v:null,vesteA=(a,m)=>{const b=a.b;b.t=m.t==='CT'?'CT':'T';b.lv=trinca(m.lv,4)},nomeN=v=>String(v||'').trim().slice(0,20);
 // dois amigos com o mesmo nome, ou sem nome: ganham o número da vaga
 const batiza=(a,v)=>{const n=nomeN(v)||'Amigo';a.nome=n==='Amigo'&&AM().length>1||AM().some(o=>o!==a&&o.nome===n)?`${n} ${VAGAS.indexOf(a.l)+1}`:n};
 // ação que chegou, conferida: nada que vem de fora entra sem passar aqui
 function acaoOk(x){if(!Array.isArray(x)||!fin(x[0]))return null;const[t,q,a,b,c,d,e]=x;if(q==='k')return ARMAS().has(a)?[t,q,a,trinca(b,3),c?1:0]:null;if(q==='t')return fin(a)&&fin(b)?[t,q,a,b]:null;if(q==='r'){if(!/^\w{1,20}$/.test(a)||!(b>0&&b<20))return null;if(!c)return[t,q,a,b,0,0,0];return trinca(c,2)&&c[0]>=0&&c[1]-c[0]>.05&&c[1]<20&&d>0&&d<10&&e>=0&&e<60?[t,q,a,b,c,d,e]:null}if(q==='g')return/^\w{1,20}$/.test(a)?[t,q,a]:null;return q==='c'||q==='p'?[t,q]:q==='s'||q==='q'?[t,q,a?1:0]:null}
 function recebe(a,m){if(!a||!m)return;a.ult=agoraP();if(Array.isArray(m)){if(a.off==null||m.length!==11||!m.every(fin)||Math.abs(m[1])+Math.abs(m[2])+Math.abs(m[3])>6e4)return;m[0]-=a.off;const at=a.ult-m[0],L=a.L;a.atr=Math.max(at,a.atr-(a.atr-at)*.01);let i=L.length;while(i&&L[i-1][0]>m[0])i--;L.splice(i,0,m);if(L.length>64)L.shift();EQP.quadroDe(a.l,m,a.b.t);return}
  const q=m.q;if(q==='p')return para(a,{q:'o',a:m.a,b:agoraP()});
  if(q==='o'){if(!fin(m.a)||!fin(m.b))return;const r=a.ult-m.a;if(!(r>=0&&r<1e4))return;a.pings.push([r,m.b-m.a-r/2]);if(a.pings.length>12)a.pings.shift();const p=a.pings.reduce((x,y)=>y[0]<x[0]?y:x);a.off=p[1];a.rtt=a.pings.slice(-3).reduce((x,y)=>Math.min(x,y[0]),1e9);if(a.oi)solta1(a);painel();return}
  if(q==='oi'){if(m.v!==VER){aviso('O site mudou desde que um de vocês abriu. Todos precisam recarregar a página.');if(m.v>VER)sai(1);else{a.tchau=true;caiu(a.x,1)}return}batiza(a,m.nome);a.mapa=m.mapa;a.hp=fin(m.hp)?m.hp:100;vesteA(a,m);const k=acaoOk([agoraP()/1000-9,'k',m.k,m.sk,m.sem]);if(k){a.b.ac=[k];if(G3&&G3.arma)G3.arma(k[2])}aviso(`${a.nome} entrou na sala.`);
   // quem chega vai para o mapa de quem já estava
   const seg=S.novo||S.lado>a.l;S.novo=false;if(seg&&m.mapa!==MAPA)segue(m.mapa,a);a.oi=true;paraC('entrou',a.p);solta1(a);painel();return}
  if(!a.oi)return;
  if(q==='eu'){vesteA(a,m);const k=[...a.b.ac].reverse().find(x=>x[1]==='k');if(k&&k[2]===m.k)k[3]=trinca(m.sk,3);return}
  if(q==='nome'){batiza(a,m.nome);painel();return}if(q==='st'){a.st=Object.hasOwn(DIZ,m.s)?m.s:'';a.mapa=m.m;painel();return}if(q==='mapa')return segue(m.m,a);if(q==='tchau'){a.tchau=true;return caiu(a.x)}if(q==='x'){H=[];if(TN&&!par&&!GX)apagaG(a.nome);return}
  if(a.off==null){if(a.espera.length<400)a.espera.push(m);return}
  if(q==='c'){const c=Object.hasOwn(canais,m.c)&&canais[m.c];if(c&&c.recebe)c.recebe(m.m,a.p);return}
  if(q==='ac'&&Array.isArray(m.l)){for(const x of m.l.slice(0,64)){const y=acaoOk(x);if(y){y[0]-=a.off/1000;a.fila.push(y);if(y[1]==='k'&&G3&&G3.arma)G3.arma(y[2])}}if(a.fila.length>400)a.fila.splice(0,a.fila.length-400);return}
  if(q==='g')return chegou(a,m);if(q==='t')return baleado(a,m);if(q==='d')return feriu(a,m)}
 const solta1=a=>{if(a.off!=null&&a.espera.length)for(const z of a.espera.splice(0))recebe(a,z)};
 // ---------- mapa: todos ficam sempre no mesmo. Quem estava no 3D volta para o 3D
 function segue(m,a){if(!Object.hasOwn(LUG,m)||m===MAPA)return;aviso(`${a.nome} está na ${nomeM(m)}. Abrindo o mesmo mapa.`);const era=vista;seguindo=true;const f=carrega(m);seguindo=false;f.then(()=>{if(S&&MAPA===m&&W&&(era==='3d'||S.quer3)&&vista!=='3d')poeVista('3d')})}
 // ---------- granadas
 const vale=()=>{const t=agoraP();return H=H.filter(h=>h.m===MAPA&&t-h.ts<45000)},fora=h=>({q:'g',id:h.id,ts:h.ts,k:h.k,ct:h.ct,sem:h.sem,p:h.p,y:h.y,arg:h.arg,pts:h.arg?null:h.pts.flat(),m:h.m,d:h.dono});
 // uma granada minha saiu. ts: quando, no meu relógio. O que vai é a conta do arremesso, sem arredondar; granada assistida e repetida não tem conta e vai o caminho
 function joguei(u){if(!S)return;u.ts=t3-TN.ac*TICK;u.sem=crypto.getRandomValues(new Uint32Array(1))[0];if(!u.argx)u.pts=u.pts.map(p=>p.map(v=>+v.toFixed(3)));const h={id:sorte(10),ts:u.ts,k:u.k,ct:ladoS(u.pe)==='CT',sem:u.sem,p:[...u.pe],y:[u.yaw,u.pit],arg:u.argx||null,pts:u.pts,m:MAPA,dono:S.lado};u.gid=h.id;H.push(h);envia(fora(h));EQP.jogada(h)}
 function chegou(a,m){if(m.m!==MAPA||typeof m.id!=='string'||H.some(h=>h.id===m.id)||!Object.hasOwn(TP,m.k)||!fin(m.ts)||!Number.isInteger(m.sem)||!trinca(m.p,3)||!trinca(m.y,2))return;const arg=trinca(m.arg,9);let pts=null;if(!arg){const L=m.pts;if(!Array.isArray(L)||L.length<6||L.length>9000||L.length%3||!L.every(fin))return;pts=[];for(let i=0;i<L.length;i+=3)pts.push(L.slice(i,i+3))}
  const h={id:m.id.slice(0,20),ts:m.ts-a.off,k:m.k,ct:!!m.ct,sem:m.sem>>>0,p:m.p,y:m.y,arg,pts,m:MAPA,dele:true,dono:/^[a-e]$/.test(m.d)?m.d:a.l};H.push(h);if(H.length>150)H.shift();poe(h);EQP.jogada(h)}
 const voa=h=>{if(!h.pts&&W){const n=W.arremessa(...h.arg.slice(0,6),TP[h.k],...h.arg.slice(6));h.pts=sai3(n)}return h.pts};
 // põe no mapa uma granada da lista, no ponto do voo em que ela já está
 function poe(h){const T=TN;if(!T||!W||par||GX||R3){suja=true;return}if(!voa(h)||h.pts.length<2)return;const t=agoraP(),cai=h.ts+(h.pts.length-1)*TICK;if(t-cai>{smoke:22000,fire:7500,inc:6000,he:1000,flash:1000}[h.k])return;
  T.vs.push({r:null,bon:true,am:true,gid:h.id,dono:h.dono,pts:h.pts,k:h.k,t:T.t+T.ac-(t-h.ts)/TICK,ts:h.ts,sem:h.sem,yaw:h.y[0],pit:h.y[1],pe:h.p,ct:h.ct});if(h.dele&&t-h.ts<600)EU.voo(h.pts,h.k)}
 const sai3=n=>{const c=new Float32Array(W.memory.buffer,W.sai(),n*3),P=[];for(let i=0;i<n;i++)P.push([c[i*3],c[i*3+1],c[i*3+2]]);return P};
 // caiu a de um amigo: o mesmo que julga, sem mexer no painel de quem está treinando
 function pousa(u){const T=TN,q=u.pts.at(-1),h=horaP(u);T.vs=T.vs.filter(v=>v!==u);let E=null;if(u.k==='smoke'){E={pts:[q],k:u.k,t:T.t,ts:h,u,ct:u.ct,cor:CSM[u.ct?'CT':'T'].map(v=>v/255)};fumaca(E);T.sms.push(E)}else if(u.k==='he'){T.hs=T.hs.filter(z=>T.t-z[3]<1500);T.hs.push([...q,T.t])}
  const s0=eu,novo=agoraP()-h<1500;estoura(u.k,q,h,novo&&olhos1(),u.pts,E?[E.fu]:T.sms.filter(e=>idS(T,e)<21&&abS(T,e)>.25).map(e=>e.fu),u.sem);const s=s0!==eu?eu.s:0;levei(u,q,h,s);if(novo)EU.efeito(u.k,q,s)}
 // a cada quadro: a idade de cada granada vem do relógio, não dos passos, porque os passos param com a janela escondida ou assistindo um lineup
 function acerta(T,q){if(!S)return;if(suja||TV!==T){suja=false;TV=T;T.vs=T.vs.filter(v=>v.ts==null);T.sms=T.sms.filter(v=>v.ts==null);EF=EF.filter(e=>!e.sala);for(const h of vale())poe(h)}for(const L of[T.vs,T.sms])for(const e of L)if(e.ts!=null){const t=T.t+T.ac-(q-e.ts)/TICK,d=t-e.t;if(Math.abs(d)<1)continue;e.t=t;if(e.some!=null)e.some+=d}if(T.vs.length>1)T.vs.sort((a,b)=>(a.t+a.pts.length)-(b.t+b.pts.length));if(T.sms.length>1&&T.sms.every(e=>e.ts!=null))T.sms.sort((a,b)=>a.ts-b.ts)}
 // ---------- a minha vida. Quem leva é quem faz a conta das granadas, com o lugar e a mira que tinha na hora, e conta para os outros; tiro e faca, quem dá é quem acerta, como no jogo
 // de: a vaga de quem fez. Sem amigo na sala não existe vida, como no treino sozinho
 const vidaN=()=>({hp:100,ult:0,morto:0,feitas:new Set});let VI=vidaN(),LEVA=(()=>{try{return localStorage.getItem('levadano')!=='0'}catch(e){return true}})();
 const olhos1=()=>VI.morto?null:{p:olho(),yaw:P3.yaw,pit:P3.pit},emJogo=()=>LEVA&&!!TN&&vista==='3d'&&!par&&!GX&&!R3&&!P3.voa&&!VI.morto&&AM().length>0;
 // a granada u estourou em q; s: quanto ela me cegou
 function levei(u,q,h,s){if(!S)return;const e=EF.at(-1),de=u.dono||(u.ev?'':S.lado);if(e&&e.t0===h&&FO(u.k))e.dono=de;if(agoraP()-h>1500||u.gid&&VI.feitas.has(u.gid))return;if(u.gid)VI.feitas.add(u.gid);
  if(u.k==='flash'&&!VI.morto&&!P3.voa){const D=Math.hypot(...q.map((v,i)=>v-P3.p[i]));if(s>=.05||D<1500)envia({q:'d',k:'flash',s:+s.toFixed(2),de})}else if(u.k==='he'&&emJogo())machuca(danoHE(q,P3.p,TN.ag>.5?54:72,true),{k:'he',de,o:q})}
 function machuca(n,i){n=Math.floor(n);if(!(n>0)||!emJogo())return;VI.hp=Math.max(0,VI.hp-n);VI.ult=agoraP();VI.dor=VI.ult;envia({q:'d',n,hp:VI.hp,...i});EU.dor(i.ca,!VI.hp);if(!VI.hp){VI.morto=VI.ult;VI.quem=i;TN.bt=TN.bm=0;TN.solta=-99;EU.solta(1);EU.solta(2)}pede()}
 // tiro ou faca de um amigo em mim. w: arma, fd: direção, fp: onde bateu
 function baleado(a,m){const fd=trinca(m.fd,3),fp=trinca(m.fp,3);if(!fin(m.n)||!ARMAS().has(m.w)&&m.w!=='knife')return;machuca(Math.min(500,m.n),{k:'tiro',de:a.l,w:m.w,ca:m.ca?1:0,...(fd&&fp?{fd,fp}:{})})}
 const CAUSA=i=>i.k==='he'?'HE':i.k==='fire'?'fogo':i.w==='knife'?'faca':NAR[i.w]||'tiro';
 // um amigo levou: aparece em cima dele e, se foi minha granada, no painel da jogada
 function feriu(a,m){const t=agoraP(),meu=m.de===S.lado,k=m.k;if(k==='viv'){a.hp=100;a.morto=null;return}
  if(k==='flash'){if(!fin(m.s)||m.s<0||m.s>6)return;const s=m.s;a.cego=s>=.05?Math.max(a.cego,t+s*1000):a.cego;if(meu){a.fx=s<.05?{t,x:'não ficou sem ver',c:'di'}:null;conta(a,'flash',s)}pede();return}
  if(!fin(m.n)||!fin(m.hp))return;a.hp=Math.max(0,Math.min(100,m.hp));a.fx={t,x:a.fx&&a.fx.n&&t-a.fx.t<1500?`-${a.fx.n+m.n}`:`-${m.n}`,n:(a.fx&&a.fx.n&&t-a.fx.t<1500?a.fx.n:0)+m.n,c:'ok'};if(meu&&k!=='tiro')conta(a,k==='he'?'he':'fire',m.n);
  if(!a.hp){a.morto={t,r:{k:k==='he'?'he':k==='tiro'?'tiro':'fire',q:trinca(m.o,3),w:m.w,ca:!!m.ca,fd:trinca(m.fd,3),fp:trinca(m.fp,3)}};a.cego=0;const d=meu?'Você':m.de===a.l||!m.de?'':nomeL(m.de);aviso(d?`${d} matou ${a.nome} com ${CAUSA(m)}.`:`${a.nome} morreu com ${CAUSA(m)}.`)}pede()}
 // linha no painel da última granada. T.am: [quem, o quê, quanto, quando]
 function conta(a,k,v){const T=TN;if(!T)return;const L=T.am||(T.am=[]),z=L.find(z=>z.a===a.l&&z.k===k);if(z){z.v=k==='flash'?Math.max(z.v,v):z.v+v;z.q=agoraP()}else L.push({a:a.l,k,v,q:agoraP()});painelR()}
 const linhasR=T=>(T.am||[]).map(z=>`<li><b>${E(nomeL(z.a)||'Amigo')}</b> <span class="${z.k==='flash'?z.v>=2.5?'ok':z.v>=1.2?'me':'di':'ok'}">${z.k==='flash'?z.v<.05?'não ficou sem ver':`ficou ${num(z.v)} s sem ver`:`perdeu ${Math.min(100,z.v)} de vida${z.k==='fire'?' no fogo':''}`}</span></li>`).join(''),limpaL=T=>{T.am=(T.am||[]).filter(z=>agoraP()-z.q<1200)};
 // a cada passo: o fogo em que estou pisando, a volta de quem morreu e a vida que se refaz 8 s depois do último golpe
 function vive(T){const t=agoraP();for(const e of EF)if(e.k==='fire'&&e.t0!=null){const u=(t-e.t0)/1000;if(e.ux==null){e.ux=2;while(golpeT(e.ux)<u-.25)e.ux++}while(golpeT(e.ux)<=u&&golpeT(e.ux)<e.d){const g=golpeT(e.ux);if(emJogo()&&e.N.some(c=>c.t<=g&&!(c.m<g)&&Math.hypot(c.p[0]-P3.p[0],c.p[1]-P3.p[1])<e.R&&P3.p[2]-c.p[2]<62&&c.p[2]-P3.p[2]<50))machuca(golpeD(e.ux),{k:'fire',de:e.dono||''});e.ux++}}
  if(VI.morto){tec3.clear();T.quer=false;T.v[0]=T.v[1]=0;if(t-VI.morto>=3000){VI=Object.assign(vidaN(),{feitas:VI.feitas});eu.s=0;envia({q:'d',k:'viv'})}}else if(VI.hp<100&&t-VI.ult>8000){VI.hp=100;envia({q:'d',k:'viv'})}if(VI.feitas.size>300)VI.feitas.clear()}
 // vida, tela vermelha e quem matou
 function telaV(q){const on=!!S&&AM().length>0&&!P3.voa,e=$('vid');e.hidden=!on;const d=VI.dor&&on?Math.max(0,1-(agoraP()-VI.dor)/450):0,m=on&&VI.morto,v=(m?1:d*(calmo()?.4:.8)).toFixed(2),r=$('dor');if(r.dataset.v!==v){r.dataset.v=v;r.style.opacity=v;r.hidden=v<=0}if(!on){$('mor').hidden=true;return false}
  const h=String(VI.hp);if($('vidn').textContent!==h){$('vidn').textContent=h;e.className=VI.hp<=30?'di':''}$('mor').hidden=!m;if(m){const i=VI.quem,n=i.de===S.lado?'Você se matou':i.de&&nomeL(i.de)?`${nomeL(i.de)} matou você`:'Você morreu',x=`${n} com ${CAUSA(i)}.`,y=`Volta em ${Math.max(1,Math.ceil((3000-(agoraP()-m))/1000))}`;if($('morx').textContent!==x)$('morx').textContent=x;if($('mors').textContent!==y)$('mors').textContent=y}return d>0||!!m}
 // ---------- o meu corpo, a cada passo do jogo
 function passo(T){if(!S)return;S.quer3=false;vive(T);const t=t3-T.ac*TICK,tem=AM().length>0;if(!R||R.T!==T){const c=EU.copia();R={T,ac:[[t/1000,'k',c.k,c.sk,c.sem]]};if(tem)envia({q:'ac',l:R.ac})}const n=R.ac.length;EU.anota(R,t/1000);if(R.ac.length>n){const l=R.ac.slice(n).filter(x=>x[1]!=='j');if(l.length&&tem)envia({q:'ac',l});R.ac=R.ac.slice(-1)}if(R.x.vs.size>40)R.x.vs=new Set(T.vs);
  if(++nPas%2)return;const r=v=>+v.toFixed(2),f=[+t.toFixed(1),...P3.p.map(r),r(P3.yaw),r(P3.pit),r(T.ag),P3.ch?0:1,Math.round(T.v[0]),Math.round(T.v[1]),P3.voa?1:0];if(tem)envia(f,'mv');EQP.quadroDe(S.lado,f,EU.cfg.lado)}
 // ---------- o corpo de cada amigo, um pouco atrasado para sempre ter um quadro na frente
 const podeVer=a=>a.L.length>1&&a.mapa===MAPA;
 function corpo1(a,q,dt,ate,AR){if(!podeVer(a)){a.q=0;return[]}const L=a.L,b=a.b,e=a.e;a.D+=(Math.max(60,Math.min(500,a.atr+40))-a.D)*Math.min(1,dt*2);const t=q-a.D;let i=L.length-1;while(i>0&&L[i][0]>t)i--;const x=L[i],y=L[Math.min(L.length-1,i+1)],perto=Math.hypot(y[1]-x[1],y[2]-x[2],y[3]-x[3])<120,f=y===x||!perto?0:Math.max(0,Math.min(1,(t-x[0])/(y[0]-x[0]||1))),mx=k=>x[k]+(y[k]-x[k])*f,velho=t-L.at(-1)[0]>250;
  b.p=[mx(1),mx(2),mx(3)];b.yaw=x[4]+difA(y[4],x[4])*f;b.pit=mx(5);const ag=mx(6),ar=!velho&&!!(x[7]&&(f<.5||y[7])||y[7]&&f>.5),v=velho?[0,0]:[mx(8),mx(9)],voa=!!x[10];b.ag=ag>.5;a.q=voa?0:q;
  const u=t/1000,feitas=[];while(a.fila.length&&a.fila[0][0]<=u){const z=a.fila.shift();b.ac.push(z);feitas.push(z)}
  // a lista não cresce para sempre: o que passou de 12 s vira a base
  while(b.ac.length>1&&b.ac[0][0]<u-12&&!(b.ac[0][1]==='p'&&!b.ac.some(z=>z[1]==='s'||z[1]==='k'))){const z=b.ac.shift();if(z[1]==='k'){b.k=z[2];b.sk=z[3];b.sem=z[4]}else if(z[1]==='q')b.sem=z[2];else if(z[1]==='t'||z[1]==='g')b.nt0++}
  const base={m:'boneco',p:b.p,yaw:b.yaw,rola:0,sz:b.ag?.75:1,lado:b.t,ag:b.ag,cor:COLR[b.t]||COLR.T,br:0,h:0,ap:false};
  // morto: cai pela mesma física dos bonecos e fica no chão até voltar
  if(a.morto&&agoraP()-a.morto.t<5000){for(const z of feitas)if(z[1]==='k')EU.fazB(b,z,b.p,e);const w=(agoraP()-a.morto.t)/1000,z=deitaB(b,a.morto.r,e,w,ate,AR,dt);return z?[{...base,...z}]:[]}e.qb=null;
  const s=acaoB(b,u),cg=Math.max(0,(a.cego-q)/1000),um={p:b.p,yaw:b.yaw,pit:b.pit,v,ag,ar:ar&&!voa,cego:cg,morto:-1,h:ar?()=>alturaB(b.p):null,fg:null,do:null,lado:b.t,lv:b.lv,k:s.k,sk:s.sk,sem:s.sem?'silencer':null,ac:s.ac,gl:s.gl,tr:s.tr,nt:s.nt,perto:s.perto,vazia:s.vazia};e.acB=s;e.u=u;const an=G3&&G3.anda?G3.anda(e,um,dt):null;if(an)e.um=um;e.anB=an;
  for(const z of feitas)if(u-z[0]<1||z[1]==='k')EU.fazB(b,z,b.p,e);if(!voa&&!velho)EU.passoB(b,e,b.p,Math.hypot(...v),um.ar,dt);e.arB=um.ar;
  return voa?[]:[{...base,an,br:cg>0?Math.min(.5,cg/2.4):0}]}
 const corpo=(q,dt)=>{const AR=[],L=AM(),ate=agoraP()+5;return L.length?L.flatMap(a=>corpo1(a,q,dt,ate,AR)).concat(AR):[]},vistos=()=>AM().filter(a=>a.q&&agoraP()-a.q<150&&!a.morto).map(a=>a.b);
 // o nome em cima da cabeça, também atrás de parede: é assim que você acha o amigo
 function placa(cam){const C=$('amg'),L=AM().filter(podeVer);C.hidden=!L.length;while(C.children.length<L.length)C.append(document.createElement('span'));while(C.children.length>L.length)C.lastChild.remove();const t=agoraP();
  L.forEach((a,i)=>{const e=C.children[i],b=a.b,P=naTela(cam,[b.p[0],b.p[1],b.p[2]+(a.morto?14:(b.ag?56:74)+9)]);if(!P||P[2]<20){e.hidden=true;return}e.hidden=false;const cg=(a.cego-t)/1000,fx=a.fx&&t-a.fx.t<1800?a.fx:null,h=`${E(a.nome)}${a.morto?' <i>morreu</i>':a.hp<100?` <i>${a.hp}</i>`:''}${a.st&&a.st!=='assiste'?` <i>${DIZ[a.st]}</i>`:a.st?' <i>assistindo</i>':''}${cg>0?` <b>sem ver ${num(cg)} s</b>`:fx?` <b class="${fx.c}">${fx.x}</b>`:''}`;if(e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h;e.style.color=a.cor}e.style.transform=`translate(${P[0].toFixed(1)}px,${P[1].toFixed(1)}px) translate(-50%,-100%)`})}
 // ponto do mapa na tela: [x, y, distância para a frente]; atrás de quem vê, a distância é negativa
 function naTela(cam,p){const a=cam.pit*rad,y=cam.yaw*rad,v=p.map((c,i)=>c-cam.p[i]),z=v[0]*Math.cos(a)*Math.cos(y)+v[1]*Math.cos(a)*Math.sin(y)-v[2]*Math.sin(a),w=c3.clientWidth,h=c3.clientHeight,es=h/2/Math.tan((cam.fov||73.74)/2*rad),d=Math.max(1e-3,Math.abs(z));return[(v[0]*Math.sin(y)-v[1]*Math.cos(y))/d*es+w/2,-(v[0]*Math.sin(a)*Math.cos(y)+v[1]*Math.sin(a)*Math.sin(y)+v[2]*Math.cos(a))/d*es+h/2,z]}
 // ---------- painel
 const copiaL=async()=>{const l=link();try{await navigator.clipboard.writeText(l);aviso('Link copiado. Mande para os seus amigos.')}catch(e){$('slk').focus();$('slk').select();aviso('Copie o link com Ctrl + C.')}};
 function painel(){const s=S,L=prontos(),X=Object.values(G),e=!s?'':s.fase!=='ok'&&!L.length?s.fase:L.length?'junto':X.some(x=>x.erros>1)?'rede':AM().length||X.some(x=>x.c&&x.c.entra)||s.falta.size?'ligando':'espera',ruim=L.length&&X.some(x=>!x.a&&x.erros>3);if(s)s.est=e;
  $('sl0').hidden=!!s;$('sl1').hidden=!s;if(s){$('slt').textContent={junto:L.length===4?'A sala está completa.':ruim?'A rede não deixou ligar você com uma das pessoas da sala.':'O link continua valendo: cabem 5 pessoas.',abrindo:'Abrindo a sala…',espera:s.dono?'Esperando alguém abrir o link.':'Ninguém na sala agora. A página do seu amigo precisa estar aberta.',ligando:'Ligando com quem está na sala…',cheia:'Esta sala já tem cinco pessoas. Se alguém sair, você entra sozinho.',semsinal:'Sem contato com o serviço que apresenta os PCs. Tentando de novo…',rede:'A rede de um de vocês não deixou ligar os PCs. Tente outra internet, como a do celular.'}[e]||'';
   $('slt').className=e==='rede'||e==='semsinal'||e==='cheia'||ruim?'di':e==='junto'?'ok':'';$('slk').value=link();$('slg').innerHTML=L.map(a=>`<li><i style="background:${a.cor}"></i><b>${E(a.nome)}</b><span>${a.st?DIZ[a.st]:a.off==null?'ligando':`${Math.round(a.rtt/2)} ms`}</span></li>`).join('');$('slg').hidden=!L.length;$('sld').checked=LEVA}
  const c=!s?'Jogar em grupo':L.length===1?L[0].nome:L.length?`${L.length+1} na sala`:{cheia:'Sala cheia',rede:'Sem ligação',semsinal:'Sem ligação',espera:'Esperando'}[e]||'Ligando';if($('sa0t').textContent!==c)$('sa0t').textContent=c;$('sa0').className=!s?'':L.length?'on':'es';paraC('mudou');tQ('sala')}
 const guardaN=()=>{const v=nomeN($('sln').value);if(v===NOME)return;NOME=v;gd('nome',v);envia({q:'nome',nome:v})},abreD=()=>{solta();$('sln').value=NOME;painel();$('sla').showModal()};
 $('sa0').onclick=abreD;$('sln').onchange=guardaN;$('slf').onsubmit=e=>{e.preventDefault();guardaN();aviso('Nome guardado.')};$('sld').onchange=()=>{LEVA=$('sld').checked;gd('levadano',LEVA?1:0);if(!LEVA){VI.hp=100;VI.morto=0;envia({q:'d',k:'viv'})}pede()};$('slc').onclick=()=>{guardaN();if(typeof RTCPeerConnection==='undefined')return aviso('Este navegador não consegue ligar os PCs.');abre(sorte(12),1);history.replaceState(null,'',`?mapa=${MAPA}#sala=${S.cod}`);copiaL();let q=false;try{q=!!QD.on}catch(e){}if(vista!=='3d'&&!q)poeVista('3d');painel()};$('slp').onclick=copiaL;$('slx').onclick=()=>sai();
 if(DEN||DEMO)$('sa0').hidden=true;addEventListener('pagehide',()=>{if(S){envia({q:'tchau'});const p=S.peer;S.peer=null;if(p)p.destroy()}});addEventListener('pageshow',e=>{if(e.persisted&&S)location.reload()});
 return{joguei,pousa,acerta,passo,corpo,placa,levei,telaV,naTela,voa,acaoOk,trinca,sorte,linhasR,limpaL,abreD,suja(){suja=true},mais:L=>{const V=vistos();return V.length?[...L,...V]:L},pontos:()=>AM().filter(podeVer).map(a=>[a.b.p,a.cor]),apaga(){if(!S)return;H=[];envia({q:'x'})},
  // tiro ou faca que acertou um amigo: ele é quem tira a vida
  fere:(b,n,ca,w,fd,fp)=>para(b.am,{q:'t',n,ca:ca?1:0,w,fd,fp}),
  // canal para outras partes do site: ver canais
  canal(n,o){canais[n]=o},canais,manda(n,m,l){const o={q:'c',c:n,m};if(!l)return envia(o);const x=G[l];if(x&&x.a)para(x.a,o)},gente:()=>prontos().map(a=>a.p),get eu(){return S?S.lado:''},get cor(){return S?CORES[S.lado]:''},corDe:l=>CORES[l]||'#fff',nomeDe:l=>S&&l===S.lado?'Você':nomeL(l),
  // hora no meu relógio de um instante contado por p
  hora:(t,p)=>{const x=G[p.id];return x&&x.a&&x.a.off!=null?t-x.a.off:t},rtt:()=>Math.max(0,...AM().map(a=>a.rtt||0)),
  mapa(m){H=[];R=null;VI=vidaN();for(const a of AM()){a.q=0;a.L=[]}if(S){if(!seguindo)envia({q:'mapa',m});paraC('mapa',m,seguindo||S.novo)}},entra(h){const m=/^#sala=([a-z2-9]{12})$/.exec(h);if(!m||DEN||S)return;abre(m[1]);S.quer3=!/[?&]ver=mapa/.test(location.search);if(!NOME)abreD()},get sufixo(){return S?`#sala=${S.cod}`:''},get on(){return!!S},get A(){return AM()[0]||null},get amigos(){return AM()},get S(){return S},get H(){return H},get vida(){return VI},get dono(){return!!S&&!!S.dono},get morto(){return VI.morto},
  // quanto a câmera desceu: quem morre vai ao chão em 0,4 s
  queda(q){if(!VI.morto)return 0;const u=Math.min(1,(agoraP()-VI.morto)/400);return(TN&&TN.ag>.5?32:50)*u*u}}})();
