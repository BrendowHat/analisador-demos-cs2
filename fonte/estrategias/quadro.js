// O mapa 2D como base: selecionar, desenhar, pôr granada e texto, e daqui ir achar lineup. Vale quando o passo dos Lineups é 0.
// O que se põe no mapa fica numa estratégia, em passos; cada passo guarda onde os jogadores começam, o caminho deles, granadas, setas e textos.
// Os passos seguem o relógio do round: plano() diz quando cada um sai, chega e solta cada granada. Um plano B é outra sequência que sai de um passo.
// Tudo em coordenadas do CS2, no localStorage 'estrategias' ({mapa:[estratégia]}). As granadas salvas vêm de 'salvas' e 'listas'.
// Desenha no mesmo canvas dos Lineups, por cima do mapa e dos bonecos. As ferramentas e o painel vivem em shadow roots, para os nomes e o estilo não baterem com os da página.
const rb=QB.shadowRoot,rs=QS.shadowRoot,$=i=>rb.getElementById(i)||rs.getElementById(i),ativo=()=>rb.activeElement||rs.activeElement,cv=document.getElementById('c2'),x=cv.getContext('2d'),M=(...p)=>M2(...p).map(Math.round),E=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),pl=(n,a,b)=>`${n} ${n===1?a:b}`;
const le=(k,v)=>{try{return JSON.parse(localStorage.getItem(k))||v}catch(e){return v}},poe=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}},copia=o=>JSON.parse(JSON.stringify(o));
const ic=(q,al,cor)=>`<svg class="ig" aria-hidden="true" width="${Math.round(ICONES[q][0]*al/32)}" height="${al}" viewBox="0 0 ${ICONES[q][0]} 32"${cor?` style="color:${cor}"`:''}><path d="${ICONES[q][1]}"/></svg>`;
const K={smoke:'Smoke',flash:'Bang',fire:'Molotov',he:'HE'},IG={smoke:'smokegrenade',flash:'flashbang',fire:'molotov',he:'hegrenade'},KC={smoke:'#fff',flash:'#ffe25a',fire:'#ff7a3a',he:'#96e646'},RAIO={smoke:144,fire:120,flash:0,he:0};
// as cinco cores de companheiro do CS2 no seu time; o adversário inteiro com a cor do lado
const COR5=['#f2e14a','#b77cf0','#3fc48a','#6db7ff','#ff9a3d'],LADO={T:['TR','#f0562a'],C:['CT','#2a7fe0']},J5=[1,2,3,4,5],CORA='#69e573';
const MAXP=30,MAXI=60,MAXR=8,ROUND=115;
let EST=[],e=null,pi=0,fer='mover',gk='smoke',sel=null,feito=[],refeito=[],aba='minhas',lista='',play=null,mapaA='',S=[],rm='',PL=null;

// ---------- o que entra de fora (link, navegador, amigo) passa por aqui; o que não presta é jogado fora
const N=v=>{v=Math.round(+v);if(!Number.isFinite(v)||Math.abs(v)>2e4)throw 0;return v},P2=q=>[N(q[0]),N(q[1])],P3=q=>[N(q[0]),N(q[1]),q[2]?1:0],T=(s,n)=>String(s??'').slice(0,n),lin=L=>L.slice(0,400).map(P2),L=(v,n)=>Array.isArray(v)?v.slice(0,n):[];
// o começo é a hora: em ordem de nome, o mais novo fica por cima
const novoId=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,8);
// cada coisa tem um nome só dela, para dois mexerem ao mesmo tempo. As estratégias antigas não tinham: ganham um pelo lugar na lista
const nomeia=()=>{const v=new Set;return(id,i)=>{let n=/^\w{1,24}$/.test(id||'')?id:'x'+String(i).padStart(3,'0');while(v.has(n))n=n.slice(0,20)+'_'+v.size;v.add(n);return n}};
const seg=(v,m)=>{v=Math.round(+v*10)/10;return Number.isFinite(v)?Math.max(0,Math.min(m,v)):0};
// ritmo: a velocidade de cada arma no CS2, em unidades por segundo; com Shift, 52% da do rifle
const RIT={f:['Faca na mão',()=>250],r:['Rifle na mão',l=>l==='C'?225:215],a:['AWP na mão',()=>200],d:['Devagar, no Shift',l=>(l==='C'?225:215)*.52]},DURA={smoke:22,fire:7,flash:.6,he:.6},MIRA=1;
// tempo de voo: o do lineup, quando a granada veio de um; senão, pela distância, com a média das granadas mais usadas
const VL=new Map;function vooL(l){if(!l)return 0;let v=VL.get(l);if(v==null){try{v=JSON.parse(new TextDecoder().decode(de64(l))).r[8]}catch(x){v=0}v=seg(v,20);if(VL.size>3000)VL.clear();VL.set(l,v)}return v}
const voo=g=>{if(g.s)return g.s;if(g.k==='flash'||g.k==='he')return 1.6;const d=g.de?Math.hypot(g.q[0]-g.de[0],g.q[1]-g.de[1]):1000;return g.k==='fire'?Math.min(2,.6+d/1000):Math.max(2.5,Math.min(8,2.5+d/500))};
// ---------- planos: passo com r vazio é do plano A; os outros são de um plano que sai do passo e.r[r].de
// o que ficou solto (o passo de onde saía foi apagado) sai do último passo do plano A; plano sem passo não existe
function arvore(p,r){const id=new Map(p.map(q=>[q.id,q])),ult=p.filter(q=>!q.r).at(-1);for(const k in r)if(!p.some(q=>q.r===k))delete r[k];for(let i=p.length-1;i>=0;i--)if(p[i].r&&!r[p[i].r])p.splice(i,1);
 for(const k in r){let v=k,n=0;while(v&&n++<=MAXR){const d=id.get(r[v]?.de);if(!d||d.r&&!r[d.r]){v=null;break}v=d.r}if((v==null||n>MAXR)&&ult)r[k].de=ult.id}}
const ramo=k=>e.p.filter(q=>q.r===k),rota=(k=rm,n=0)=>{const R=k&&e.r[k];if(!R||n>MAXR)return ramo('');const A=rota(e.p.find(q=>q.id===R.de)?.r||'',n+1),i=A.findIndex(q=>q.id===R.de);return[...A.slice(0,i+1),...ramo(k)]},antes=p=>{const A=rota(p.r);return A[A.indexOf(p)-1]},
 // este passo e todos os que vêm dele, em qualquer plano
 daqui4=p=>e.p.filter(q=>rota(q.r).slice(0,rota(q.r).indexOf(q)+1).includes(p)),
 refaz=()=>{if(!e)return;if(rm&&!e.r[rm])rm='';S=rota();PL=null;pi=Math.max(0,Math.min(pi,S.length-1))},
 // abre um passo pelo nome, no plano que está aberto se ele passa por lá
 vaiId=id=>{const p=e.p.find(q=>q.id===id);if(!p)return false;if(!S.includes(p)){rm=p.r;S=rota();PL=null}pi=S.indexOf(p);return true},letra=k=>String.fromCharCode(65+(k?Object.keys(e.r).sort().indexOf(k)+1:0)),nomeR=k=>`Plano ${letra(k)}`;
function limpa(o){try{const n={},ip=nomeia(),p=L(o.p,MAXP).map((q,i)=>{const j={},a=nomeia(),b=nomeia(),c=nomeia();for(const s of'TC')for(const i of J5){const v=q.j&&q.j[s+i];if(v)j[s+i]={q:P3(v.q),c:lin(L(v.c,400)),...(seg(v.e,60)?{e:seg(v.e,60)}:{}),...(RIT[v.v]&&v.v!=='f'?{v:v.v}:{})}}
 return{id:ip(q.id,i),o:Number.isFinite(q.o)?q.o:i,r:/^\w{1,24}$/.test(q.r||'')?q.r:'',h:q.h==null?null:seg(q.h,ROUND),nota:T(q.nota,600),j,g:L(q.g,MAXI).filter(g=>K[g.k]).map((g,i)=>({id:a(g.id,i),k:g.k,q:P3(g.q),de:g.de?P3(g.de):null,nome:T(g.nome,90),l:/^[\w-]{1,3000}$/.test(g.l||'')?g.l:'',ja:g.ja?1:0,j:/^[TC][1-5]$/.test(g.j||'')?g.j:'',t:g.t==null?null:seg(g.t,ROUND),s:g.s?seg(g.s,20):vooL(g.l)})),d:L(q.d,MAXI).map((d,i)=>({id:b(d.id,i),n:d.n?1:0,c:lin(d.c)})).filter(d=>d.c.length>1),t:L(q.t,MAXI).map((t,i)=>({id:c(t.id,i),q:P3(t.q),s:T(t.s,80)}))}});
 if(!p.length)return null;const r={};for(const k of Object.keys(o.r||{}).slice(0,MAXR))if(/^\w{1,24}$/.test(k)&&o.r[k])r[k]={n:T(o.r[k].n,60),de:T(o.r[k].de,24)};arvore(p,r);if(!p.some(q=>!q.r))return null;
 for(const s of'TC')for(const i of J5){const v=T(o.nomes&&o.nomes[s+i],16).trim();if(v)n[s+i]=v}
 return{id:/^\w{1,24}$/.test(o.id||'')?o.id:novoId(),nome:T(o.nome,60)||'Estratégia',lado:o.lado==='C'?'C':'T',nomes:n,r,p}}catch(x){return null}}
const leEst=()=>L(le('estrategias',{})[MAPA],500).map(limpa).filter(Boolean);
// outra aba pode ter gravado: lê de novo e troca só esta
function grava(f){const t=le('estrategias',{}),A=L(t[MAPA],500);t[MAPA]=f(A);const ok=poe('estrategias',t);if(ok)EST=leEst();else aviso('Não consegui salvar: a memória deste navegador está cheia.');return ok}

// ---------- o documento em pedaços: {pedaço: texto}. É o que vai para o amigo, o que o desfazer guarda e o que decide quem mexeu por último
const G=g=>({k:g.k,q:g.q,de:g.de,nome:g.nome,l:g.l,ja:g.ja,...(g.j?{j:g.j}:{}),...(g.t!=null?{t:g.t}:{}),...(g.s?{s:g.s}:{})}),PED=/^(?:nome|lado|n\.[TC][1-5]|r\.\w{1,24}|p\.\w{1,24}\.(?:o|r|h|nota|j\.[TC][1-5]|[gdt]\.\w{1,24}))$/;
function chato(e){const F={},S=JSON.stringify;F.nome=S(e.nome);F.lado=S(e.lado);for(const k in e.nomes)F['n.'+k]=S(e.nomes[k]);for(const k in e.r)F['r.'+k]=S(e.r[k]);for(const p of e.p){const a=`p.${p.id}.`;F[a+'o']=S(p.o);if(p.r)F[a+'r']=S(p.r);if(p.h!=null)F[a+'h']=S(p.h);if(p.nota)F[a+'nota']=S(p.nota);for(const k in p.j)F[a+'j.'+k]=S({q:p.j[k].q,c:p.j[k].c,...(p.j[k].e?{e:p.j[k].e}:{}),...(p.j[k].v?{v:p.j[k].v}:{})});for(const g of p.g)F[a+'g.'+g.id]=S(G(g));for(const d of p.d)F[a+'d.'+d.id]=S({n:d.n,c:d.c});for(const t of p.t)F[a+'t.'+t.id]=S({q:t.q,s:t.s})}return F}
function monta(F,id){try{const e={id,nome:'',lado:'T',nomes:{},r:{},p:[]},Q=new Map;for(const k in F){if(!PED.test(k))continue;const v=JSON.parse(F[k]),[a,b,c,d]=k.split('.');if(a==='n')e.nomes[b]=v;else if(a==='r')e.r[b]=v;else if(a!=='p')e[a]=v;else{let p=Q.get(b);if(!p)Q.set(b,p={id:b,o:null,r:'',h:null,nota:'',j:{},g:[],d:[],t:[]});if(c==='o'||c==='nota'||c==='r'||c==='h')p[c]=v;else if(c==='j')p.j[d]=v;else p[c].push({...v,id:d})}}
 const ord=(a,b)=>a.id<b.id?-1:1;for(const p of Q.values())for(const q of'gdt')p[q].sort(ord);e.p=[...Q.values()].filter(p=>p.o!=null).sort((a,b)=>a.o-b.o||ord(a,b));
 // os dois apagaram passos ao mesmo tempo e não sobrou nenhum
 if(!e.p.some(p=>!p.r)){e.r={};e.p=[{id:'x000',o:0,nota:'',j:{},g:[],d:[],t:[]}]}return limpa(e)}catch(x){return null}}
// D: a estratégia aberta. F os pedaços, V quem mexeu por último em cada um [vez, lado], sid o nome dela neste navegador (null: ainda não guardada), s a vez em que foi aberta na sala
// C: a que está na sala. É a mesma D quando você está nela
let D=null,C=null,rel=0,U=null;
const euL=()=>SALA.eu||'a',ganha=(a,b)=>!b||a[0]>b[0]||a[0]===b[0]&&a[1]<b[1];
function guarda(d=D){if(!d||!d.sid)return;const q=d===D?e:monta(d.F,d.id);if(!q)return;const o={...copia(q),id:d.sid};grava(A=>{const i=A.findIndex(q=>q.id===d.sid);if(i<0)A.unshift(o);else A[i]=o;return A})}
let gT=0,gD=null;const guardaJa=()=>{clearTimeout(gT);gT=0;const d=gD;gD=null;if(d)guarda(d)},guardaLogo=d=>{if(gD&&gD!==d)guardaJa();gD=d;if(!gT)gT=setTimeout(guardaJa,400)};addEventListener('pagehide',guardaJa);
// leva para F o que mudou em e, conta para o amigo e anota o antes, se há alguém anotando
function sobe(){if(!D||!e)return;const n=chato(e),F=D.F,o={};let tem=false;for(const k in n)if(n[k]!==F[k]){o[k]=n[k];tem=true}for(const k in F)if(!(k in n)){o[k]=null;tem=true}if(!tem)return;if(U)for(const k in o)if(!(k in U))U[k]=F[k]??null;D.F=n;rel++;for(const k in o)D.V[k]=[rel,euL()];if(C===D)manda({t:'ops',id:D.id,c:rel,o});guardaLogo(D)}
const P=()=>S[pi],igual=(a,b)=>a[0]===b[0]&&a[1]===b[1]&&a[2]===b[2],fim=j=>j.c.length?[...j.c[j.c.length-1],j.q[2]]:j.q;
// põe um documento novo no lugar do aberto, sem sair do passo
function troca(q){const id=P()&&P().id;e=q;refaz();vaiId(id);if(!alvo())sel=null;if(play)segue()}

// ---------- mudar: anota o antes para desfazer. Se o fim do caminho de alguém muda, o começo dele no passo seguinte vai junto
function encadeia(a){for(const v of e.p){const u=antes(v);if(!u)continue;const w=a.p.find(p=>p.id===u.id),y1=a.p.find(p=>p.id===v.id);if(w&&y1)for(const k in u.j){const x=w.j[k],y=y1.j[k],z=v.j[k];if(x&&y&&z&&igual(fim(x),y.q)&&igual(y.q,z.q)&&!igual(fim(u.j[k]),z.q))z.q=[...fim(u.j[k])]}}}
let idA='';function comeca(){U={};idA=P()?.id;return copia(e)}
function fecha(a){refaz();encadeia(a);const v=P().id;sobe();vaiId(v);const u=U;U=null;if(u&&Object.keys(u).length){feito.push([u,idA||v]);if(feito.length>100)feito.shift();refeito=[];guardaJa()}pinta();pede()}
function muda(f){const a=comeca();f();fecha(a)}
// só devolve os pedaços que você mexeu: o que o amigo fez no meio fica
function volta(de,ida){if(!de.length||gesto)return;para();const[u,id]=de.pop(),r={},F={...D.F};for(const k in u){r[k]=F[k]??null;if(u[k]==null)delete F[k];else F[k]=u[k]}const q=monta(F,D.id);if(!q)return;const v=P().id;troca(q);sobe();ida.push([r,v]);vaiId(id);sel=null;guardaJa();presenca();pinta();pede()}

// ---------- com os amigos, pelo canal 'tat' da sala do treino. Vão só os pedaços que mudaram. Mexeram no mesmo pedaço ao mesmo tempo: vale a última vez, igual para todos
// AM: onde cada amigo está, por letra: p é o passo aberto (null fora do quadro), q o ponteiro
const AM=new Map;let tP=0;const gente=()=>SALA.on?SALA.gente().filter(p=>p.id!==SALA.eu):[],junto=()=>gente().length>0,vendo=()=>!!D&&C===D&&QD.on&&junto(),nomeA=p=>p.nome||'Seu amigo',corA=p=>p.cor||CORA,nomes=()=>{const L=gente().map(nomeA);return L.length>1?L.slice(0,-1).join(', ')+' e '+L.at(-1)+' estão':L[0]+' está'};
const manda=(o,id)=>{if(junto())SALA.manda('tat',o,id)};
function poeNaSala(novo){if(!junto()||!D)return;if(novo){const s=C?C.s:0;C=D;D.s=s+1;D.a=euL()}else if(!C){C=D;D.a=euL()}if(C!==D)return;contaC()}
function contaC(id){const o={t:'abre',m:MAPA,id:C.id,s:C.s,a:C.a,F:C.F,V:C.V};if(JSON.stringify(o).length>2e5)return aviso('Esta estratégia é grande demais para montar junto. Mande o link.');manda(o,id)}
const verdade=v=>Array.isArray(v)&&v.length===2&&Number.isSafeInteger(v[0])&&v[0]>=0&&v[0]<1e12&&/^[a-e]$/.test(v[1]);
function recebe(m,p){if(!m||!p)return;if(m.t==='oi'){if(C)contaC(p.id);return}if(m.t==='abre'){if(m.m!==MAPA||!/^[a-e]$/.test(m.a)||!/^\w{1,24}$/.test(m.id)||!Number.isSafeInteger(m.s)||!m.F||!m.V)return;const F={},V={};for(const k in m.F)if(PED.test(k)&&typeof m.F[k]==='string')F[k]=m.F[k];for(const k in m.V)if(PED.test(k)&&verdade(m.V[k])){V[k]=m.V[k];rel=Math.max(rel,V[k][0])}
  if(!C&&D&&D.id===m.id)C=D;
  // a mesma dos dois lados, depois de uma queda: junta pedaço por pedaço
  if(C&&C.id===m.id){if(C===D)sobe();const o={},z=[0,p.id];for(const k of new Set([...Object.keys(F),...Object.keys(V),...Object.keys(C.F)])){const d=V[k]||z,c=C.V[k]||[0,euL()];if((F[k]??null)!==(C.F[k]??null)&&ganha(d,c)){o[k]=[F[k]??null,d]}}if(ganha([m.s,m.a],[C.s,C.a])){C.s=m.s;C.a=m.a}aplica(o);return}
  if(C&&!ganha([m.s,m.a],[C.s,C.a]))return;const q=monta(F,m.id);if(!q)return;guardaJa();const sid=leEst().some(o=>o.id===q.id&&iguais(chato(o),chato(q)))?q.id:null;C={id:q.id,F:chato(q),V,sid,s:m.s,a:m.a,dele:true};
  if(QD.on){larga();mostraD(C);aviso(`${nomeA(p)} abriu ${q.nome}.`)}else aviso(`${nomeA(p)} abriu a estratégia ${q.nome}.`,()=>{if(!C)return;if(vista==='3d')poeVista('mapa');vaiPasso(0);mostraD(C)},'Ver');return}
 if(m.t==='ops'){if(!C||C.id!==m.id||!m.o||!verdade([m.c,'a']))return;rel=Math.max(rel,m.c);if(C===D)sobe();const o={},d=[m.c,p.id];for(const k in m.o)if(PED.test(k)&&(m.o[k]===null||typeof m.o[k]==='string')&&ganha(d,C.V[k]))o[k]=[m.o[k],d];aplica(o);return}
 if(m.t==='c'){const t=/^\w{1,24}$/.test(m.p||'')?m.p:null,v=AM.get(p.id);AM.set(p.id,{p:t,j:/^[TC][1-5]$/.test(m.j||'')?m.j:'',q:Number.isFinite(m.x)&&Number.isFinite(m.y)?[m.x,m.y,m.n?1:0]:null});if((!v||v.p!==t||v.j!==(m.j||''))&&QD.on)pinta();pede();return}
 if(m.t==='play'&&vendo()&&!gesto&&!(play&&play.run)&&Number.isFinite(m.T)&&vaiId(m.p))toca(Math.max(0,m.T),true)}
const iguais=(a,b)=>{const x=Object.keys(a);return x.length===Object.keys(b).length&&x.every(k=>a[k]===b[k])};
function aplica(o){const ks=Object.keys(o);if(!ks.length)return;const F={...C.F};for(const k of ks){const[v,d]=o[k];if(v==null)delete F[k];else F[k]=v}const q=monta(F,C.id);if(!q)return;for(const k of ks)C.V[k]=o[k][1];C.F=chato(q);guardaLogo(C);if(C===D){troca(q);if(QD.on)pinta();pede()}}
// onde estou, para o amigo ver o meu ponteiro e em que passo eu fico
function presenca(p,ja=true){if(!junto())return;const t=performance.now();if(!ja&&t-tP<66)return;tP=t;const o={t:'c',p:vendo()?P().id:null,j:vendo()?euJ():''};if(p&&vendo()){[o.x,o.y]=M(...p);o.n=lvl}manda(o)}
let estado='';function sala(){if(!SALA.on)C=null;const g=gente();for(const k of[...AM.keys()])if(!g.some(p=>p.id===k))AM.delete(k);const s=SALA.on+JSON.stringify(g.map(p=>[p.id,p.nome,p.cor]));if(s!==estado){estado=s;if(QD.on){pinta();pede()}}}
SALA.canal('tat',{recebe,entrou(p){if(D&&!C){C=D;D.a=euL()}if(C)contaC(p.id);presenca()},saiu(p){AM.delete(p.id);if(QD.on)pinta();pede()}});manda({t:'oi'});

// ---------- estratégias e passos
const vazio=(o,r='')=>({id:novoId(),o,r,h:null,nota:'',j:{},g:[],d:[],t:[]});
// os spawns mais afastados entre si e, se ainda assim um cobrir o outro no mapa, um empurrãozinho
function nasce(s,fora=[]){const S=LUG[MAPA].sp[s==='T'?'T':'CT'].map(p=>[N(p[0]),N(p[1]),MP.low&&p[2]<MP.z?1:0]),r=[...fora];const o=[];while(o.length<5){let m=S[0],d=-1;for(const p of S){const h=r.length?Math.min(...r.map(q=>Math.hypot(q[0]-p[0],q[1]-p[1]))):0;if(h>d){d=h;m=p}}o.push([...m]);r.push(m)}
 const D=38*MP.s;for(let v=0;v<60;v++){let ok=true;o.forEach((a,i)=>[...fora,...o].forEach(b=>{if(a===b)return;const X=a[0]-b[0],Y=a[1]-b[1],h=Math.hypot(X,Y);if(h>=D)return;ok=false;const g=h>1?Math.atan2(Y,X):i*1.3;a[0]+=Math.cos(g)*(D-h)*.55;a[1]+=Math.sin(g)*(D-h)*.55}));if(ok)break}return o.map(P3)}
function nova(so){let n=EST.length+1;while(EST.some(q=>q.nome===`Estratégia ${n}`))n++;const p=vazio(0);if(!so)nasce('T').forEach((q,i)=>p.j['T'+(i+1)]={q,c:[]});const id=novoId();abre({id,nome:`Estratégia ${n}`,lado:'T',nomes:{},r:{},p:[p]},id);if(so){D.rasc=true;return}guarda();const i=$('nome');/* com o painel embaixo do mapa, ir ao nome tiraria o mapa da tela */if(QS.getBoundingClientRect().top<box.getBoundingClientRect().bottom){i.focus();i.select()}}
// sid null: veio de fora e ainda não foi guardada
function abre(q,sid=q.id){if(C&&C.id===q.id&&(!sid||C.sid===sid))return mostraD(C);q=limpa(q);mostraD({id:q.id,F:chato(q),V:{},sid,s:0});poeNaSala(true)}
function mostraD(d){guardaJa();para();const q=monta(d.F,d.id);if(!q)return;const mesma=D===d;D=d;e=q;pi=0;if(!mesma){rm='';feito=[];refeito=[]}refaz();sel=null;if(QD.on)ferramenta('mover');const f=J5.map(i=>S[0].j[e.lado+i]).filter(Boolean);lvl=f.length&&f.every(j=>j.q[2])?1:0;if(vendo()&&d.dele)for(const a of AM.values())if(a.p&&vaiId(a.p))break;presenca();pinta();pede();$('side').scrollTop=0}
function sai(){guardaJa();para();e=D=null;S=[];PL=null;rm='';sel=null;EST=leEst();presenca();ferramenta('mover');pinta();pede()}
function irPasso(i,k=rm){para();if(k!==rm){rm=k;refaz()}pi=Math.min(i,S.length-1);sel=null;presenca();pinta();pede()}
const seguinte=(a,r,o)=>{const n=vazio(o,r);for(const k in a.j)n.j[k]={q:[...fim(a.j[k])],c:[],...(a.j[k].v?{v:a.j[k].v}:{})};return n},cheioP=()=>e.p.length>=MAXP&&(aviso(`Cada estratégia tem até ${MAXP} passos.`),true);
function novoPasso(){if(cheioP())return;para();muda(()=>{const a=P(),R=ramo(a.r),d=R[R.indexOf(a)+1],n=seguinte(a,a.r,d?(a.o+d.o)/2:a.o+1);e.p.push(n);e.p.sort((a,b)=>a.o-b.o||(a.id<b.id?-1:1));refaz();vaiId(n.id);sel=null});presenca()}
// plano B: daqui para a frente o time faz outra coisa. O que já foi feito até este passo é o mesmo
function novoRamo(){if(Object.keys(e.r).length>=MAXR)return aviso(`Cada estratégia tem até ${MAXR} planos além do A.`);if(cheioP())return;para();muda(()=>{const a=P(),k=novoId(),n=seguinte(a,k,0);e.r[k]={n:'',de:a.id};e.p.push(n);rm=k;refaz();vaiId(n.id);sel=null});presenca();$('quando')?.focus()}
function tiraP(){const p=P(),i=pi,f=Object.keys(e.r).filter(k=>e.r[k].de===p.id),a=antes(p);if(f.length&&!a)return aviso(`O ${nomeR(f[0])} sai deste passo. Apague o plano antes.`);para();muda(()=>{for(const k of f)e.r[k].de=a.id;e.p.splice(e.p.indexOf(p),1);if(p.r&&!ramo(p.r).length){for(const k in e.r)if(k!==p.r&&!e.p.some(q=>q.id===e.r[k].de))e.r[k].de=a.id;delete e.r[p.r];rm=a.r}refaz();pi=Math.max(0,Math.min(i-1,S.length-1));sel=null});presenca();aviso(`Passo ${i+1} apagado.`,()=>volta(feito,refeito))}
function tiraR(){const k=rm,n=nomeR(k),d=e.r[k].de;para();muda(()=>{const fora=new Set([k]);for(let v=0;v<MAXR;v++)for(const q in e.r)if(fora.has(e.p.find(p=>p.id===e.r[q].de)?.r))fora.add(q);e.p=e.p.filter(p=>!fora.has(p.r));for(const q of fora)delete e.r[q];rm='';refaz();vaiId(d);sel=null});presenca();aviso(`${n} apagado.`,()=>volta(feito,refeito))}
const poeJ=k=>{const tira=!!P().j[k];muda(()=>{if(tira){for(const q of daqui4(P())){delete q.j[k];for(const g of q.g)if(g.j===k)g.j=''}sel=null}else{const q=nasce(k[0],Object.keys(P().j).filter(o=>o[0]===k[0]).map(o=>P().j[o].q))[0];for(const v of daqui4(P()))if(!v.j[k])v.j[k]={q:[...q],c:[]};sel={t:'j',k};if(MP.low)lvl=q[2]}});if(!tira)cv.focus({preventScroll:true})};
const nomeJ=k=>e.nomes[k]||'',corJ=k=>k[0]===e.lado?COR5[k[1]-1]:LADO[k[0]][1],tintaJ=k=>k[0]===e.lado?'#0b0b0d':'#fff';

// ---------- granadas dos Lineups. O link é o mesmo de "Copiar link" de lá, por isso abre no 3D mesmo que a salva suma
const b64=B=>{let t='';for(const c of B)t+=String.fromCharCode(c);return btoa(t).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')},de64=h=>Uint8Array.from(atob(h.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)),n2=v=>+(+v||0).toFixed(2);
const andar=p=>MP.low&&p[2]<MP.z?1:0;
function dosLineups(s){try{const r=s.r,k=s.k==='inc'?'fire':s.k;if(!K[k])return null;const l=b64(new TextEncoder().encode(JSON.stringify({v:1,m:MAPA,n:s.nome,k:s.k,p:s.de.p.slice(0,3),e:s.de.e,sp:s.de.sp,r:[r.yaw,r.pit,r.t,(r.n||0)+128*(r.dr||0),r.f,...r.q,n2(r.s),r.b,n2(r.g),n2(r.mr),r.d||0,r.tp??-1,r.ve||0],a:(s.area||[]).slice(0,12),mo:s.mo||''})));return{k,nome:T(s.nome,90),l,q:P3([r.q[0],r.q[1],andar(r.q)]),de:P3([s.de.p[0],s.de.p[1],andar(s.de.p)]),ja:0,j:'',t:null,s:seg(r.s,20),ls:s.ls||[]}}catch(x){return null}}
const minhas=()=>L(le('salvas',{})[MAPA],2000).map(dosLineups).filter(Boolean),usadas=()=>ML?ML.top.map(r=>dosLineups({k:r.k,nome:r.nome,de:{p:r.p,e:0},r:{...r,n:0},area:[[...r.q,50]]})).filter(Boolean):[];
const listas=()=>{const l=le('listas',{})[MAPA];return L(l&&l.l,99)};
let GL=[],hG='';
function pintaG(){const el=$('gl');if(!el||!e)return;const M=minhas(),q=listas();if(lista&&!q.some(l=>l.id===lista))lista='';GL=aba==='minhas'?M.filter(g=>!lista||g.ls.includes(lista)):usadas();
 $('gf').innerHTML=aba==='minhas'&&M.length&&q.length?[{id:'',nome:'Todas'},...q].map(l=>`<button data-li="${E(l.id)}" aria-pressed="${l.id===lista}">${E(l.nome)}</button>`).join(''):'';
 const h=GL.map((g,i)=>{const on=P().g.some(o=>o.l===g.l);return`<button data-g="${i}" aria-pressed="${on}">${ic(IG[g.k],18,KC[g.k])}<span>${E(g.nome)}</span><em>${on?'No passo':'Pôr'}</em></button>`}).join('')||(aba==='minhas'?`<p class="mut">Nenhuma granada salva na ${nomeM(MAPA)}. Ache um lineup, clique em Salvar e ela aparece aqui.</p>`:`<p class="mut">Não tenho as mais usadas da ${nomeM(MAPA)}.</p>`);if(h!==hG){hG=h;el.innerHTML=h}}
// quem joga: o do seu time que passa mais perto de onde ela sai, sem dono se ninguém passa a 5 metros
function pertoDe(q){if(!q)return'';let m='',d=262;for(const k in P().j)if(k[0]===e.lado){const h=noTrilho(trilha(k,pi),q)[1];if(h<d){d=h;m=k}}return m}
function poeG(g){const i=P().g.findIndex(o=>o.l===g.l);if(i<0&&cheio('g'))return;muda(()=>{if(i>=0){P().g.splice(i,1);sel=null}else{const{ls,...o}=copia(g);P().g.push({...o,j:pertoDe(o.de),id:novoId()});lvl=o.q[2];sel=null}})}
const cheio=k=>P()[k].length>=MAXI&&(aviso('Este passo já está cheio. Crie outro passo.'),true);

// ---------- painel
const SV=d=>`<svg class="t" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
let hS='';function pinta(){const s=$('side'),ro=$('gl')?$('gl').scrollTop:0,ab=['mais','drot','dgra'].filter(i=>$(i)&&$(i).open);
 $('fe').hidden=!!play;
 $('de').disabled=!feito.length;$('re').disabled=!refeito.length;let h;
 if(!e)h=`<h2>O que fazer na ${nomeM(MAPA)}?</h2>${junto()&&C?`<div class="ami"><p><i></i>${E(nomes())} na sala com você</p><button data-a="volta">Voltar para ${E(JSON.parse(C.F.nome))}</button></div>`:''}<div class="hub"><button data-a="lineup">${ic('smokegrenade',26)}Achar lineup de granada</button><button data-a="nova">${SV('M4 19c4 1 5-3 5-6s2-6 5-5 3 2 6-1M16 4l4 3-3 4')}Montar estratégia</button></div>${EST.length?`<h3>Suas estratégias</h3>${EST.map(q=>`<div class="es"><button data-ab="${q.id}">${E(q.nome)}<small>${LADO[q.lado][0]}, ${pl(q.p.length,'passo','passos')}</small></button><button class="ico" data-la="${q.id}" aria-label="Apagar ${E(q.nome)}">${SV('M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13')}</button></div>`).join('')}`:'<p class="mut">Ou use as ferramentas do mapa: o que você desenhar vira uma estratégia, que fica guardada aqui.</p>'}${junto()?'':`<button class="g" data-a="amigo" style="margin-top:10px">${SALA.on?'Ver a sala':'Chamar um amigo'}</button>`}`;
 else{const p=P(),jg=l=>`<div class="jg">${J5.map(i=>{const k=l+i,n=nomeJ(k);return`<button data-j="${k}" aria-pressed="${!!p.j[k]}" aria-label="${LADO[l][0]} ${E(n||i)}" style="--k:${corJ(k)};--f:${tintaJ(k)}"><u>${i}</u>${n?`<span>${E(n)}</span>`:''}</button>`}).join('')}</div>`,o=e.lado==='T'?'C':'T',la=q=>vendo()?gente().filter(u=>AM.get(u.id)?.p===q.id):[];
 h=`${C===D?gente().map(q=>{const a=AM.get(q.id),ip=a&&a.p?e.p.find(p=>p.id===a.p):null,ia=ip?rota(S.includes(ip)?rm:ip.r).indexOf(ip):-1,ir=ip&&!S.includes(ip)?ip.r:rm,la=ia>=0&&ir!==rm;return`<div class="ami"><p><i style="background:${corA(q)}"></i>${E(nomeA(q))} ${ia===pi&&!la?'está neste passo':ia>=0?`está no passo ${ia+1}${la?` do ${nomeR(ir)}`:''}`:'está na sala, fora desta estratégia'}</p>${ia>=0&&(la||ia!==pi)?`<button data-p="${ia}" data-r="${ir}">Ir para lá</button>`:''}</div>`}).join(''):''}${D.sid?'':`<div id="rec"><p>${D.dele?'Esta estratégia é do seu amigo.':'Você recebeu esta estratégia por link.'} Guarde para não perder.</p><button data-a="guarda">Guardar nas minhas</button></div>`}<div class="cab"><button class="ico" data-a="sai" aria-label="Todas as estratégias">${SV('M15 5l-7 7 7 7')}</button><input class="nm" id="nome" maxlength="60" aria-label="Nome da estratégia"></div>
 <div class="seg" role="group" aria-label="Seu lado"><button data-a="ladoT" aria-pressed="${e.lado==='T'}">Jogando de TR</button><button data-a="ladoC" aria-pressed="${e.lado==='C'}">Jogando de CT</button></div>
 <h3>Passos</h3>${Object.keys(e.r).length?`<div class="chips" id="rms" role="group" aria-label="Plano">${['',...Object.keys(e.r).sort()].map(k=>`<button data-r="${k}" aria-pressed="${k===rm}">${nomeR(k)}${k&&e.r[k].n?`<small>${E(e.r[k].n)}</small>`:''}</button>`).join('')}</div>`:''}${rm?`<input class="nm" id="quando" maxlength="60" aria-label="Quando usar o ${nomeR(rm)}" placeholder="Quando usar? Ex.: se tiver AWP no meio">`:''}
 <div class="chips" id="pas">${S.map((q,i)=>`<button data-p="${i}" aria-pressed="${i===pi}" aria-label="Passo ${i+1}${la(q).length?`, com ${E(la(q).map(nomeA).join(' e '))}`:''}" class="${la(q).length?'tem ':''}${rm&&q.r!==rm?'com':''}">${i+1}</button>`).join('')}<button data-a="passo">+ Novo passo</button></div>
 <textarea id="nota" maxlength="600" style="margin:10px 0" aria-label="O que fazer no passo ${pi+1}" placeholder="O que o time faz no passo ${pi+1}?"></textarea>
 <div class="row"><button class="pri" data-a="play" style="flex:1">${play&&play.run?'Pausar':'Assistir'}</button>${S.length>1?'<button data-a="menosp">Apagar passo</button>':''}</div><div class="row" style="margin-top:6px"><button data-a="ramo" style="flex:1">${Object.keys(e.r).length?'Outro plano':'Plano B'} a partir daqui</button>${rm?`<button data-a="menosr">Apagar ${nomeR(rm)}</button>`:''}</div>
 <h3>Tempos do passo ${pi+1}</h3>${tempos()}
 <h3>Treinar</h3><div class="row"><button data-a="ver3" style="flex:1">Ver no 3D</button><button data-a="trei" style="flex:1">Treinar na sala</button></div><details id="drot"><summary>Roteiro de cada um</summary><div id="rot"></div></details>
 <h3>Jogadores</h3><p class="lb">Seu time</p>${jg(e.lado)}<p class="lb">Adversário</p>${jg(o)}
 <h3>Pôr granada pronta</h3><div class="seg" role="group" aria-label="Quais granadas"><button data-a="minhas" aria-pressed="${aba==='minhas'}">Minhas</button><button data-a="usadas" aria-pressed="${aba==='usadas'}">Mais usadas</button></div><div class="chips" id="gf"></div><div id="gl"></div>
 <div class="row" style="margin-top:18px">${junto()?'':`<button class="g" data-a="amigo">${SALA.on?'Ver a sala':'Montar com amigos ao vivo'}</button>`}<button class="g" data-a="link">Copiar link da estratégia</button></div><details id="mais"><summary>Mais opções</summary><div class="row"><button data-a="rel">${corr?'Usar o relógio do round (1:55)':'Contar o tempo a partir do 0:00'}</button><button data-a="dupla">Duplicar</button>${D.sid?'<button data-a="apaga">Apagar estratégia</button>':''}</div></details>`}
 // o amigo mexendo chama isto muitas vezes por segundo: só refaz o painel se algo dele mudou, e quem está escrevendo continua no mesmo lugar
 const at=ativo(),tx=at&&(at.id==='nome'||at.id==='nota'||at.id==='quando')?at:null,v=tx&&{id:tx.id,v:tx.value,a:tx.selectionStart,b:tx.selectionEnd,p:D&&D.id};
 if(h!==hS||!s.firstChild){const foco=at&&s.contains(at)?at:null,fk=foco&&['data-a','data-p','data-j','data-g','data-li','data-ab','data-la','data-x','data-r'].map(a=>foco.hasAttribute(a)&&`[${a}="${CSS.escape(foco.getAttribute(a))}"]`).find(Boolean);hS=h;s.innerHTML=h;for(const i of ab)if($(i))$(i).open=true;hG='';if(e){pintaG();$('gl').scrollTop=ro}
  if(fk){const b=s.querySelector(fk);if(b)b.focus({preventScroll:true})}else if(v&&e&&v.p===D.id){const i=$(v.id);if(i){i.value=v.v;i.focus({preventScroll:true});i.setSelectionRange(v.a,v.b)}}}else if(e)pintaG();
 if(e){const n=$('nome'),o=$('nota'),q=P().nota;if(ativo()!==n)n.value=e.nome;if(o.value!==q){const a=o.selectionStart,b=o.selectionEnd,f=ativo()===o;o.value=q;if(f)o.setSelectionRange(a,b)}const w=$('quando');if(w&&ativo()!==w)w.value=e.r[rm].n;pintaR()}hP=estadoP();pintaS();pintaL()}
$('side').onclick=ev=>{const b=ev.target.closest('button');if(!b)return;const D=b.dataset,a=D.a;
 if(D.ab)abre(EST.find(q=>q.id===D.ab));else if(a==='volta')mostraD(C);else if(D.la)apaga(EST.find(q=>q.id===D.la));else if(D.p)irPasso(+D.p,D.r??rm);else if(D.r!=null){const id=P().id;irPasso(pi,D.r);const i=S.findIndex(p=>p.id===id);if(i<0||D.r)irPasso(i<0?S.length-1:S.findIndex(p=>p.r===D.r));}else if(D.x)acaoX(D.x);else if(D.j){para();poeJ(D.j)}else if(D.li!=null){lista=D.li;pintaG();$('gf').querySelector('[aria-pressed=true]')?.focus()}else if(D.g){para();poeG(GL[+D.g])}
 else if(a==='nova')nova();else if(a==='lineup'){uP=1;irLineup()}else if(a==='sai')sai();else if(a==='passo')novoPasso();else if(a==='play')play&&play.run?pausa():toca();else if(a==='ramo')novoRamo();else if(a==='menosr')tiraR();else if(a==='ver3')treina(false);else if(a==='trei')treina(true);else if(a==='rel'){corr=corr?0:1;verG({corr});PL=null;pinta()}
 else if(a==='ladoT'||a==='ladoC')trocaLado(a[4]);else if(a==='minhas'||a==='usadas'){aba=a;pinta()}
 else if(a==='menosp')tiraP();
 else if(a==='link')mandaL();else if(a==='amigo')SALA.abreD();else if(a==='apaga')apaga({id:sidA(),nome:e.nome});else if(a==='guarda')guardaR();
 else if(a==='dupla'){const q=copia(e);q.id=novoId();q.nome=q.nome.slice(0,52)+' (cópia)';if(grava(A=>[q,...A])){sai();abre(q);aviso('Cópia criada.')}}};
const sidA=()=>D.sid;
const acaoX=x=>{if(x==='copiaR')copiaR();else if(x.startsWith('eu'))souEu(x.slice(2));else if(/^r(todos|[TC][1-5])$/.test(x)){rot=x.slice(1);pintaR()}else{para();mexeT(x)}};
// quem já tem outra versão dela neste navegador fica com as duas
function guardaR(){D.sid=leEst().some(q=>q.id===D.id)?novoId():D.id;guarda();pinta();aviso('Guardada nas suas estratégias.')}
// trocar de lado leva o seu time para o spawn do outro lado só enquanto nada foi montado; depois muda só as cores e quem é adversário
function trocaLado(l){if(e.lado===l)return;para();muda(()=>{const p=P(),v=e.lado,novo=e.p.length===1&&!p.g.length&&!p.d.length&&!p.t.length&&Object.keys(p.j).every(k=>k[0]===v&&!p.j[k].c.length);e.lado=l;if(novo){p.j={};nasce(l).forEach((q,i)=>p.j[l+(i+1)]={q,c:[]})}else for(const q of e.p)if(!Object.keys(q.j).some(k=>k[0]===l))nasce(l).forEach((s,i)=>q.j[l+(i+1)]={q:s,c:[]});sel=null})}
$('side').addEventListener('change',ev=>{const t=ev.target;if(t.id==='nome'){const v=t.value.trim();if(v&&v!==e.nome)muda(()=>{e.nome=v});else t.value=e.nome}else if(t.id==='quando'){const v=t.value.trim();if(rm&&v!==e.r[rm].n)muda(()=>{e.r[rm].n=v})}else if(t.tagName==='SELECT'){const x=t.dataset.x,k=x.slice(1);para();muda(()=>{if(x[0]==='v'){const j=P().j[k];if(t.value==='f')delete j.v;else j.v=t.value}else{const g=P().g.find(g=>g.id===k);if(g)g.j=t.value}})}});
// a nota grava enquanto escreve; o desfazer do próprio campo cuida do texto
$('side').addEventListener('input',ev=>{if(ev.target.id==='nota'){P().nota=ev.target.value;sobe()}});
function apaga(q){guardaJa();const m=MAPA;for(const d of[C,D])if(d&&d.sid===q.id)d.sid=null;let i=-1,z=null;if(!grava(A=>{i=A.findIndex(o=>o.id===q.id);if(i>=0)z=A.splice(i,1)[0];return A}))return;if(e)sai();else pinta();aviso(`${q.nome} apagada.`,()=>{if(MAPA!==m||!z)return;grava(A=>{A.splice(i,0,z);return A});if(!e)pinta()})}

// ---------- link: a estratégia vai inteira no endereço, comprimida, sem passar por servidor
const passa=async(B,S)=>new Uint8Array(await new Response(new Blob([B]).stream().pipeThrough(S)).arrayBuffer());
async function mandaL(){let t;try{t=b64(await passa(new TextEncoder().encode(JSON.stringify({m:MAPA,...e})),new CompressionStream('deflate-raw')))}catch(x){return aviso('Este navegador não consegue criar o link. Atualize e tente de novo.')}
 const u=`${location.origin}${location.pathname}#q=${t}`;try{await navigator.clipboard.writeText(u);aviso('Link copiado. Quem abrir vê a estratégia e pode guardar.')}catch(x){const i=document.createElement('textarea');i.value=u;i.style.cssText='position:fixed;opacity:0';document.body.append(i);i.select();const ok=document.execCommand('copy');i.remove();aviso(ok?'Link copiado. Quem abrir vê a estratégia e pode guardar.':'Não consegui copiar o link.')}}
async function leLinkQ(s){const h=/^#q=([\w-]{1,200000})$/.exec(s);if(!h)return null;try{const r=new Blob([de64(h[1])]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),B=[];let n=0;for(;;){const{done,value}=await r.read();if(done)break;n+=value.length;if(n>3e6)throw 0;B.push(value)}const o=JSON.parse(await new Blob(B).text()),q=limpa(o);return q&&Object.hasOwn(LUG,o.m)?{m:o.m,q}:null}catch(x){return null}}

// ---------- barra do que está marcado e dica
const DICA={mover:'Clique em algo do mapa para selecionar. Arraste para mudar de lugar.',risco:'Arraste a partir de um jogador para desenhar o caminho dele. Fora dele, vira uma seta solta.',gran:'Arraste de onde ela sai até onde cai. Um clique marca só onde cai.',texto:'Clique no mapa para escrever.'};
// usar uma ferramenta sem nada aberto começa uma estratégia vazia; ela só é guardada quando algo entra nela
function ferramenta(f){if(f==='mover'&&D&&D.rasc&&!feito.length&&!refeito.length&&!vendo()&&fer!=='mover'){fer='mover';D.rasc=false;return sai()}if(f!=='mover'&&!e)nova(true);fer=f;if(f!=='mover')sel=null;$('gk').innerHTML=Object.keys(K).map(k=>`<button data-k="${k}" aria-pressed="${k===gk}">${ic(IG[k],18,KC[k])}${K[k]}</button>`).join('');pintaS();pede()}
function marcaF(){for(const b of $('fe').querySelectorAll('[data-f]'))b.setAttribute('aria-pressed',b.dataset.f===(QD.on?fer:'lineup'))}
let uP=1;function irLineup(){para();fer='mover';sel=null;vaiPasso(uP===3&&!RS.length?1:uP)}
function usa(f){if(f==='lineup'){if(QD.on)irLineup();return}if(!QD.on)vaiPasso(0);para();ferramenta(f)}
// ---------- do quadro para o lineup: de onde sai (alguém do seu time) ou em quem pega (adversário ou boneco)
const chaoDe=q=>{if(MP.low)lvl=q[2];const z=chao(q[0],q[1],3);if(z==null)aviso('Aí não dá para pisar. Arraste para uma parte do chão.');return z};
function daqui(q){const z=chaoDe(q);if(z==null)return;sel=null;poeDe([q[0],q[1],z]);vaiPasso(2);aviso('Marcado de onde você joga. Agora diga onde a granada cai.')}
function contraB(b){sel=null;poePapel(b,'alvo');if(k==='smoke')poeK('flash');OP.bon=true;AB=b;mexeB();vaiPasso(de?5:1);aviso(de?'Escolha a granada e procure.':'Agora clique de onde você joga.')}
function neleA(q){const z=chaoDe(q);if(z==null)return;let b=BN().find(b=>Math.hypot(b.p[0]-q[0],b.p[1]-q[1])<24);if(!b){const i=poeB([q[0],q[1],z+.05],de?Math.atan2(de.p[1]-q[1],de.p[0]-q[0])/rad:0);if(i<0)return;b=BN()[i];b.t=sel&&sel.k[0]==='T'?'T':'CT'}contraB(b)}
const alvo=()=>{if(!sel)return null;if(sel.t==='b')return BN().includes(sel.b)?sel.b:null;if(!e)return null;const p=P();return sel.t==='j'?p.j[sel.k]:p[sel.t].find(o=>o.id===sel.i)};
let kS='';function pintaS(){const o=alvo();if(!o)sel=null;marcaF();const h=QD.on,p=!!play||!h;$('gk').hidden=p||fer!=='gran';$('dc').hidden=p?!h||play.run:!!sel;$('dc').textContent=p?'Pausado. Clique no mapa para voltar a editar.':DICA[fer];cv.style.cursor=h&&fer!=='mover'?'crosshair':'';$('de').hidden=$('re').hidden=$('ris').hidden=!h||!e;const b=$('sb');b.hidden=!o||p;if(!o||p){kS='';return}
 // quem está escrevendo no campo não o perde a cada mudança
 const k=JSON.stringify([sel.t,sel.k,sel.i,sel.t==='b'?[BN().indexOf(o),o.t]:[pi,e.id,e.lado,sel.t==='j'?!!o.c.length:0]]);if(k===kS)return;kS=k;const an=MP.low&&sel.t!=='d'?`<button data-s="andar">Trocar de andar</button>`:'';
 b.innerHTML=sel.t==='b'?`<b>Boneco ${BN().indexOf(o)+1}</b><button class="pri" data-s="nele">Achar granada nele</button><button data-s="lado">${o.t==='CT'?'Virar TR':'Virar CT'}</button><button data-s="tira">Tirar</button>`:sel.t==='j'?`<button class="pri" data-s="${sel.k[0]===e.lado?'daqui':'nele'}">${sel.k[0]===e.lado?'Achar granada daqui':'Achar granada nele'}</button><input class="nm" data-s="nome" value="${E(nomeJ(sel.k))}" maxlength="16" placeholder="Nome do ${LADO[sel.k[0]][0]} ${sel.k[1]}" aria-label="Nome do jogador">${o.c.length?'<button data-s="semc">Apagar caminho</button>':''}${an}<button data-s="tira">Tirar</button>`
 :sel.t==='g'?`<b>${E(o.nome||K[o.k])}</b>${o.l?`<button data-s="abre">Abrir lineup</button>`:''}${an}<button data-s="tira">Apagar</button>`
 :sel.t==='t'?`<input class="nm" data-s="texto" value="${E(o.s)}" maxlength="80" placeholder="Escreva aqui" aria-label="Texto">${an}<button data-s="tira">Apagar</button>`:`<b>Seta</b><button data-s="tira">Apagar</button>`}
function tira(){const s=sel;if(!s)return;if(s.t==='b'){sel=null;tiraB(BN().indexOf(s.b));return pintaS()}if(s.t==='j')return poeJ(s.k);muda(()=>{P()[s.t]=P()[s.t].filter(o=>o.id!==s.i);sel=null})}
$('sb').onclick=ev=>{const s=ev.target.closest('button')?.dataset.s,o=alvo();if(!s||!o)return;if(s==='tira')tira();else if(s==='daqui')daqui(o.c.length?fim(o):o.q);else if(s==='nele')sel.t==='b'?contraB(o):neleA(o.q);else if(s==='lado'){o.t=o.t==='CT'?'T':'CT';mexeB();mostra();pintaS()}else if(s==='semc')muda(()=>{o.c=[]});else if(s==='andar'){muda(()=>{o.q[2]=o.q[2]?0:1;lvl=o.q[2]})}else if(s==='abre')QD.lineup(o.l)};
$('sb').addEventListener('change',ev=>{const s=ev.target.dataset.s,o=alvo(),v=ev.target.value.trim();if(!o)return;if(s==='nome')muda(()=>{if(v)e.nomes[sel.k]=v;else delete e.nomes[sel.k]});else if(s==='texto'){if(v)muda(()=>{o.s=v});else tira()}});
$('sb').addEventListener('keydown',ev=>{if(ev.key==='Enter'&&ev.target.tagName==='INPUT'){ev.preventDefault();ev.target.blur();cv.focus()}});
$('fe').onclick=ev=>{const b=ev.target.closest('[data-f]');if(b)usa(b.dataset.f)};$('gk').onclick=ev=>{const b=ev.target.closest('[data-k]');if(b){gk=b.dataset.k;ferramenta('gran');$('gk').querySelector('[aria-pressed=true]').focus()}};
$('de').onclick=()=>volta(feito,refeito);$('re').onclick=()=>volta(refeito,feito);

// ---------- mapa
function mapa(){if(mapaA===MAPA)return;mapaA=MAPA;guardaJa();para();S=[];rm='';gesto=null;U=null;e=D=null;C=null;sel=null;feito=[];refeito=[];lista='';uP=1;fer='mover';EST=leEst();ferramenta('mover');pinta();manda({t:'oi'})}

// ---------- desenhar
const PI=[],icone=(k,X,Y,al,cor)=>{const v=ICONES[IG[k]],z=al/32;x.save();x.translate(X-v[0]*z/2,Y-al/2);x.scale(z,z);x.fillStyle=cor;x.fill(PI[k]||(PI[k]=new Path2D(v[1])));x.restore()},disco=(X,Y,r,f,s,w=2)=>{x.beginPath();x.arc(X,Y,r,0,7);x.fillStyle=f;x.fill();if(s){x.lineWidth=w;x.strokeStyle=s;x.stroke()}};
const RJ=()=>CW<600?11:13;
function traco(L,cor,w,seta,tr){if(L.length<2)return;const Q=L.map(p=>T2(p[0],p[1])),n=Q.length,go=()=>{x.beginPath();x.moveTo(...Q[0]);for(let i=1;i<n-1;i++)x.quadraticCurveTo(Q[i][0],Q[i][1],(Q[i][0]+Q[i+1][0])/2,(Q[i][1]+Q[i+1][1])/2);x.lineTo(...Q[n-1])};x.lineCap=x.lineJoin='round';
 // a ponta olha para onde o fim do risco vai, sem tremer com o último pedacinho
 let g=null;if(seta){const[a,b]=Q[n-1];let i=n-2;while(i>0&&Math.hypot(a-Q[i][0],b-Q[i][1])<12)i--;const t=Math.atan2(b-Q[i][1],a-Q[i][0]),r=9+w;g=()=>{x.beginPath();x.moveTo(a-r*Math.cos(t-.5),b-r*Math.sin(t-.5));x.lineTo(a,b);x.lineTo(a-r*Math.cos(t+.5),b-r*Math.sin(t+.5))}}
 for(const[c,m]of[['#0b0b0dcc',w+3],[cor,w]]){x.strokeStyle=c;x.lineWidth=m;x.setLineDash(tr||[]);go();x.stroke();x.setLineDash([]);if(g){g();x.stroke()}}}
function etiqueta(s,X,Y,f='#0b0b0de0',c='#fff',t=13){x.font=`600 ${t}px Figtree,sans-serif`;const w=x.measureText(s).width+14,h=t+9;x.beginPath();x.roundRect(X-w/2,Y-h/2,w,h,h/2);x.fillStyle=f;x.fill();x.fillStyle=c;x.textAlign='center';x.textBaseline='middle';x.fillText(s,X,Y+.5);return w}
const longe=n=>MP.low&&n!==lvl?.28:1;
// t: segundos desde que saiu da mão; null parado. v: quanto voa, f: quando some
function granada(g,on,t,v=1,f=9){const[X,Y]=T2(g.q[0],g.q[1]),abriu=t==null||t>=v;x.globalAlpha=longe(g.q[2]);
 if(g.de&&(t==null||t<v)){const D=T2(g.de[0],g.de[1]);if(t==null){traco([g.de,g.q],on?'#ffe100':KC[g.k],2,false,[2,7]);disco(...D,4,KC[g.k],'#0b0b0d')}else{const u=t/v;icone(g.k,D[0]+(X-D[0])*u,D[1]+(Y-D[1])*u-Math.sin(u*Math.PI)*14,16,KC[g.k])}}
 if(abriu){const u=t==null?1:Math.min(1,(t-v)/.35),r=RAIO[g.k]/MP.s*esc()*u,some=t==null?1:RAIO[g.k]?Math.min(1,(f-t)/1.5):Math.max(0,1-(t-v)/DURA[g.k]);if(r>0){x.save();x.globalAlpha*=(g.k==='smoke'?.62:.42)*some;disco(X,Y,r,g.k==='smoke'?'#c9ccd2':'#ff6a1f');x.restore()}else if(t!=null&&some>0){x.save();x.globalAlpha*=some*.8;disco(X,Y,10+34*(1-some),KC[g.k]);x.restore()}
  if(some>0){x.globalAlpha*=some;if(t==null||!RAIO[g.k])disco(X,Y,on?15:12,on?'#ffe100':'#0b0b0de6',on?'#0b0b0d':KC[g.k]);icone(g.k,X,Y,on?18:15,on?'#0b0b0d':KC[g.k])}}x.globalAlpha=1}
function jogador(k,q,on,al=1){const[X,Y]=T2(q[0],q[1]),r=RJ()+(on?2:0);x.globalAlpha=al*longe(q[2]);if(on)disco(X,Y,r+4,'#ffe100');disco(X,Y,r,corJ(k),'#0b0b0d',2.5);x.fillStyle=tintaJ(k);x.font=`800 ${r+2}px Figtree,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillText(k[1],X,Y+.5);const n=nomeJ(k);if(n)etiqueta(n,X,Y+r+12,undefined,undefined,12);x.globalAlpha=1}
const ordem=j=>Object.keys(j).sort((a,b)=>(a[0]===e.lado)-(b[0]===e.lado)||(a<b?1:-1));
// chamada no fim do quadro 2D dos Lineups, com o mapa e os bonecos já desenhados
function desenha(){if(sel&&sel.t==='b'){const[X,Y]=T2(...sel.b.p);x.beginPath();x.arc(X,Y,19,0,7);x.lineWidth=3;x.strokeStyle='#ffe100';x.stroke()}if(!e)return;const p=play?S[play.i]:P(),Z=(q,o)=>!play&&sel&&sel.t===q&&sel.i===o.id,A=plano();
 if(play){for(const n of A.g)if(play.T>=n.sai&&play.T<n.fim)granada(n.g,false,play.T-n.sai,n.cai-n.sai,n.fim-n.sai)}else{/* o que ainda está no chão, jogado nos passos de antes */for(const n of A.g)if(n.i<pi&&n.fim>A.s[pi].t0&&RAIO[n.g.k]&&!p.g.some(g=>g.ja&&g.k===n.g.k&&igual(g.q,n.g.q))){x.globalAlpha=longe(n.g.q[2])*.3;disco(...T2(n.g.q[0],n.g.q[1]),RAIO[n.g.k]/MP.s*esc(),n.g.k==='smoke'?'#c9ccd2':'#ff6a1f');x.globalAlpha=1}p.g.forEach(g=>{if(!Z('g',g))granada(g,false,null)})}
 p.d.forEach(r=>{x.globalAlpha=longe(r.n);traco(r.c,Z('d',r)?'#ffe100':'#fff',3,true);x.globalAlpha=1});
 for(const k of ordem(p.j)){const j=p.j[k];if(j.c.length){x.globalAlpha=longe(j.q[2])*(play?.45:1);traco([j.q,...j.c],corJ(k),3,true);x.globalAlpha=1}}
 for(const k of ordem(p.j))if(play||!(sel&&sel.t==='j'&&sel.k===k))jogador(k,play?naHora(k,play.T):p.j[k].q,false);
 p.t.forEach(o=>{const[X,Y]=T2(o.q[0],o.q[1]);x.globalAlpha=longe(o.q[2]);etiqueta(o.s||'Texto',X,Y,Z('t',o)?'#ffe100':'#f3f3ee','#0b0b0d',14);x.globalAlpha=1});
 if(!play&&sel){const o=alvo();if(o&&sel.t==='g')granada(o,true,null);if(o&&sel.t==='j')jogador(sel.k,o.q,true)}
 if(gesto&&gesto.r){if(gesto.t==='gran'){const[a,b]=gesto.r;granada({k:gk,de:[...a,lvl],q:[...b,lvl]},true,null)}else traco(gesto.r,gesto.k?corJ(gesto.k):'#fff',3,true)}
 // o ponteiro dos amigos
 if(!play&&vendo())for(const u of gente()){const a=AM.get(u.id);if(!a||!a.q||a.p!==P().id)continue;const nA=nomeA(u),cA=corA(u);const[X,Y]=T2(a.q[0],a.q[1]);x.globalAlpha=longe(a.q[2]);x.beginPath();x.moveTo(X,Y);x.lineTo(X+5,Y+17);x.lineTo(X+9,Y+10);x.lineTo(X+17,Y+9);x.closePath();x.lineJoin='round';x.lineWidth=4;x.strokeStyle='#0b0b0d';x.stroke();x.fillStyle=cA;x.fill();x.font='600 13px Figtree,sans-serif';etiqueta(nA,X+18+x.measureText(nA).width/2,Y+26,cA,'#0b0b0d');x.globalAlpha=1}}

// ---------- tempo: tudo em segundos desde o começo do round. Um passo começa quando o anterior acaba, ou na hora marcada (p.h, no relógio do round) se ela for depois
const comp=L=>{let s=0;for(let i=1;i<L.length;i++)s+=Math.hypot(L[i][0]-L[i-1][0],L[i][1]-L[i-1][1]);return s};
function trilha(k,i){const j=S[i].j[k],a=i&&S[i-1].j[k],f=a&&fim(a);return[...(f&&!igual(f,j.q)?[f]:[]),j.q,...j.c]}
// ponto do caminho mais perto de q: quanto já andou até ele e a que distância fica
function noTrilho(L,q){let s=0,m=[0,Math.hypot(L[0][0]-q[0],L[0][1]-q[1])];for(let i=1;i<L.length;i++){const a=L[i-1],X=L[i][0]-a[0],Y=L[i][1]-a[1],h=Math.hypot(X,Y),u=Math.max(0,Math.min(1,((q[0]-a[0])*X+(q[1]-a[1])*Y)/(h*h||1))),d=Math.hypot(q[0]-a[0]-u*X,q[1]-a[1]-u*Y);if(d<m[1]-.5)m=[s+h*u,d];s+=h}return m}
function noArco(L,s){for(let i=1;i<L.length;i++){const h=Math.hypot(L[i][0]-L[i-1][0],L[i][1]-L[i-1][1]);if(s<h){const u=s/h;return[L[i-1][0]+(L[i][0]-L[i-1][0])*u,L[i-1][1]+(L[i][1]-L[i-1][1])*u]}s-=h}return L[L.length-1].slice(0,2)}
// o caminho cruza um lugar sem chão nenhum por perto: é parede, e o tempo sai menor que o de verdade
const PAR=new Map;function parede(L){const c=JSON.stringify(L.map(q=>[q[0],q[1]]));let v=PAR.get(MAPA+c);if(v!=null)return v;let n=0,m=0,pisou=false;/* fora do mapa no começo ou no fim não é parede */const D=comp(L),tem=(X,Y)=>{const i=Math.round(X/16),j=Math.round(Y/16);for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)if(CEL.has((i+a)*65536+j+b))return true;return false};for(let s=0;s<=D;s+=16)if(tem(...noArco(L,s))){if(pisou)m=Math.max(m,n);pisou=true;n=0}else n++;v=m>=3;if(PAR.size>500)PAR.clear();if(CEL.size)PAR.set(MAPA+c,v);return v}
// caminho a pé pelo chão do mapa: sobe degrau, pula até 54 unidades (custa mais) e pode descer de beirada. null se não há
function rotaA(a,b){const C=q=>{const i=Math.round(q[0]/16),j=Math.round(q[1]/16);let m=null,D=1e9;for(let u=-12;u<=12;u++)for(let v=-12;v<=12;v++)for(const z of CEL.get((i+u)*65536+j+v)||[]){if((PISO.get(((i+u)*65536+j+v)*4096+Math.round(z/4)%4096)||0)<400)continue;if(MP.low!=null&&(q[2]?z>=MP.z:z<MP.z))continue;const d=u*u+v*v;if(d<D){D=d;m=[i+u,j+v,z]}}return m},A=C(a),B=C(b);if(!A||!B)return null;
 const id=(h,z)=>h*4096+Math.round(z/4)%4096,V=new Map,H=[],put=o=>{let i=H.push(o)-1;while(i){const p=i-1>>1;if(H[p].f<=o.f)break;H[i]=H[p];i=p}H[i]=o},tira=()=>{const r=H[0],o=H.pop();if(H.length){let i=0;for(;;){let c=2*i+1;if(c>=H.length)break;if(c+1<H.length&&H[c+1].f<H[c].f)c++;if(H[c].f>=o.f)break;H[i]=H[c];i=c}H[i]=o}return r},est=(i,j)=>Math.hypot(i-B[0],j-B[1]),zs=(i,j,z)=>(CEL.get(i*65536+j)||[]).filter(w=>w-z<=54&&w-z>=-300);
 const ini={i:A[0],j:A[1],z:A[2],g:0,f:est(A[0],A[1]),p:null};put(ini);V.set(id(A[0]*65536+A[1],A[2]),0);let F=null;while(H.length){const n=tira();if(n.g>V.get(id(n.i*65536+n.j,n.z)))continue;if(n.i===B[0]&&n.j===B[1]&&Math.abs(n.z-B[2])<20){F=n;break}for(let u=-1;u<=1;u++)for(let v=-1;v<=1;v++){if(!u&&!v)continue;const i=n.i+u,j=n.j+v;if(u&&v&&!(zs(i,n.j,n.z).length&&zs(n.i,j,n.z).length))continue;for(const z of zs(i,j,n.z)){const g=n.g+Math.hypot(u,v)+(z-n.z>18.5?8:0),k=id(i*65536+j,z);if(g<(V.get(k)??1e9)-1e-6){V.set(k,g);put({i,j,z,g,f:g+est(i,j),p:n})}}}}
 if(!F)return null;const L=[];for(let n=F;n;n=n.p)L.unshift(n);
 // tira as voltinhas da grade: liga direto os pontos com chão contínuo entre eles
 const reto=(m,n)=>{const d=Math.hypot(n.i-m.i,n.j-m.j),k=Math.ceil(d*2);let z=m.z;for(let s=1;s<=k;s++){const w=(CEL.get(Math.round(m.i+(n.i-m.i)*s/k)*65536+Math.round(m.j+(n.j-m.j)*s/k))||[]).filter(w=>w-z<=18.5&&w-z>=-60).sort((a,b)=>Math.abs(a-z)-Math.abs(b-z))[0];if(w==null)return false;z=w}return Math.abs(z-n.z)<20};
 const O=[];let i=0;while(i<L.length-1){let j=Math.min(L.length-1,i+80);while(j>i+1&&!reto(L[i],L[j]))j--;O.push([L[j].i*16,L[j].j*16]);i=j}O.pop();O.push([b[0],b[1]]);return O}
// o caminho reto virou um que contorna; ou o jogador passa a terminar no lugar de onde solta a granada
function contorna(i,k){const j=S[i].j[k],R=rotaA(j.q,fim(j));if(!R)return aviso('Não achei caminho a pé até lá.');muda(()=>{j.c=lin(R)})}
function levaA(i,id){const g=S[i].g.find(g=>g.id===id),j=g&&S[i].j[g.j];if(!j)return;const R=rotaA(fim(j),g.de);if(!R)return aviso('Não achei caminho a pé até lá. Desenhe o caminho dele.');muda(()=>{j.c=lin([...j.c,...R])})}
let corr=le('estrategias_ver',{}).corr?1:0;const hora=t=>{const v=Math.round(corr?t:ROUND-t),a=Math.abs(v);return`${v<0?'-':''}${Math.floor(a/60)}:${String(a%60).padStart(2,'0')}`},nJ=k=>nomeJ(k)||(k[0]===e.lado?`Jogador ${k[1]}`:`${LADO[k[0]][0]} ${k[1]}`),nG=g=>g.nome||K[g.k],s1=v=>`${String(Math.round(v*10)/10).replace('.',',')} s`;
// quem anda para em cada lugar de onde joga: chega, leva um segundo para mirar (ou espera a hora marcada), solta e segue
function plano(){if(PL)return PL;const A={s:[],g:[],av:[],fim:0},av=(i,tx,x,b)=>A.av.push({i,tx,x,b});let T=0;
 S.forEach((p,i)=>{let t0=T;if(p.h!=null){const q=ROUND-p.h;if(q<T-.05)av(i,`O passo ${i+1} deveria começar em ${hora(q)}, mas o anterior só acaba em ${hora(T)}.`);t0=Math.max(T,q)}const J={};let F=t0+1;
  const joga=(g,k,sai)=>{const cai=sai+voo(g);A.g.push({g,i,k,sai,cai,fim:cai+(g.k==='fire'&&(k||e.lado)[0]==='C'?5.5:DURA[g.k])});F=Math.max(F,cai)};
  for(const k in p.j){const j=p.j[k],L=trilha(k,i),D=comp(L),v=RIT[j.v||'f'][1](k[0]),G=p.g.filter(g=>!g.ja&&g.j===k).map(g=>{const n=g.de&&noTrilho(L,g.de);if(n&&n[1]>130)av(i,`${nJ(k)} não passa pelo lugar de onde sai a ${g.nome||K[g.k]}.`,`l${i}.${g.id}`,'Levar até lá');return{g,s:n?n[0]:g.t!=null?null:D}}).sort((a,b)=>(a.s??1e9)-(b.s??1e9)||(a.g.t??-1)-(b.g.t??-1)||(a.g.id<b.g.id?-1:1)),R=[];let t=t0+(j.e||0),s=0;if(j.e)R.push([t0,t,0,0]);
   for(const n of G){if(n.s==null){joga(n.g,k,t0+n.g.t);continue}const c=t+(n.s-s)/v,q=n.g.t!=null?t0+n.g.t:null,sai=q==null?c+MIRA:Math.max(c,q);if(q!=null&&q<c-.05)av(i,`${nJ(k)} só chega ao lugar da ${K[n.g.k]} em ${hora(c)}, depois da hora marcada.`);if(c>t)R.push([t,c,s,n.s]);R.push([c,sai,n.s,n.s]);joga(n.g,k,sai);t=sai;s=n.s}
   const c=t+(D-s)/v;if(c>t)R.push([t,c,s,D]);J[k]={L,z:j.q[2],R,v:j.v||'f',chega:(R.findLast(r=>r[3]>r[2])||[0,c])[1],D};F=Math.max(F,c);if(D>1&&k[0]===e.lado&&parede(L))av(i,`O caminho do ${nJ(k)} atravessa uma parede, e o tempo sai menor.`,`c${i}.${k}`,'Contornar')}
  for(const g of p.g)if(g.ja){if(!A.g.some(n=>n.g.k===g.k&&igual(n.g.q,g.q)&&n.fim>t0))A.g.push({g,i,k:'',sai:t0,cai:t0,fim:t0+DURA[g.k],ja:1})}else if(!p.j[g.j])joga(g,'',t0+(g.t??.5));
  A.s.push({t0,t1:F,J});T=F});A.fim=T;
 if(T>ROUND+.05)av(S.length-1,`A jogada passa do fim do round em ${s1(T-ROUND)}.`);
 for(const n of A.g)if(n.g.k==='fire'&&!n.ja){const s=A.g.find(q=>q.g.k==='smoke'&&q.cai<=n.cai&&q.fim>n.cai&&q.g.q[2]===n.g.q[2]&&Math.hypot(q.g.q[0]-n.g.q[0],q.g.q[1]-n.g.q[1])<RAIO.smoke);if(s)av(n.i,`O fogo ${n.g.nome?`"${n.g.nome}" `:''}cai dentro de uma smoke e apaga.`)}
 for(const s of'TC')for(const i of J5){const L=A.g.filter(n=>n.k===s+i&&!n.ja);for(const k in K){const m=k==='flash'?2:1,q=L.filter(n=>n.g.k===k);if(q.length>m)av(q[m].i,`${nJ(s+i)} joga ${q.length} ${K[k]}s. No CS2 dá para levar ${m===1?'só uma':'duas'}.`)}if(L.length>4)av(L[4].i,`${nJ(s+i)} joga ${L.length} granadas. No CS2 dá para levar quatro.`)}
 return PL=A}
const passoEm=T=>{const L=plano().s;let i=L.length-1;while(i&&L[i].t0>T)i--;return i};
function naHora(k,T){const J=plano().s[play.i].J[k];if(!J)return S[play.i].j[k].q;let s=J.D;for(const[a,b,x,y]of J.R)if(T<b){s=T<=a?x:x+(y-x)*(T-a)/(b-a);break}return[...noArco(J.L,s),J.z]}

// ---------- assistir. play: T a hora, run andando ou parado para olhar, i o passo
let VX=[1,2,4].includes(le('estrategias_ver',{}).v)?le('estrategias_ver',{}).v:2;const verG=o=>poe('estrategias_ver',{...le('estrategias_ver',{}),...o});
function segue(){if(!play)return;const A=plano();play.T=Math.max(0,Math.min(A.fim,play.T));play.i=passoEm(play.T);const p=S[play.i],l=$('leg'),h=`<b>${rm?nomeR(rm)+', passo':'Passo'} ${play.i+1} de ${S.length}</b>${p.nota?'\n'+E(p.nota):''}`;l.hidden=false;if(l.innerHTML!==h)l.innerHTML=h;cursor();pede()}
function vaiT(T){cancelAnimationFrame(play&&play.r);const era=!!play;play={T,run:false,i:0};sel=null;segue();if(!era||hP!==estadoP())pinta();else pintaL()}
let hP='';const estadoP=()=>`${!!play},${!!play&&play.run}`;
// parado, o painel mostra o passo em que o relógio está
const segueP=()=>{pi=play.i;presenca()};
function pausa(){if(!play||!play.run)return;cancelAnimationFrame(play.r);play.run=false;segueP();pinta();pede()}
function toca(T,dele){const A=plano();if(T==null)T=play?play.T:pi>=S.length-1?0:A.s[pi].t0;if(T>=A.fim-.05)T=0;if(!dele&&vendo())manda({t:'play',p:S[passoEm(T)].id,T});cancelAnimationFrame(play&&play.r);sel=null;play={T,run:true,i:0};segue();pinta();let u=performance.now();const q=a=>{if(!play||!play.run)return;play.T+=Math.min(.1,Math.max(0,a-u)/1000)*VX;u=a;if(play.T>=plano().fim){play.T=plano().fim;segue();pausa();return}segue();play.r=requestAnimationFrame(q)};play.r=requestAnimationFrame(q)}
function para(){if(!play)return;cancelAnimationFrame(play.r);pi=Math.min(play.i,S.length-1);play=null;$('leg').hidden=true;presenca();pinta();pede()}

// ---------- linha do tempo, embaixo do mapa
let aberta=le('estrategias_ver',{}).lt??(innerWidth<=900||innerHeight>=700),hL='',FL=20,arL=null;
const pc=t=>(t/FL*100).toFixed(2)+'%';
function cursor(){const c=$('ltc');if(!c||!e)return;const T=play?play.T:plano().s[pi].t0;c.style.left=pc(T);const h=hora(T);if($('lth').textContent!==h)$('lth').textContent=h}
const perto1=matchMedia('(max-width:900px)'),lugarL=()=>{const l=$('lt');if(perto1.matches){if(l.parentNode!==$('side').parentNode)$('side').before(l)}else if(l.parentNode!==$('pe'))$('pe').append(l)};perto1.addEventListener('change',()=>{lugarL();pintaL()});
function pintaL(){lugarL();const l=$('lt'),on=!!e&&QD.on;l.hidden=!on;if(on){const A=plano();if(!arL)FL=Math.max(20,A.fim+Math.max(2,A.fim*.06));l.classList.toggle('ab',aberta);$('ltp').setAttribute('aria-label',play&&play.run?'Pausar':'Assistir');$('ltp').innerHTML=play&&play.run?SV('M8 5v14M16 5v14'):'<svg class="t" viewBox="0 0 24 24"><path d="M8 5l11 7-11 7z" fill="currentColor"/></svg>';$('ltv').textContent=VX+'x';$('lta').setAttribute('aria-expanded',aberta);
  const W=$('ltt').clientWidth||600,D=[5,10,15,30,60].find(d=>d/FL*W>=48)||60,iA=play?play.i:pi,eu=euJ();let r='';for(let t=0;t<=FL;t+=D)r+=`<em style="left:${pc(t)}">${hora(t)}</em>`;
  const gr=n=>`<button class="tg" tabindex="-1" data-tg="${n.g.id}" data-i="${n.i}" style="left:${pc(n.sai)};--c:${KC[n.g.k]}" title="${E(`${nG(n.g)}: solta ${hora(n.sai)}, cai ${hora(n.cai)}`)}">${ic(IG[n.g.k],14)}</button>`;
  let R='',N='';const ks=[...J5.map(i=>e.lado+i),...J5.map(i=>(e.lado==='T'?'C':'T')+i)].filter(k=>k[0]===e.lado?S.some(p=>p.j[k]):A.g.some(n=>n.k===k)||A.s.some(s=>s.J[k]&&s.J[k].D>1));
  if(aberta){for(const k of ks){N+=`<span class="${k===eu?'eu':''}" style="--k:${corJ(k)};--f:${tintaJ(k)}"><u>${k[1]}</u>${E(nomeJ(k)||(k===eu?'Você':''))}</span>`;R+=`<div class="ln${k===eu?' eu':''}" style="--k:${corJ(k)}">${A.s.map((s,i)=>s.J[k]?s.J[k].R.map(([a,b,x,y],n)=>b-a<.02?'':`<i class="${y>x?s.J[k].v==='d'?'mv dv':'mv':'es'}" data-tm="${k}" data-i="${i}" style="left:${pc(a)};width:${pc(b-a)}"></i>`).join(''):'').join('')}${A.g.filter(n=>n.k===k&&!n.ja).map(n=>`<s style="left:${pc(n.sai)};width:${pc(n.cai-n.sai)};--c:${KC[n.g.k]}"></s>${gr(n)}`).join('')}</div>`}
   const solta=A.g.filter(n=>!n.k&&!n.ja);if(solta.length){N+='<span class="mut">Sem dono</span>';R+=`<div class="ln">${solta.map(gr).join('')}</div>`}
   // o que está valendo no chão: smokes e fogos, em até quatro linhas
   const fx=[],V=A.g.filter(n=>RAIO[n.g.k]).sort((a,b)=>a.cai-b.cai);for(const n of V){let f=fx.find(f=>f.at(-1).fim<=n.cai);if(!f){if(fx.length>3)continue;fx.push(f=[])}f.push(n)}if(fx.length){N+=`<span class="mut" style="height:${fx.length*15}px">No chão</span>`;R+=fx.map(f=>`<div class="fx">${f.map(n=>`<b style="left:${pc(n.cai)};width:${pc(Math.min(FL,n.fim)-n.cai)};--c:${KC[n.g.k]}" title="${E(`${nG(n.g)}: de ${hora(n.cai)} a ${hora(n.fim)}`)}"><span>${E(nG(n.g).replace(/^[^:]+: /,''))}</span></b>`).join('')}</div>`).join('')}}
  const h=`<div class="rg">${r}</div>${A.s.map((s,i)=>`<div class="ps${i===iA?' on':''}" style="left:${pc(s.t0)};width:${pc(s.t1-s.t0)}"></div><button class="pn${i===iA?' on':''}${S[i].h!=null?' fx1':''}" tabindex="-1" data-th="${i}" style="left:${pc(s.t0)}" title="Passo ${i+1}, começa em ${hora(s.t0)}">${i+1}</button>`).join('')}${aberta?'':A.g.filter(n=>!n.ja).map(n=>`<s class="pt" style="left:${pc(n.sai)};--c:${KC[n.g.k]}"></s>`).join('')}${R}<div id="ltc"></div>`;
  if(h+N!==hL){hL=h+N;$('ltt').innerHTML=h;$('ltn').innerHTML=N}cursor()}
 QD.altura(on&&!perto1.matches?l.offsetHeight+8:0)}
// arrastar: a granada muda de hora, a barra de alguém muda a espera, o número do passo muda quando ele começa; o resto leva o relógio
$('ltt').addEventListener('pointerdown',ev=>{if(ev.button>0||!e)return;ev.preventDefault();const t=ev.target,q=t.closest('[data-tg],[data-tm],[data-th]'),d=q?q.dataset:{},r=$('ltt').getBoundingClientRect(),A=plano();$('ltt').setPointerCapture(ev.pointerId);
 arL={x:ev.clientX,r,d:d.tg?'g':d.tm?'m':d.th?'h':'t',i:+(d.i??d.th??0),id:d.tg||d.tm||''};if(play&&play.run)pausa();if(arL.d==='t'){vaiT((ev.clientX-r.left)/r.width*FL);return}const p=S[arL.i];arL.p=p.id;arL.t0=A.s[arL.i].t0;arL.v=arL.d==='g'?(A.g.find(n=>n.g.id===arL.id&&n.i===arL.i)?.sai??arL.t0)-arL.t0:arL.d==='m'?p.j[arL.id].e||0:arL.t0});
$('ltt').addEventListener('pointermove',ev=>{const g=arL;if(!g)return;if(g.d==='t')return vaiT(Math.max(0,(ev.clientX-g.r.left)/g.r.width*FL));if(!g.a){if(Math.abs(ev.clientX-g.x)<4)return;g.a=comeca()}
 const p=e.p.find(p=>p.id===g.p),v=g.v+(ev.clientX-g.x)/g.r.width*FL;if(!p){arL=null;U=null;return}if(g.d==='h'){if(g.i)p.h=seg(Math.round(2*(ROUND-v))/2,ROUND)}else if(g.d==='m'){if(p.j[g.id]){const w=seg(v,60);if(w)p.j[g.id].e=w;else delete p.j[g.id].e}}else{const o=p.g.find(o=>o.id===g.id);if(o)o.t=seg(v,ROUND)}PL=null;pintaL();pede()});
const soltaL=ev=>{const g=arL;if(!g)return;arL=null;if(g.a){if(g.d==='h'){const p=e.p.find(p=>p.id===g.p),i=S.indexOf(p);/* encostou no fim do anterior: volta a começar sozinho */if(p&&i>0&&ROUND-p.h<=plano().s[i-1].t1+.3)p.h=null}fecha(g.a);return}if(g.d==='t'){if(play){segueP();pinta()}return}irPasso(g.i);if(g.d==='g')sel={t:'g',i:g.id};else if(g.d==='m')sel={t:'j',k:g.id};const o=alvo();if(o&&o.q&&MP.low)lvl=o.q[2];pintaS();pede()};
$('ltt').addEventListener('pointerup',soltaL);$('ltt').addEventListener('pointercancel',soltaL);
$('ltp').onclick=()=>play&&play.run?pausa():toca();$('ltv').onclick=()=>{VX=VX===1?2:VX===2?4:1;verG({v:VX});pintaL()};$('lta').onclick=()=>{aberta=!aberta;verG({lt:aberta});pintaL()};
new ResizeObserver(()=>{if(e&&QD.on)pintaL()}).observe($('ltt'));

// ---------- painel dos tempos do passo
function tempos(){const p=P(),A=plano(),s=A.s[pi],n2=(x,l,b)=>`<span class="mm"><button data-x="${x}-" aria-label="${E(l)}: menos">−</button><b>${b}</b><button data-x="${x}+" aria-label="${E(l)}: mais">+</button></span>`,G=A.g.filter(n=>n.i===pi&&!n.ja).sort((a,b)=>a.sai-b.sai),/* parado e sem granada, ritmo e espera não mudam nada */ks=ordem(p.j).reverse().filter(k=>s.J[k].D>1||p.j[k].e||G.some(n=>n.k===k)).sort((a,b)=>(b[0]===e.lado)-(a[0]===e.lado)||(a<b?-1:1)),V=A.av;
 return`${V.length?`<ul class="av">${V.slice(0,6).map(a=>`<li><button data-x="ir${a.i}">${E(a.tx)}</button>${a.x?`<button class="cn" data-x="${a.x}">${a.b}</button>`:''}</li>`).join('')}</ul>`:''}<div class="tp"><span class="nn">Começa${p.h==null&&pi?`<small>quando o ${pi} acaba</small>`:p.h!=null?'<small>hora marcada</small>':''}</span>${p.h!=null?'<button data-x="hA">Soltar</button>':''}${pi?n2('h','Começo do passo',hora(s.t0)):`<b>${hora(0)}</b>`}</div>
 ${ks.map(k=>{const J=s.J[k],w=p.j[k].e||0;return`<div class="tp" style="--k:${corJ(k)};--f:${tintaJ(k)}"><u>${k[1]}</u><span class="nn"><select data-x="v${k}" aria-label="Ritmo do ${E(nJ(k))}">${Object.keys(RIT).map(r=>`<option value="${r}"${r===J.v?' selected':''}>${RIT[r][0]}</option>`).join('')}</select><small>${J.D>1?`chega em ${hora(J.chega)}`:'parado aqui'}</small></span>${n2('e'+k,`Espera do ${nJ(k)}`,w?`${s1(w)}`:'0 s')}</div>`}).join('')}
 ${ks.length?'<p class="mut mi">O número ao lado é quanto ele espera antes de sair.</p>':G.length?'':'<p class="mut mi">Desenhe o caminho de um jogador e o tempo dele aparece aqui.</p>'}${G.map(n=>`<div class="tp gg">${ic(IG[n.g.k],20,KC[n.g.k])}<span class="nn"><strong>${E(nG(n.g))}</strong><small>cai em ${hora(n.cai)}${n.g.s?'':', voo estimado'}</small></span>${n2('t'+n.g.id,nG(n.g),hora(n.sai))}<span class="qm"><select data-x="j${n.g.id}" aria-label="Quem joga">${['',...J5.map(i=>e.lado+i),...J5.map(i=>(e.lado==='T'?'C':'T')+i).filter(k=>p.j[k])].filter(k=>!k||p.j[k]||k===n.g.j).map(k=>`<option value="${k}"${k===n.g.j?' selected':''}>${k?E(nJ(k)):'Quem joga?'}</option>`).join('')}</select>${n.g.t!=null?`<button data-x="a${n.g.id}">Soltar quando chegar</button>`:''}</span></div>`).join('')}${G.length>1?'<button class="g" data-x="juntas" style="margin-top:6px">Fazer todas caírem juntas</button>':''}`}
function mexeT(x){const m=/^(h|e|t)(\w*)([+-])$/.exec(x);if(x.startsWith('ir'))return irPasso(+x.slice(2));const y=/^([lc])(\d+)\.(\w+)$/.exec(x);if(y)return(y[1]==='l'?levaA:contorna)(+y[2],y[3]);if(x==='hA')return muda(()=>{P().h=null});if(x==='juntas')return juntas();if(x[0]==='a')return muda(()=>{const g=P().g.find(g=>g.id===x.slice(1));if(g)g.t=null});if(!m)return;const d=m[3]==='+'?1:-1,s=plano().s[pi],p=P();
 // no relógio do round, mais tarde é um número menor: o + deixa sempre para mais tarde
 if(m[1]==='h')muda(()=>{const v=ROUND-s.t0-d;p.h=v>=ROUND-plano().s[pi-1].t1-.01&&d<0?null:seg(Math.floor(v),ROUND)});else if(m[1]==='e'){const j=p.j[m[2]];if(j)muda(()=>{const v=seg((j.e||0)+d*.5,60);if(v)j.e=v;else delete j.e})}
 else{const n=plano().g.find(n=>n.g.id===m[2]&&n.i===pi);if(n)muda(()=>{n.g.t=seg(n.sai-s.t0+d*.5,ROUND)})}}
// a que demora mais a cair manda; as outras esperam a hora. Duas da mesma pessoa saem uma depois da outra, então refaz a conta algumas vezes
function juntas(){muda(()=>{const p=P();for(let v=0;v<6;v++){PL=null;const A=plano(),G=A.g.filter(n=>n.i===pi&&!n.ja),m=Math.max(...G.map(n=>n.cai)),t0=A.s[pi].t0;if(G.every(n=>m-n.cai<.06))break;for(const n of G)n.g.t=seg(Math.ceil((m-voo(n.g)-t0)*10-1e-6)/10,ROUND)}PL=null});const G=plano().g.filter(n=>n.i===pi&&!n.ja),c=G.map(n=>n.cai);aviso(Math.max(...c)-Math.min(...c)<.25?`Todas caem em ${hora(c[0])}.`:'A mesma pessoa joga mais de uma, então não dá para todas caírem juntas. Deixei o mais perto possível.')}

// ---------- roteiro: a mesma jogada em frases, de todos ou de um só
const euJ=()=>{const v=D&&le('estrategias_eu',{})[D.id];return/^[TC][1-5]$/.test(v||'')?v:''};let rot='';
const ondeE=q=>{const l=lvl;if(MP.low)lvl=q[2];try{const z=chao(q[0],q[1],3),n=lugar([q[0],q[1],z??0]);return n==='ponto escolhido'?'':n}finally{lvl=l}};
function roteiro(k){const A=plano(),O=[];S.forEach((p,i)=>{const s=A.s[i],l=[];if(p.nota)O.push({c:`Passo ${i+1}: ${p.nota.replace(/\s+/g,' ').trim()}`});for(const q in p.j)if(q[0]===e.lado&&(!k||q===k)){const J=s.J[q],nm=k?'':nJ(q)+' ',d=ondeE(fim(p.j[q]));if(J.D>1){const m=J.R.find(r=>r[3]>r[2]);l.push([m?m[0]:s.t0,`${nm}${J.v==='d'?'vai devagar':'corre'}${d?` para ${d}`:''} e chega em ${hora(J.chega)}`])}else if(k&&!p.g.some(g=>g.j===q&&!g.ja))l.push([s.t0,`segura${d?` em ${d}`:' a posição'}`])}
  for(const n of A.g)if(n.i===i&&!n.ja&&(!k||n.k===k)&&(!n.k||n.k[0]===e.lado)){const d=n.g.nome||(ondeE(n.g.q)?`${K[n.g.k]} em ${ondeE(n.g.q)}`:K[n.g.k]);l.push([n.sai,`${k?'':(n.k?nJ(n.k)+' ':'alguém ')}joga ${d}, cai em ${hora(n.cai)}`])}
  l.sort((a,b)=>a[0]-b[0]);for(const[t,x]of l)O.push({t:hora(t),x})});return O}
function pintaR(){const el=$('rot');if(!el||!e)return;const eu=euJ(),k=rot==='todos'?'':S.some(p=>p.j[rot])?rot:S.some(p=>p.j[eu])?eu:'',ks=J5.map(i=>e.lado+i).filter(k=>S.some(p=>p.j[k])),O=roteiro(k);
 const h=`<div class="chips"><button data-x="rtodos" aria-pressed="${!k}">Todos</button>${ks.map(q=>`<button data-x="r${q}" aria-pressed="${q===k}">${E(nomeJ(q)||q[1])}${q===eu?' (você)':''}</button>`).join('')}</div><ol class="ro">${O.map(o=>o.c?`<li class="c">${E(o.c)}</li>`:`<li><b>${o.t}</b><span>${E(o.x)}</span></li>`).join('')||'<li class="c">Desenhe um caminho ou ponha uma granada.</li>'}</ol><div class="row"><button data-x="copiaR">Copiar ${k?`o de ${E(nomeJ(k)||'jogador '+k[1])}`:'o de todos'}</button>${k?`<button data-x="eu${k}" aria-pressed="${k===eu}">${k===eu?'Não sou eu':'Este sou eu'}</button>`:''}</div>`;el.dataset.k=k;if(el.dataset.h!==h){el.dataset.h=h;const f=el.contains(ativo())&&ativo().dataset.x;el.innerHTML=h;if(f)el.querySelector(`[data-x="${f}"]`)?.focus({preventScroll:true})}}
async function copiaR(){const k=$('rot').dataset.k||'',t=`${e.nome}, ${nomeM(MAPA)}${rm?`, ${nomeR(rm)}${e.r[rm].n?` (${e.r[rm].n})`:''}`:''}${k?`, ${nJ(k)}`:''}\n`+roteiro(k).map(o=>o.c||`${o.t} ${o.x}`).join('\n');try{await navigator.clipboard.writeText(t);aviso('Roteiro copiado. É só colar na conversa do time.')}catch(x){aviso('Não consegui copiar o roteiro.')}}
function souEu(k){const o=le('estrategias_eu',{});if(o[D.id]===k)delete o[D.id];else o[D.id]=k;poe('estrategias_eu',o);presenca();pinta()}

// ---------- treinar no 3D: as granadas com lineup, a partir do passo aberto, viram uma execução
function treina(sala){const A=plano(),t0=A.s[pi].t0,G=A.g.filter(n=>n.i>=pi&&!n.ja).sort((a,b)=>a.sai-b.sai),B=[];let sem=0,resto=0;for(const n of G){const l=n.g.l&&leLink(n.g.l);if(!l||l.m!==MAPA){sem++;continue}if(B.length>=MAXG||n.sai-t0>30){resto++;continue}B.push({e:l.e,t:+(n.sai-t0).toFixed(2),k:n.k})}
 if(!B.length)return aviso(sem?'Nenhuma granada daqui para a frente tem lineup. Clique num jogador e em Achar granada daqui.':'Ponha uma granada com lineup neste passo antes de treinar.');
 const X={nome:`${e.nome.slice(0,44)}, passo ${pi+1}`,g:B.map(({e,t})=>({e,t}))},f=[sem?`${pl(sem,'granada sem lineup ficou','granadas sem lineup ficaram')} de fora`:'',resto?`${pl(resto,'granada fica','granadas ficam')} para outra rodada: treine a partir do passo delas`:''].filter(Boolean).join('. ');
 if(!sala){assisteX(X);if(f)aviso(f+'.');return}if(!SALA.on){SALA.abreD();return aviso('Abra a sala, vale até sozinho, e clique em Treinar na sala de novo.')}
 // cada pessoa com o jogador que escolheu em "Este sou eu"; quem não escolheu fica com os que sobraram
 const V=[SALA.eu,...gente().map(p=>p.id)].sort(),dono={},eu=euJ();if(eu)dono[eu]=SALA.eu;for(const[l,a]of AM)if(a.j&&V.includes(l)&&!dono[a.j])dono[a.j]=l;const L=V.filter(l=>!Object.values(dono).includes(l)),R=L.length?L:V;let n=0;for(const k of[...new Set(B.map(b=>b.k))].sort())if(!dono[k])dono[k]=R[n++%R.length];
 EQP.monta(X,B.map(b=>dono[b.k]));if(f)aviso(f+'.')}

// ---------- ponteiro
const dl=(p,a,b)=>{const X=b[0]-a[0],Y=b[1]-a[1],u=Math.max(0,Math.min(1,((p[0]-a[0])*X+(p[1]-a[1])*Y)/(X*X+Y*Y||1)));return Math.hypot(p[0]-a[0]-u*X,p[1]-a[1]-u*Y)},perto=(L,p)=>{let m=1e9;for(let i=1;i<L.length;i++)m=Math.min(m,dl(p,T2(...L[i-1]),T2(...L[i])));return m};
// tira os pontos que não mudam a forma, para o link ficar curto
function enxuga(L,t){if(L.length<3)return L;let m=0,j=0;for(let i=1;i<L.length-1;i++){const d=dl(L[i],L[0],L[L.length-1]);if(d>m){m=d;j=i}}return m<=t?[L[0],L[L.length-1]]:[...enxuga(L.slice(0,j+1),t).slice(0,-1),...enxuga(L.slice(j),t)]}
function acha(a,b,so){const s=e&&achaE(a,b,so);if(s||so||play)return s||null;let m=null,d=toque?26:18;for(const o of BN()){const[X,Y]=T2(...o.p),h=Math.hypot(X-a,Y-b);if(h<d){d=h;m={t:'b',b:o}}}return m}
function achaE(a,b,so){const p=P(),h=q=>{const[X,Y]=T2(q[0],q[1]);return Math.hypot(X-a,Y-b)},f=toque?10:4,V=n=>!MP.low||n===lvl;let m=null,d=RJ()+f;for(const k in p.j)if(V(p.j[k].q[2])&&h(p.j[k].q)<d){d=h(p.j[k].q);m={t:'j',k}}if(m||so)return m;
 x.font='600 14px Figtree,sans-serif';for(let i=p.t.length-1;i>=0;i--){const o=p.t[i],[X,Y]=T2(o.q[0],o.q[1]);if(V(o.q[2])&&Math.abs(Y-b)<12+f&&Math.abs(X-a)<x.measureText(o.s||'Texto').width/2+8+f)return{t:'t',i:o.id}}
 d=14+f;p.g.forEach(g=>{if(V(g.q[2])&&h(g.q)<d){d=h(g.q);m={t:'g',i:g.id}}if(g.de&&V(g.de[2])&&h(g.de)<Math.min(d,8+f)){d=h(g.de);m={t:'g',i:g.id,de:1}}});if(m)return m;
 d=5+f;p.d.forEach(r=>{const v=V(r.n)?perto(r.c,[a,b]):1e9;if(v<d){d=v;m={t:'d',i:r.id}}});for(const k in p.j){const j=p.j[k],v=j.c.length&&V(j.q[2])?perto([j.q,...j.c],[a,b]):1e9;if(v<d){d=v;m={t:'j',k,c:1}}}return m}
let gesto=null,toque=false;const onde=ev=>{const r=cv.getBoundingClientRect();return[ev.clientX-r.left,ev.clientY-r.top]};
// desistiu no meio: devolve só o que este gesto mexeu
function larga(){const g=gesto;gesto=null;if(g&&g.t==='arr'){sobe();const u=U;U=null;if(u&&Object.keys(u).length){const F={...D.F};for(const k in u)if(u[k]==null)delete F[k];else F[k]=u[k];const q=monta(F,D.id);if(q){troca(q);sobe()}}pinta()}pede()}
let sT=0;const aoVivo=()=>{if(!junto()||C!==D||sT)return;sT=setTimeout(()=>{sT=0;if(gesto&&gesto.t==='arr')sobe()},60)};
let dedo=null;const fora=(q,f)=>box.addEventListener(q,ev=>{if(ev.target===cv&&f(ev)){ev.stopPropagation()}},true),box=document.getElementById('box');
// true: o clique é do quadro. false: segue para o mapa dos Lineups, que move, aproxima e abre os ícones de granada
fora('pointerdown',ev=>{if(!QD.on)return false;const p=onde(ev);toque=ev.pointerType!=='mouse';if(document.activeElement!==cv)cv.focus({preventScroll:true});if(play){para();return false}
 // o segundo dedo vira pinça: o primeiro passa para o mapa
 if(dedo!=null){larga();ptr.set(dedo,uD);dedo=null;return false}if(ptr.size||ev.button>0||!W)return false;const m=M(...p);
 if(fer==='mover'){const s=acha(...p);if(!s){vazioC=p;return false}sel=s;gesto=s.t==='b'?{t:'bon',i:p,m,o:[...s.b.p]}:{t:'arr',i:p,m,s,a:comeca(),o:copia(alvo())};pintaS()}
 else if(!e)return false;
 else if(fer==='risco'){const s=acha(...p,true),j=s&&P().j[s.k];
  // continuar pela ponta de um caminho que já existe
  let k=j?s.k:null,r=j?[P2(j.q)]:[m];if(!j)for(const q in P().j){const o=P().j[q];if(o.c.length&&(!MP.low||o.q[2]===lvl)){const f=T2(...fim(o));if(Math.hypot(f[0]-p[0],f[1]-p[1])<(toque?20:12)){k=q;r=[P2(o.q),...copia(o.c)]}}}gesto={t:'risco',i:p,u:p,k,r}}
 else if(fer==='gran'){const s=acha(...p,true);let k=s&&s.k,r=s&&P2(P().j[k].q);/* da ponta do caminho também: ele anda e joga de lá */if(!s)for(const v in P().j){const o=P().j[v];if(o.c.length&&(!MP.low||o.q[2]===lvl)){const f=T2(...fim(o));if(Math.hypot(f[0]-p[0],f[1]-p[1])<(toque?20:12)){k=v;r=P2(fim(o))}}}gesto={t:'gran',i:p,k,r:[r||m,m]}}
 else gesto={t:'texto',i:p};dedo=ev.pointerId;uD=p;cv.setPointerCapture(dedo);pede();return true});
let uD=null,vazioC=null;
fora('pointermove',ev=>{if(!QD.on)return false;const p=onde(ev);presenca(p,false);if(dedo!==ev.pointerId){if(!ptr.size&&!play&&fer==='mover'&&ev.pointerType==='mouse'){toque=false;cv.style.cursor=acha(...p)?'pointer':''}return false}const g=gesto;uD=p;if(!g)return true;
 if(!g.mexeu&&Math.hypot(p[0]-g.i[0],p[1]-g.i[1])<(toque?7:4))return true;g.mexeu=true;
 const m=M(...p);if(g.t==='bon'){const b=sel&&sel.b;if(!b||!BN().includes(b)){gesto=null;return true}if(trB(b))return true;const X=g.o[0]+m[0]-g.m[0],Y=g.o[1]+m[1]-g.m[1],z=chao(X,Y,3);if(z!=null)b.p=[X,Y,z+.05].map(v=>+v.toFixed(2))}else if(g.t==='arr'){if(!alvo()){gesto=U=null;pede();return true}const X=m[0]-g.m[0],Y=m[1]-g.m[1],o=alvo(),v=q=>[q[0]+X,q[1]+Y];if(g.s.t==='d')o.c=g.o.c.map(v);else if(g.s.de)o.de=[...v(g.o.de),g.o.de[2]];else if(!g.s.c){o.q=[...v(g.o.q),g.o.q[2]];if(g.s.t==='g'){if(o.l){o.l='';o.nome=''}o.ja=0;o.s=0}}
  // a origem mexida deixa de ser a do lineup salvo
  if(g.s.t==='g'&&g.s.de){o.l='';o.nome='';o.s=0}PL=null;aoVivo()}
 else if(g.t==='risco'){if(Math.hypot(p[0]-g.u[0],p[1]-g.u[1])>=3){g.r.push(m);g.u=p}}else if(g.t==='gran')g.r[1]=m;pede();return true});
const solto=ev=>{if(dedo!==ev.pointerId){if(QD.on&&vazioC){const p=onde(ev);if(sel&&Math.hypot(p[0]-vazioC[0],p[1]-vazioC[1])<6){sel=null;pintaS();pede()}vazioC=null}return false}dedo=null;const g=gesto,p=onde(ev);if(ev.type==='pointercancel'){larga();return true}if(!g)return true;gesto=null;
 if(g.t==='bon'){if(g.mexeu){if(trB(sel.b))aviso('Este boneco repete um movimento gravado. Tire o movimento em Bonecos para mudar ele de lugar.');else{mexeB();mostra()}}}
 else if(g.t==='arr'){if(g.mexeu)fecha(g.a);else U=null}
 else if(g.t==='risco'){if(g.mexeu&&g.r.length>1){const c=enxuga(g.r,1.5/esc()*MP.s).slice(0,400);if(g.k)muda(()=>{const j=P().j[g.k];j.c=c.slice(1)});else if(!cheio('d'))muda(()=>{P().d.push({id:novoId(),n:lvl,c})})}}
 else if(g.t==='gran'){if(!cheio('g'))muda(()=>{P().g.push({id:novoId(),k:gk,q:[...(g.mexeu?g.r[1]:M(...p)),lvl],de:g.mexeu?[...g.r[0],lvl]:null,nome:'',l:'',ja:0,j:g.k||(g.mexeu?pertoDe([...g.r[0],lvl]):''),t:null,s:0})})}
 else if(g.t==='texto'&&!g.mexeu&&!cheio('t')){const a=comeca(),id=novoId();P().t.push({id,q:[...M(...p),lvl],s:'Texto'});ferramenta('mover');sel={t:'t',i:id};fecha(a);const c=$('sb').querySelector('input');c.focus();c.select()}pede();return true};
fora('pointerup',solto);fora('pointercancel',solto);cv.addEventListener('pointerleave',()=>presenca());
function tecla(ev){const al=ev.composedPath()[0];if(!al.matches||al.matches('input,textarea,select')||document.querySelector('dialog[open]'))return;const k=ev.key.toLowerCase(),c=ev.ctrlKey||ev.metaKey;if(gesto)return;
 if(k==='l'&&!c&&!ev.altKey){irLineup();return}if(c&&(k==='z'||k==='y')){ev.preventDefault();k==='y'||ev.shiftKey?volta(refeito,feito):volta(feito,refeito);return}if(c||ev.altKey)return;
 if(k===' '&&e&&!al.closest('button,summary,a')){ev.preventDefault();play&&play.run?pausa():toca();return}if(play&&(k==='arrowleft'||k==='arrowright')){ev.preventDefault();vaiT(play.T+(k==='arrowleft'?-.5:.5));return}if(k==='escape'){if(play)para();else if(sel){sel=null;pintaS();pede()}else ferramenta('mover');return}if(play)return;
 const f={v:'mover',d:'risco',g:'gran',t:'texto'}[k];if(f)return usa(f);
 if((k==='delete'||k==='backspace')&&sel){ev.preventDefault();tira();return}
 const s={arrowleft:[-1,0],arrowright:[1,0],arrowup:[0,1],arrowdown:[0,-1]}[k];if(s&&sel&&sel.t!=='b'&&al===cv){ev.preventDefault();const o=alvo(),n=ev.shiftKey?80:16;muda(()=>{if(sel.t==='d')o.c=o.c.map(q=>[q[0]+s[0]*n,q[1]+s[1]*n]);else{o.q=[o.q[0]+s[0]*n,o.q[1]+s[1]*n,o.q[2]];if(sel.t==='g'){o.l='';o.nome='';o.ja=0;o.s=0}}})}}
// no passo 0 as teclas dos Lineups ficam quietas, fora as do zoom
for(const h of[QB,QS])h.addEventListener('keydown',ev=>{if(QD.on)tecla(ev);ev.stopPropagation()});addEventListener('keydown',ev=>{const c=ev.composedPath();if(!QD.on||/^[0+-]$/.test(ev.key)||c.includes(QB)||c.includes(QS)||document.querySelector('dialog[open]')||!document.getElementById('per').hidden)return;tecla(ev);ev.stopImmediatePropagation()},true);
// outra aba mexeu: atualiza a lista; a estratégia aberta aqui continua como está
addEventListener('storage',ev=>{if(ev.key==='estrategias'){EST=leEst();if(!e)pinta()}else if(ev.key==='salvas'||ev.key==='listas')pintaG()});
// os Lineups redesenharam o painel deles: acompanha a troca de passo
let era=null;function mostrou(){const on=QD.on;if(!on&&passo>0)uP=passo===4?1:passo;if(on!==era){era=on;if(!on){para();guardaJa();if(gesto){larga();dedo=null}sel=null;fer='mover'}presenca();if(on&&!e)EST=leEst();pinta()}else pintaS();pintaL()}
// um lineup achado entra no passo aberto
function poeL1(s){const g=dosLineups(s);if(!g||!e)return;if(!P().g.some(o=>o.l===g.l)){if(cheio('g'))return;muda(()=>{const{ls,...o}=g;P().g.push({...o,j:pertoDe(o.de),id:novoId()})})}if(vista==='3d')aviso(`Entrou no passo ${pi+1} de ${e.nome}.`);else{vaiPasso(0);lvl=g.q[2];pede();aviso(`Entrou no passo ${pi+1} de ${e.nome}.`)}}
ferramenta('mover');
// teclas trocadas (teclas.js): o nome certo na dica de cada botão
const dicaT=()=>{for(const[f,t]of[['mover','V'],['risco','D'],['gran','G'],['texto','T'],['lineup','L']]){const b=$('fe').querySelector(`[data-f=${f}]`);b.title=b.title.replace(/\(.*\)$/,()=>`(${BIND.t('quadro',t)})`)}};dicaT();addEventListener('teclas',dicaT);
return{mapa,sala,desenha,leLinkQ,mostrou,poe:poeL1,abre:q=>abre(q,EST.some(o=>o.id===q.id&&iguais(chato(o),chato(q)))?q.id:null),get usa(){return fer!=='mover'||!!gesto||!!play},get e(){return e},get D(){return D},get C(){return C},/* só para os testes */ev:location.hostname==='localhost'?s=>eval(s):null};
