// Quadro de estratégias no mapa 2D. Uma estratégia tem passos; cada passo guarda onde os jogadores começam, o caminho deles, granadas, riscos e textos.
// Tudo em coordenadas do CS2, no localStorage 'estrategias' ({mapa:[estratégia]}). As granadas salvas vêm de 'salvas' e 'listas', dos Lineups.
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),pl=(n,a,b)=>`${n} ${n===1?a:b}`;
const le=(k,v)=>{try{return JSON.parse(localStorage.getItem(k))||v}catch(e){return v}},poe=(k,v)=>{try{localStorage.setItem(k,typeof v==='string'?v:JSON.stringify(v));return true}catch(e){return false}},copia=o=>JSON.parse(JSON.stringify(o));
const nomeM=m=>m.slice(3).replace(/^./,c=>c.toUpperCase()),ic=(q,al,cor)=>`<svg class="ig" aria-hidden="true" width="${Math.round(ICONES[q][0]*al/32)}" height="${al}" viewBox="0 0 ${ICONES[q][0]} 32"${cor?` style="color:${cor}"`:''}><path d="${ICONES[q][1]}"/></svg>`;
const K={smoke:'Smoke',flash:'Bang',fire:'Molotov',he:'HE'},IG={smoke:'smokegrenade',flash:'flashbang',fire:'molotov',he:'hegrenade'},KC={smoke:'#fff',flash:'#ffe25a',fire:'#ff7a3a',he:'#96e646'},RAIO={smoke:144,fire:120,flash:0,he:0};
// as cinco cores de companheiro do CS2 no seu time; o adversário inteiro com a cor do lado
const COR5=['#f2e14a','#b77cf0','#3fc48a','#6db7ff','#ff9a3d'],LADO={T:['TR','#f0562a'],C:['CT','#2a7fe0']},J5=[1,2,3,4,5];
const MAXP=20,MAXI=60,VEL=500;
let MAPA='',MP=null,BM=[],EST=[],e=null,rec=false,pi=0,lvl=0,fer='mover',gk='smoke',sel=null,feito=[],refeito=[],aba='minhas',lista='',ML=null,nC=0,play=null;
let toT=0;function aviso(t,f,r='Desfazer'){$('tx').textContent=t;$('tu').hidden=!f;$('tu').textContent=r;$('tu').onclick=()=>{$('toast').classList.remove('on');f()};$('toast').classList.add('on');clearTimeout(toT);toT=setTimeout(()=>$('toast').classList.remove('on'),f?7000:4000)}

// ---------- o que entra de fora (link, navegador) passa por aqui; o que não presta é jogado fora
const N=v=>{v=Math.round(+v);if(!Number.isFinite(v)||Math.abs(v)>2e4)throw 0;return v},P2=q=>[N(q[0]),N(q[1])],P3=q=>[N(q[0]),N(q[1]),q[2]?1:0],T=(s,n)=>String(s??'').slice(0,n),lin=L=>L.slice(0,400).map(P2),L=(v,n)=>Array.isArray(v)?v.slice(0,n):[];
const novoId=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,7);
function limpa(o){try{const n={},p=L(o.p,MAXP).map(q=>{const j={};for(const s of'TC')for(const i of J5){const v=q.j&&q.j[s+i];if(v)j[s+i]={q:P3(v.q),c:lin(L(v.c,400))}}
 return{nota:T(q.nota,600),j,g:L(q.g,MAXI).filter(g=>K[g.k]).map(g=>({k:g.k,q:P3(g.q),de:g.de?P3(g.de):null,nome:T(g.nome,90),l:/^[\w-]{1,3000}$/.test(g.l||'')?g.l:'',ja:g.ja?1:0})),d:L(q.d,MAXI).map(d=>({n:d.n?1:0,c:lin(d.c)})).filter(d=>d.c.length>1),t:L(q.t,MAXI).map(t=>({q:P3(t.q),s:T(t.s,80)}))}});
 if(!p.length)return null;for(const s of'TC')for(const i of J5){const v=T(o.nomes&&o.nomes[s+i],16).trim();if(v)n[s+i]=v}
 return{id:/^\w{1,24}$/.test(o.id||'')?o.id:novoId(),nome:T(o.nome,60)||'Estratégia',lado:o.lado==='C'?'C':'T',nomes:n,p}}catch(x){return null}}
const leEst=()=>L(le('estrategias',{})[MAPA],500).map(limpa).filter(Boolean);
// outra aba pode ter gravado: lê de novo e troca só esta
function grava(f){const t=le('estrategias',{}),A=L(t[MAPA],500);t[MAPA]=f(A);const ok=poe('estrategias',t);if(ok)EST=leEst();else aviso('Não consegui salvar: a memória deste navegador está cheia.');return ok}
const guarda=()=>{if(!rec&&e)grava(A=>{const i=A.findIndex(q=>q.id===e.id);if(i<0)A.unshift(e);else A[i]=e;return A})};

// ---------- mudar: guarda o antes para desfazer. Se o fim do caminho de alguém muda, o começo dele no passo seguinte vai junto
const fim=j=>j.c.length?[...j.c[j.c.length-1],j.q[2]]:j.q,P=()=>e.p[pi],igual=(a,b)=>a[0]===b[0]&&a[1]===b[1]&&a[2]===b[2];
function encadeia(a){for(let i=0;i+1<e.p.length;i++)for(const k in e.p[i].j){const x=a.p[i]&&a.p[i].j[k],y=a.p[i+1]&&a.p[i+1].j[k],z=e.p[i+1].j[k];if(x&&y&&z&&igual(fim(x),y.q)&&igual(y.q,z.q)&&!igual(fim(e.p[i].j[k]),z.q))z.q=[...fim(e.p[i].j[k])]}}
function fecha(antes){const a=JSON.parse(antes);if(a.p.length===e.p.length)encadeia(a);if(JSON.stringify(e)===antes)return;feito.push([antes,pi]);if(feito.length>100)feito.shift();refeito=[];guarda();pinta();pede()}
function muda(f){const a=JSON.stringify(e);f();fecha(a)}
function volta(de,para){if(!de.length||play)return;para.push([JSON.stringify(e),pi]);const[s,i]=de.pop();e=JSON.parse(s);pi=Math.min(i,e.p.length-1);sel=null;guarda();pinta();pede()}

// ---------- estratégias e passos
const vazio=()=>({nota:'',j:{},g:[],d:[],t:[]});
// os spawns mais afastados entre si e, se ainda assim um cobrir o outro no mapa, um empurrãozinho
function nasce(s,fora=[]){const S=SPAWN[MAPA][s].map(p=>[N(p[0]),N(p[1]),MP.low&&p[2]<MP.z?1:0]),r=[...fora];const o=[];while(o.length<5){let m=S[0],d=-1;for(const p of S){const h=r.length?Math.min(...r.map(q=>Math.hypot(q[0]-p[0],q[1]-p[1]))):0;if(h>d){d=h;m=p}}o.push([...m]);r.push(m)}
 const D=38*MP.s;for(let v=0;v<60;v++){let ok=true;o.forEach((a,i)=>[...fora,...o].forEach(b=>{if(a===b)return;const X=a[0]-b[0],Y=a[1]-b[1],h=Math.hypot(X,Y);if(h>=D)return;ok=false;const g=h>1?Math.atan2(Y,X):i*1.3;a[0]+=Math.cos(g)*(D-h)*.55;a[1]+=Math.sin(g)*(D-h)*.55}));if(ok)break}return o.map(P3)}
function nova(){let n=EST.length+1;while(EST.some(q=>q.nome===`Estratégia ${n}`))n++;const p=vazio();nasce('T').forEach((q,i)=>p.j['T'+(i+1)]={q,c:[]});abre({id:novoId(),nome:`Estratégia ${n}`,lado:'T',nomes:{},p:[p]});guarda();pinta();const i=$('nome');i.focus();i.select()}
function abre(q,r=false){para();e=copia(q);rec=r;pi=0;sel=null;feito=[];refeito=[];ferramenta('mover');const f=J5.map(i=>e.p[0].j[e.lado+i]).filter(Boolean);lvl=f.length&&f.every(j=>j.q[2])?1:0;pinta();pede();$('side').scrollTop=0}
function sai(){para();e=null;rec=false;sel=null;if(location.hash)history.replaceState(null,'',location.pathname+location.search);pinta();pede()}
function passo(i){para();pi=i;sel=null;pinta();pede()}
function novoPasso(){if(e.p.length>=MAXP)return aviso(`Cada estratégia tem até ${MAXP} passos.`);para();muda(()=>{const a=P(),n=vazio();for(const k in a.j)n.j[k]={q:[...fim(a.j[k])],c:[]};n.g=a.g.filter(g=>g.k==='smoke').map(g=>({...copia(g),de:null,ja:1}));e.p.splice(pi+1,0,n);pi++;sel=null})}
const poeJ=k=>{const tira=!!P().j[k];muda(()=>{if(tira){for(let i=pi;i<e.p.length;i++)delete e.p[i].j[k];sel=null}else{const q=nasce(k[0],Object.keys(P().j).filter(o=>o[0]===k[0]).map(o=>P().j[o].q))[0];for(let i=pi;i<e.p.length;i++)if(!e.p[i].j[k])e.p[i].j[k]={q:[...q],c:[]};sel={t:'j',k};if(MP.low)lvl=q[2]}});if(!tira)$('cv').focus({preventScroll:true})};
const nomeJ=k=>e.nomes[k]||'',corJ=k=>k[0]===e.lado?COR5[k[1]-1]:LADO[k[0]][1],tintaJ=k=>k[0]===e.lado?'#0b0b0d':'#fff';

// ---------- granadas dos Lineups. O link é o mesmo de "Copiar link" de lá, por isso abre no 3D mesmo que a salva suma
const b64=B=>{let t='';for(const c of B)t+=String.fromCharCode(c);return btoa(t).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')},de64=h=>Uint8Array.from(atob(h.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)),n2=v=>+(+v||0).toFixed(2);
const andar=p=>MP.low&&p[2]<MP.z?1:0;
function dosLineups(s){try{const r=s.r,k=s.k==='inc'?'fire':s.k;if(!K[k])return null;const l=b64(new TextEncoder().encode(JSON.stringify({v:1,m:MAPA,n:s.nome,k:s.k,p:s.de.p.slice(0,3),e:s.de.e,sp:s.de.sp,r:[r.yaw,r.pit,r.t,(r.n||0)+128*(r.dr||0),r.f,...r.q,n2(r.s),r.b,n2(r.g),n2(r.mr),r.d||0,r.tp??-1,r.ve||0],a:(s.area||[]).slice(0,12),mo:s.mo||''})));return{k,nome:T(s.nome,90),l,q:P3([r.q[0],r.q[1],andar(r.q)]),de:P3([s.de.p[0],s.de.p[1],andar(s.de.p)]),ja:0,ls:s.ls||[]}}catch(x){return null}}
const minhas=()=>L(le('salvas',{})[MAPA],2000).map(dosLineups).filter(Boolean),usadas=()=>ML?ML.map(r=>dosLineups({k:r.k,nome:r.nome,de:{p:r.p,e:0},r:{...r,n:0},area:[[...r.q,50]]})).filter(Boolean):[];
const listas=()=>{const l=le('listas',{})[MAPA];return L(l&&l.l,99)};
let GL=[];
function pintaG(){const el=$('gl');if(!el)return;const M=minhas(),q=listas();if(lista&&!q.some(l=>l.id===lista))lista='';GL=aba==='minhas'?M.filter(g=>!lista||g.ls.includes(lista)):usadas();
 $('gf').innerHTML=aba==='minhas'&&M.length&&q.length?[{id:'',nome:'Todas'},...q].map(l=>`<button data-li="${E(l.id)}" aria-pressed="${l.id===lista}">${E(l.nome)}</button>`).join(''):'';
 el.innerHTML=GL.map((g,i)=>{const on=P().g.some(o=>o.l===g.l);return`<button data-g="${i}" aria-pressed="${on}">${ic(IG[g.k],18,KC[g.k])}<span>${E(g.nome)}</span><em>${on?'No passo':'Pôr'}</em></button>`}).join('')||(aba==='minhas'?`<p class="mut">Nenhuma granada salva na ${nomeM(MAPA)}. Nos <a style="color:#ffe100" href="lineups.html?mapa=${MAPA}">Lineups</a>, clique em Salvar e ela aparece aqui.</p>`:`<p class="mut">Não tenho as mais usadas da ${nomeM(MAPA)}.</p>`)}
function poeG(g){const i=P().g.findIndex(o=>o.l===g.l);if(i<0&&cheio('g'))return;muda(()=>{if(i>=0){P().g.splice(i,1);sel=null}else{const{ls,...o}=copia(g);P().g.push(o);lvl=o.q[2];sel=null}})}
const cheio=k=>P()[k].length>=MAXI&&(aviso('Este passo já está cheio. Crie outro passo.'),true);

// ---------- painel
const SV=d=>`<svg class="t" viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
function pinta(){const s=$('side'),foco=document.activeElement&&s.contains(document.activeElement)?document.activeElement:null,fk=foco&&['data-a','data-p','data-j','data-g','data-li','data-ab','data-la'].map(a=>foco.hasAttribute(a)&&`[${a}="${CSS.escape(foco.getAttribute(a))}"]`).find(Boolean),ro=$('gl')?$('gl').scrollTop:0,ab=$('mais')&&$('mais').open;
 $('fe').hidden=!e||!!play;$('nv').hidden=!MP||!MP.low;for(const b of $('nv').children)b.setAttribute('aria-pressed',+b.dataset.n===lvl);
 $('de').disabled=!feito.length;$('re').disabled=!refeito.length;
 if(!e){s.innerHTML=`<h2>Estratégias na ${nomeM(MAPA)}</h2>${EST.map(q=>`<div class="es"><button data-ab="${q.id}">${E(q.nome)}<small>${LADO[q.lado][0]}, ${pl(q.p.length,'passo','passos')}</small></button><button class="ico" data-la="${q.id}" aria-label="Apagar ${E(q.nome)}">${SV('M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13')}</button></div>`).join('')||'<p class="mut">Monte uma jogada no mapa: ponha os jogadores, desenhe o caminho de cada um e marque as granadas. Depois assista e mande o link para o time.</p>'}<button class="pri g" data-a="nova" style="margin-top:6px">Nova estratégia</button>`}
 else{const p=P(),jg=l=>`<div class="jg">${J5.map(i=>{const k=l+i,n=nomeJ(k);return`<button data-j="${k}" aria-pressed="${!!p.j[k]}" aria-label="${LADO[l][0]} ${E(n||i)}" style="--k:${corJ(k)};--f:${tintaJ(k)}"><u>${i}</u>${n?`<span>${E(n)}</span>`:''}</button>`}).join('')}</div>`,o=e.lado==='T'?'C':'T';
 s.innerHTML=`${rec?'<div id="rec"><p>Você recebeu esta estratégia por link. Guarde para não perder.</p><button data-a="guarda">Guardar nas minhas</button></div>':''}<div class="cab"><button class="ico" data-a="sai" aria-label="Todas as estratégias">${SV('M15 5l-7 7 7 7')}</button><input class="nm" id="nome" value="${E(e.nome)}" maxlength="60" aria-label="Nome da estratégia"></div>
 <div class="seg" role="group" aria-label="Seu lado"><button data-a="ladoT" aria-pressed="${e.lado==='T'}">Jogando de TR</button><button data-a="ladoC" aria-pressed="${e.lado==='C'}">Jogando de CT</button></div>
 <h3>Passos</h3><div class="chips" id="pas">${e.p.map((q,i)=>`<button data-p="${i}" aria-pressed="${i===pi}" aria-label="Passo ${i+1}">${i+1}</button>`).join('')}<button data-a="passo">+ Novo passo</button></div>
 <textarea id="nota" maxlength="600" style="margin:10px 0" aria-label="O que fazer no passo ${pi+1}" placeholder="O que o time faz no passo ${pi+1}?">${E(p.nota)}</textarea>
 <div class="row"><button class="pri" data-a="play" style="flex:1">${play?'Parar':'Assistir'}</button>${e.p.length>1?'<button data-a="menosp">Apagar passo</button>':''}</div>
 <h3>Jogadores</h3><p class="lb">Seu time</p>${jg(e.lado)}<p class="lb">Adversário</p>${jg(o)}
 <h3>Granadas</h3><div class="seg" role="group" aria-label="Quais granadas"><button data-a="minhas" aria-pressed="${aba==='minhas'}">Minhas</button><button data-a="usadas" aria-pressed="${aba==='usadas'}">Mais usadas</button></div><div class="chips" id="gf"></div><div id="gl"></div>
 ${rec?'':`<button class="g" data-a="link" style="margin-top:18px">Copiar link para o time</button>`}<details id="mais"${ab?' open':''}><summary>Mais opções</summary><div class="row"><button data-a="dupla">Duplicar</button><button data-a="teclas">Trocar teclas</button>${rec?'':'<button data-a="apaga">Apagar estratégia</button>'}</div></details>`;pintaG();$('gl').scrollTop=ro}
 if(fk){const b=s.querySelector(fk);if(b)b.focus({preventScroll:true})}pintaS()}
$('side').onclick=ev=>{const b=ev.target.closest('button');if(!b)return;const D=b.dataset,a=D.a;
 if(D.ab)abre(EST.find(q=>q.id===D.ab));else if(D.la)apaga(EST.find(q=>q.id===D.la));else if(D.p)passo(+D.p);else if(D.j){para();poeJ(D.j)}else if(D.li!=null){lista=D.li;pintaG();$('gf').querySelector('[aria-pressed=true]')?.focus()}else if(D.g){para();poeG(GL[+D.g])}
 else if(a==='nova')nova();else if(a==='sai')sai();else if(a==='passo')novoPasso();else if(a==='play')play?para():toca();
 else if(a==='ladoT'||a==='ladoC')trocaLado(a[4]);else if(a==='minhas'||a==='usadas'){aba=a;pinta()}
 else if(a==='menosp'){const i=pi;para();muda(()=>{e.p.splice(i,1);pi=Math.max(0,i-1);sel=null});aviso(`Passo ${i+1} apagado.`,()=>volta(feito,refeito))}
 else if(a==='link')manda();else if(a==='apaga')apaga(e);
 else if(a==='teclas')BIND.abre('quadro');else if(a==='dupla'||a==='guarda'){const q=copia(e);q.id=novoId();if(a==='dupla')q.nome=(q.nome.slice(0,52)+' (cópia)');if(grava(A=>[q,...A])){sai();abre(q);aviso(a==='dupla'?'Cópia criada.':'Guardada nas suas estratégias.')}}};
// trocar de lado leva o seu time para o spawn do outro lado só enquanto nada foi montado; depois muda só as cores e quem é adversário
function trocaLado(l){if(e.lado===l)return;para();muda(()=>{const p=P(),v=e.lado,novo=e.p.length===1&&!p.g.length&&!p.d.length&&!p.t.length&&Object.keys(p.j).every(k=>k[0]===v&&!p.j[k].c.length);e.lado=l;if(novo){p.j={};nasce(l).forEach((q,i)=>p.j[l+(i+1)]={q,c:[]})}else for(const q of e.p)if(!Object.keys(q.j).some(k=>k[0]===l))nasce(l).forEach((s,i)=>q.j[l+(i+1)]={q:s,c:[]});sel=null})}
$('side').addEventListener('change',ev=>{const t=ev.target;if(t.id==='nome'){const v=t.value.trim();if(v&&v!==e.nome){const a=JSON.stringify(e);e.nome=v;feito.push([a,pi]);refeito=[];guarda();$('de').disabled=false;$('re').disabled=true}else t.value=e.nome}});
// a nota grava enquanto escreve; o desfazer do próprio campo cuida do texto
$('side').addEventListener('input',ev=>{if(ev.target.id==='nota'){P().nota=ev.target.value;guarda()}});
function apaga(q){const m=MAPA;let i=-1,z=null;if(!grava(A=>{i=A.findIndex(o=>o.id===q.id);if(i>=0)z=A.splice(i,1)[0];return A}))return;if(e)sai();else pinta();aviso(`${q.nome} apagada.`,()=>{if(MAPA!==m||!z)return;grava(A=>{A.splice(i,0,z);return A});if(!e)pinta()})}

// ---------- link: a estratégia vai inteira no endereço, comprimida, sem passar por servidor
const passa=async(B,S)=>new Uint8Array(await new Response(new Blob([B]).stream().pipeThrough(S)).arrayBuffer());
async function manda(){let t;try{t=b64(await passa(new TextEncoder().encode(JSON.stringify({m:MAPA,...e})),new CompressionStream('deflate-raw')))}catch(x){return aviso('Este navegador não consegue criar o link. Atualize e tente de novo.')}
 const u=`${location.origin}${location.pathname}#e=${t}`;try{await navigator.clipboard.writeText(u);aviso('Link copiado. Quem abrir vê a estratégia e pode guardar.')}catch(x){const i=document.createElement('textarea');i.value=u;i.style.cssText='position:fixed;opacity:0';document.body.append(i);i.select();const ok=document.execCommand('copy');i.remove();aviso(ok?'Link copiado. Quem abrir vê a estratégia e pode guardar.':'Não consegui copiar o link.')}}
async function leLink(){const h=/^#e=([\w-]{1,200000})$/.exec(location.hash);if(!h)return null;try{const r=new Blob([de64(h[1])]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),B=[];let n=0;for(;;){const{done,value}=await r.read();if(done)break;n+=value.length;if(n>3e6)throw 0;B.push(value)}const o=JSON.parse(await new Blob(B).text()),q=limpa(o);return q&&Object.hasOwn(MAPAS,o.m)?{m:o.m,q}:null}catch(x){return null}}

// ---------- barra do que está marcado e dica
const DICA={mover:'Arraste um jogador ou uma granada. Arraste o fundo para mover o mapa.',risco:'Arraste a partir de um jogador para desenhar o caminho dele. Fora dele, vira uma seta solta.',gran:'Arraste de onde ela sai até onde cai. Um clique marca só onde cai.',texto:'Clique no mapa para escrever.'};
function ferramenta(f){fer=f;if(f!=='mover')sel=null;for(const b of $('fe').querySelectorAll('[data-f]'))b.setAttribute('aria-pressed',b.dataset.f===f);$('gk').innerHTML=Object.keys(K).map(k=>`<button data-k="${k}" aria-pressed="${k===gk}">${ic(IG[k],18,KC[k])}${K[k]}</button>`).join('');pintaS();pede()}
const alvo=()=>{if(!sel||!e)return null;const p=P();return sel.t==='j'?p.j[sel.k]:p[sel.t][sel.i]};
let kS='';function pintaS(){const o=alvo();if(!o)sel=null;const p=!!play;$('gk').hidden=!e||p||fer!=='gran';$('dc').hidden=!e||p||!!sel;$('dc').textContent=DICA[fer];$('cv').style.cursor=fer==='mover'?'':'crosshair';const b=$('sb');b.hidden=!o||p;if(!o||p){kS='';return}
 // quem está escrevendo no campo não o perde a cada mudança
 const k=JSON.stringify([sel,pi,e.id,sel.t==='j'?!!o.c.length:0]);if(k===kS)return;kS=k;const an=MP.low&&sel.t!=='d'?`<button data-s="andar">Trocar de andar</button>`:'';
 b.innerHTML=sel.t==='j'?`<input class="nm" data-s="nome" value="${E(nomeJ(sel.k))}" maxlength="16" placeholder="Nome do ${LADO[sel.k[0]][0]} ${sel.k[1]}" aria-label="Nome do jogador">${o.c.length?'<button data-s="semc">Apagar caminho</button>':''}${an}<button data-s="tira">Tirar</button>`
 :sel.t==='g'?`<b>${E(o.nome||K[o.k])}</b>${o.l?`<button data-s="abre">Ver nos Lineups</button>`:''}${an}<button data-s="tira">Apagar</button>`
 :sel.t==='t'?`<input class="nm" data-s="texto" value="${E(o.s)}" maxlength="80" placeholder="Escreva aqui" aria-label="Texto">${an}<button data-s="tira">Apagar</button>`:`<b>Seta</b><button data-s="tira">Apagar</button>`}
function tira(){const s=sel;if(!s)return;if(s.t==='j')return poeJ(s.k);muda(()=>{P()[s.t].splice(s.i,1);sel=null})}
$('sb').onclick=ev=>{const s=ev.target.closest('button')?.dataset.s,o=alvo();if(!s||!o)return;if(s==='tira')tira();else if(s==='semc')muda(()=>{o.c=[]});else if(s==='andar'){muda(()=>{o.q[2]=o.q[2]?0:1;lvl=o.q[2]})}else if(s==='abre')window.open(`lineups.html?mapa=${MAPA}#g=${o.l}`,'_blank','noopener')};
$('sb').addEventListener('change',ev=>{const s=ev.target.dataset.s,o=alvo(),v=ev.target.value.trim();if(!o)return;if(s==='nome')muda(()=>{if(v)e.nomes[sel.k]=v;else delete e.nomes[sel.k]});else if(s==='texto'){if(v)muda(()=>{o.s=v});else tira()}});
$('sb').addEventListener('keydown',ev=>{if(ev.key==='Enter'&&ev.target.tagName==='INPUT'){ev.preventDefault();ev.target.blur();$('cv').focus()}});
$('fe').onclick=ev=>{const b=ev.target.closest('[data-f]');if(b)ferramenta(b.dataset.f)};$('gk').onclick=ev=>{const b=ev.target.closest('[data-k]');if(b){gk=b.dataset.k;ferramenta('gran');$('gk').querySelector('[aria-pressed=true]').focus()}};
$('de').onclick=()=>volta(feito,refeito);$('re').onclick=()=>volta(refeito,feito);$('nv').onclick=ev=>{const b=ev.target.closest('button');if(b){lvl=+b.dataset.n;sel=null;pinta();pede()}};

// ---------- mapa: o mesmo desenho dos Lineups
const cv=$('cv'),x=cv.getContext('2d'),tela2=n=>{const q=document.createElement('canvas');q.width=q.height=n;return q},leva=async s=>{const g=new Image;g.src=s;await g.decode();return g};
async function desenho(nome){const T=innerWidth<900?2048:4096;if(MP.nv){const g=await leva(`mapas/svg/${nome}.svg`),q=tela2(T);q.getContext('2d').drawImage(g,0,0,T,T);return q}
 const r=await fetch(`mapas/${nome}.json`);if(!r.ok)throw Error(nome);const j=await r.json(),im=await Promise.all([j.base,...j.cam].map(leva)),s=new Path2D(j.sil),q=tela2(T),y=q.getContext('2d'),I=i=>y.drawImage(im[i],0,0,1024,1024);y.scale(T/1024,T/1024);y.imageSmoothingQuality='high';y.save();y.clip(s,'evenodd');I(0);
 for(const f of j.f){const p=new Path2D(f.d);if(f.g==null){if(!f.c)continue;const c=h=>`rgb(${h.join()})`;if(f.l){const g=y.createLinearGradient(...f.l);g.addColorStop(0,c(f.c[0]));g.addColorStop(1,c(f.c[1]));y.fillStyle=g}else y.fillStyle=c(f.c[0]);y.fill(p,'evenodd')}else{y.save();y.clip(p,'evenodd');I(f.g+1);for(const[d,o]of f.s||[]){y.fillStyle=`rgba(0,0,0,${o})`;y.fill(new Path2D(d),'evenodd')}y.restore()}}
 y.lineWidth=1.1;for(const[a,d]of j.z){y.strokeStyle=a==='v'?'#2ed654':'#ff7022';y.stroke(new Path2D(d))}y.restore();y.lineWidth=1;y.strokeStyle='#85858c';y.stroke(s);return q}
async function carrega(m,q){const n=++nC;para();MAPA=m;MP=MAPAS[m];BM=[];ML=null;e=null;rec=false;sel=null;lvl=0;lista='';EST=leEst();document.title=`Estratégias na ${nomeM(m)} | Analisador CS2`;$('mp').value=m;poe('estrategias_mapa',m);$('carga').hidden=false;$('carga').textContent='Abrindo o mapa';inteiro();if(q)abre(q,!EST.some(o=>o.id===q.id&&JSON.stringify(o)===JSON.stringify(q)));else pinta();pede();
 fetch(`busca/melhores/${m}.json?v=4`).then(r=>r.ok?r.json():null).then(j=>{if(n===nC&&j){ML=j.top||[];pintaG()}}).catch(()=>{});
 try{const b=await Promise.all([desenho(m),MP.low?desenho(m+'_lower'):null]);if(n!==nC)return;BM=b;$('carga').hidden=true;pede()}catch(x){if(n!==nC)return;console.error(x);$('carga').textContent='Não consegui abrir este mapa. Confira a internet e recarregue a página.'}}
let cam={z:1,x:0,y:0},CW=1,CH=1,raf=0;// BI: o pé da tela, onde ficam as ferramentas, não conta para enquadrar
const BI=76,base=()=>Math.min(CW,CH-BI)/1024,esc=()=>base()*cam.z,T2=(X,Y)=>[(X-MP.x)/MP.s*esc()+cam.x,(MP.y-Y)/MP.s*esc()+cam.y],M2=(a,b)=>[Math.round((a-cam.x)/esc()*MP.s+MP.x),Math.round(MP.y-(b-cam.y)/esc()*MP.s)];
function limita(){const T=1024*esc(),f=(v,C)=>{const m=Math.min(T,C)*.35;return Math.max(m-T,Math.min(C-m,v))};cam.x=f(cam.x,CW);cam.y=f(cam.y,CH);$('zm').classList.toggle('perto',cam.z>1.02);pede()}
function inteiro(){cam={z:1,x:(CW-1024*base())/2,y:(CH-BI-1024*base())/2};limita()}
function zoom(f,a=CW/2,b=CH/2){const z=Math.max(.8,Math.min(8,cam.z*f));f=z/cam.z;cam={z,x:a-(a-cam.x)*f,y:b-(b-cam.y)*f};limita()}
$('zi').onclick=()=>zoom(1.5);$('zo').onclick=()=>zoom(1/1.5);$('zf').onclick=inteiro;
new ResizeObserver(()=>{const r=$('box').getBoundingClientRect(),d=Math.min(devicePixelRatio||1,3),c=CW>1?[(CW/2-cam.x)/esc(),(CH/2-cam.y)/esc()]:null;CW=r.width;CH=r.height;cv.width=Math.round(CW*d);cv.height=Math.round(CH*d);if(!MP)return;if(c&&cam.z>1.02){cam.x=CW/2-c[0]*esc();cam.y=CH/2-c[1]*esc();limita()}else inteiro()}).observe($('box'));
const pede=()=>{if(!raf)raf=requestAnimationFrame(()=>{raf=0;desenha()})};

// ---------- desenhar
const PI=[],icone=(k,X,Y,al,cor)=>{const v=ICONES[IG[k]],z=al/32;x.save();x.translate(X-v[0]*z/2,Y-al/2);x.scale(z,z);x.fillStyle=cor;x.fill(PI[k]||(PI[k]=new Path2D(v[1])));x.restore()},disco=(X,Y,r,f,s,w=2)=>{x.beginPath();x.arc(X,Y,r,0,7);x.fillStyle=f;x.fill();if(s){x.lineWidth=w;x.strokeStyle=s;x.stroke()}};
const RJ=()=>CW<600?11:13;
function traco(L,cor,w,seta,tr){if(L.length<2)return;const Q=L.map(p=>T2(p[0],p[1])),n=Q.length,go=()=>{x.beginPath();x.moveTo(...Q[0]);for(let i=1;i<n-1;i++)x.quadraticCurveTo(Q[i][0],Q[i][1],(Q[i][0]+Q[i+1][0])/2,(Q[i][1]+Q[i+1][1])/2);x.lineTo(...Q[n-1])};x.lineCap=x.lineJoin='round';
 // a ponta olha para onde o fim do risco vai, sem tremer com o último pedacinho
 let g=null;if(seta){const[a,b]=Q[n-1];let i=n-2;while(i>0&&Math.hypot(a-Q[i][0],b-Q[i][1])<12)i--;const t=Math.atan2(b-Q[i][1],a-Q[i][0]),r=9+w;g=()=>{x.beginPath();x.moveTo(a-r*Math.cos(t-.5),b-r*Math.sin(t-.5));x.lineTo(a,b);x.lineTo(a-r*Math.cos(t+.5),b-r*Math.sin(t+.5))}}
 for(const[c,m]of[['#0b0b0dcc',w+3],[cor,w]]){x.strokeStyle=c;x.lineWidth=m;x.setLineDash(tr||[]);go();x.stroke();x.setLineDash([]);if(g){g();x.stroke()}}}
function etiqueta(s,X,Y,f='#0b0b0de0',c='#fff',t=13){x.font=`600 ${t}px Figtree,sans-serif`;const w=x.measureText(s).width+14,h=t+9;x.beginPath();x.roundRect(X-w/2,Y-h/2,w,h,h/2);x.fillStyle=f;x.fill();x.fillStyle=c;x.textAlign='center';x.textBaseline='middle';x.fillText(s,X,Y+.5);return w}
const longe=n=>MP.low&&n!==lvl?.28:1;
// t: segundos dentro do passo ao assistir; null parado
function granada(g,on,t){const[X,Y]=T2(g.q[0],g.q[1]),voo=g.ja||!g.de?0:1,abriu=t==null||t>=voo;x.globalAlpha=longe(g.q[2]);
 if(g.de&&(t==null||t<voo)){const D=T2(g.de[0],g.de[1]);if(t==null){traco([g.de,g.q],on?'#ffe100':KC[g.k],2,false,[2,7]);disco(...D,4,KC[g.k],'#0b0b0d')}else{const u=t/voo;icone(g.k,D[0]+(X-D[0])*u,D[1]+(Y-D[1])*u-Math.sin(u*Math.PI)*14,16,KC[g.k])}}
 if(abriu){const u=t==null?1:Math.min(1,(t-voo)/.35),r=RAIO[g.k]/MP.s*esc()*(g.ja?1:u),some=t!=null&&!RAIO[g.k]?Math.max(0,1-(t-voo)/.8):1;if(r>0){x.save();x.globalAlpha*=g.k==='smoke'?.62:.42;disco(X,Y,r,g.k==='smoke'?'#c9ccd2':'#ff6a1f');x.restore()}else if(t!=null&&some>0){x.save();x.globalAlpha*=some*.8;disco(X,Y,10+34*(1-some),KC[g.k]);x.restore()}
  if(some>0){x.globalAlpha*=t==null?1:some;disco(X,Y,on?15:12,on?'#ffe100':'#0b0b0de6',on?'#0b0b0d':KC[g.k]);icone(g.k,X,Y,on?18:15,on?'#0b0b0d':KC[g.k])}}x.globalAlpha=1}
function jogador(k,q,on,al=1){const[X,Y]=T2(q[0],q[1]),r=RJ()+(on?2:0);x.globalAlpha=al*longe(q[2]);if(on)disco(X,Y,r+4,'#ffe100');disco(X,Y,r,corJ(k),'#0b0b0d',2.5);x.fillStyle=tintaJ(k);x.font=`800 ${r+2}px Figtree,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillText(k[1],X,Y+.5);const n=nomeJ(k);if(n)etiqueta(n,X,Y+r+12,undefined,undefined,12);x.globalAlpha=1}
const ordem=j=>Object.keys(j).sort((a,b)=>(a[0]===e.lado)-(b[0]===e.lado)||(a<b?1:-1));
function desenha(){const d=cv.width/CW;x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,CW,CH);if(!MP)return;const im=BM[lvl];if(im){x.imageSmoothingQuality='high';x.drawImage(im,cam.x,cam.y,1024*esc(),1024*esc())}if(!e)return;const p=play?e.p[play.i]:P(),t=play?play.t:null,S=(q,i)=>!play&&sel&&sel.t===q&&sel.i===i;
 p.g.forEach((g,i)=>{if(!S('g',i))granada(g,false,t)});
 p.d.forEach((r,i)=>{x.globalAlpha=longe(r.n);traco(r.c,S('d',i)?'#ffe100':'#fff',3,true);x.globalAlpha=1});
 for(const k of ordem(p.j)){const j=p.j[k];if(j.c.length){x.globalAlpha=longe(j.q[2])*(play?.45:1);traco([j.q,...j.c],corJ(k),3,true);x.globalAlpha=1}}
 for(const k of ordem(p.j))if(play||!(sel&&sel.t==='j'&&sel.k===k))jogador(k,play?naHora(k):p.j[k].q,false);
 p.t.forEach((o,i)=>{const[X,Y]=T2(o.q[0],o.q[1]);x.globalAlpha=longe(o.q[2]);etiqueta(o.s||'Texto',X,Y,S('t',i)?'#ffe100':'#f3f3ee','#0b0b0d',14);x.globalAlpha=1});
 if(!play&&sel){const o=alvo();if(o&&sel.t==='g')granada(o,true,null);if(o&&sel.t==='j')jogador(sel.k,o.q,true)}
 if(gesto&&gesto.r){if(gesto.t==='gran'){const[a,b]=gesto.r;granada({k:gk,de:[...a,lvl],q:[...b,lvl]},true,null)}else traco(gesto.r,gesto.k?corJ(gesto.k):'#fff',3,true)}}

// ---------- assistir: cada um anda pelo caminho na velocidade de quem corre com a faca, a 2x
const comp=L=>{let s=0;for(let i=1;i<L.length;i++)s+=Math.hypot(L[i][0]-L[i-1][0],L[i][1]-L[i-1][1]);return s};
function trilha(k,i){const j=e.p[i].j[k],a=i>play.ini&&e.p[i-1].j[k],f=a&&fim(a);return[...(f&&!igual(f,j.q)?[f]:[]),j.q,...j.c]}
function naHora(k){const j=e.p[play.i].j[k],T=play.tr[k];let r=play.t*VEL;for(let i=1;i<T.length;i++){const h=Math.hypot(T[i][0]-T[i-1][0],T[i][1]-T[i-1][1]);if(r<h){const u=r/h;return[T[i-1][0]+(T[i][0]-T[i-1][0])*u,T[i-1][1]+(T[i][1]-T[i-1][1])*u,j.q[2]]}r-=h}return[...T[T.length-1].slice(0,2),j.q[2]]}
function entra(i){const p=e.p[i];play.i=i;play.t=0;play.tr={};let m=1.2;for(const k in p.j){play.tr[k]=trilha(k,i);m=Math.max(m,comp(play.tr[k])/VEL)}if(p.g.some(g=>!g.ja))m=Math.max(m,2);if(p.nota)m=Math.max(m,Math.min(8,1.5+p.nota.length*.045));play.d=m+.6;const l=$('leg');l.hidden=false;l.innerHTML=`<b>Passo ${i+1} de ${e.p.length}</b>${p.nota?'\n'+E(p.nota):''}`}
function toca(){sel=null;const ini=pi>=e.p.length-1?0:pi;play={ini,t:0};entra(ini);pinta();let u=performance.now();const q=a=>{if(!play)return;play.t+=Math.min(.1,Math.max(0,a-u)/1000);u=a;if(play.t>=play.d){if(play.i+1>=e.p.length){para();return}entra(play.i+1)}desenha();play.r=requestAnimationFrame(q)};play.r=requestAnimationFrame(q)}
function para(){if(!play)return;cancelAnimationFrame(play.r);pi=Math.min(play.i,e.p.length-1);play=null;$('leg').hidden=true;pinta();pede()}

// ---------- ponteiro
const dl=(p,a,b)=>{const X=b[0]-a[0],Y=b[1]-a[1],u=Math.max(0,Math.min(1,((p[0]-a[0])*X+(p[1]-a[1])*Y)/(X*X+Y*Y||1)));return Math.hypot(p[0]-a[0]-u*X,p[1]-a[1]-u*Y)},perto=(L,p)=>{let m=1e9;for(let i=1;i<L.length;i++)m=Math.min(m,dl(p,T2(...L[i-1]),T2(...L[i])));return m};
// tira os pontos que não mudam a forma, para o link ficar curto
function enxuga(L,t){if(L.length<3)return L;let m=0,j=0;for(let i=1;i<L.length-1;i++){const d=dl(L[i],L[0],L[L.length-1]);if(d>m){m=d;j=i}}return m<=t?[L[0],L[L.length-1]]:[...enxuga(L.slice(0,j+1),t).slice(0,-1),...enxuga(L.slice(j),t)]}
function acha(a,b,so){const p=P(),h=q=>{const[X,Y]=T2(q[0],q[1]);return Math.hypot(X-a,Y-b)},f=toque?10:4,V=n=>!MP.low||n===lvl;let m=null,d=RJ()+f;for(const k in p.j)if(V(p.j[k].q[2])&&h(p.j[k].q)<d){d=h(p.j[k].q);m={t:'j',k}}if(m||so)return m;
 x.font='600 14px Figtree,sans-serif';for(let i=p.t.length-1;i>=0;i--){const o=p.t[i],[X,Y]=T2(o.q[0],o.q[1]);if(V(o.q[2])&&Math.abs(Y-b)<12+f&&Math.abs(X-a)<x.measureText(o.s||'Texto').width/2+8+f)return{t:'t',i}}
 d=14+f;p.g.forEach((g,i)=>{if(V(g.q[2])&&h(g.q)<d){d=h(g.q);m={t:'g',i}}if(g.de&&V(g.de[2])&&h(g.de)<Math.min(d,8+f)){d=h(g.de);m={t:'g',i,de:1}}});if(m)return m;
 d=5+f;p.d.forEach((r,i)=>{const v=V(r.n)?perto(r.c,[a,b]):1e9;if(v<d){d=v;m={t:'d',i}}});for(const k in p.j){const j=p.j[k],v=j.c.length&&V(j.q[2])?perto([j.q,...j.c],[a,b]):1e9;if(v<d){d=v;m={t:'j',k,c:1}}}return m}
let gesto=null,toque=false;const dedos=new Map,onde=ev=>{const r=cv.getBoundingClientRect();return[ev.clientX-r.left,ev.clientY-r.top]};
function larga(){const g=gesto;gesto=null;if(g&&g.a&&g.mexeu){e=JSON.parse(g.a);pinta()}pede()}
cv.onpointerdown=ev=>{const p=onde(ev);toque=ev.pointerType!=='mouse';if(document.activeElement!==cv)cv.focus({preventScroll:true});cv.setPointerCapture(ev.pointerId);dedos.set(ev.pointerId,p);if(play)para();if(dedos.size===2){larga();const[a,b]=[...dedos.values()];gesto={t:'pinca',d:Math.hypot(a[0]-b[0],a[1]-b[1]),m:[(a[0]+b[0])/2,(a[1]+b[1])/2]};return}if(dedos.size>2)return;
 if(!e||ev.button>0||!BM.length){gesto={t:'pan',p,i:p};return}const m=M2(...p);
 if(fer==='mover'){const s=acha(...p);if(!s){gesto={t:'pan',p,i:p};return}sel={t:s.t,k:s.k,i:s.i};pintaS();gesto={t:'arr',i:p,m,s,a:JSON.stringify(e),o:copia(alvo())};pede();return}
 if(fer==='risco'){const s=acha(...p,true),j=s&&P().j[s.k];
  // continuar pela ponta de um caminho que já existe
  let k=j?s.k:null,r=j?[P2(j.q)]:[m];if(!j)for(const q in P().j){const o=P().j[q];if(o.c.length&&(!MP.low||o.q[2]===lvl)){const f=T2(...fim(o));if(Math.hypot(f[0]-p[0],f[1]-p[1])<(toque?20:12)){k=q;r=[P2(o.q),...copia(o.c)]}}}gesto={t:'risco',i:p,u:p,k,r};pede();return}
 if(fer==='gran'){const s=acha(...p,true);gesto={t:'gran',i:p,r:[s?P2(P().j[s.k].q):m,m]};pede();return}
 gesto={t:'texto',i:p}};
cv.onpointermove=ev=>{const p=onde(ev);if(!dedos.has(ev.pointerId)){if(e&&!play&&fer==='mover'&&ev.pointerType==='mouse'){toque=false;cv.style.cursor=acha(...p)?'pointer':'grab'}return}dedos.set(ev.pointerId,p);const g=gesto;if(!g)return;
 if(g.t==='pinca'){if(dedos.size<2)return;const[a,b]=[...dedos.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]),m=[(a[0]+b[0])/2,(a[1]+b[1])/2];cam.x+=m[0]-g.m[0];cam.y+=m[1]-g.m[1];zoom(d/(g.d||1),...m);g.d=d;g.m=m;return}
 if(!g.mexeu&&Math.hypot(p[0]-g.i[0],p[1]-g.i[1])<(toque?7:4))return;g.mexeu=true;
 if(g.t==='pan'){cam.x+=p[0]-g.p[0];cam.y+=p[1]-g.p[1];g.p=p;limita();return}
 const m=M2(...p);if(g.t==='arr'){const X=m[0]-g.m[0],Y=m[1]-g.m[1],o=alvo(),v=q=>[q[0]+X,q[1]+Y];if(g.s.t==='d')o.c=g.o.c.map(v);else if(g.s.de)o.de=[...v(g.o.de),g.o.de[2]];else if(!g.s.c){o.q=[...v(g.o.q),g.o.q[2]];if(g.s.t==='g'){if(o.l){o.l='';o.nome=''}o.ja=0}}
  // a origem mexida deixa de ser a do lineup salvo
  if(g.s.de&&o.l){o.l='';o.nome=''}}
 else if(g.t==='risco'){if(Math.hypot(p[0]-g.u[0],p[1]-g.u[1])>=3){g.r.push(m);g.u=p}}else if(g.t==='gran')g.r[1]=m;pede()};
const solta=ev=>{if(!dedos.delete(ev.pointerId))return;const g=gesto,p=onde(ev);if(ev.type==='pointercancel'){larga();return}if(!g)return;if(g.t==='pinca'){gesto=null;return}gesto=null;
 if(g.t==='pan'){if(!g.mexeu&&sel){sel=null;pintaS()}}else if(g.t==='arr'){if(g.mexeu)fecha(g.a)}
 else if(g.t==='risco'){if(g.mexeu&&g.r.length>1){const c=enxuga(g.r,1.5/esc()*MP.s).slice(0,400);if(g.k)muda(()=>{P().j[g.k].c=c.slice(1)});else if(!cheio('d'))muda(()=>{P().d.push({n:lvl,c})})}}
 else if(g.t==='gran'){if(!cheio('g'))muda(()=>{P().g.push({k:gk,q:[...(g.mexeu?g.r[1]:M2(...p)),lvl],de:g.mexeu?[...g.r[0],lvl]:null,nome:'',l:'',ja:0})})}
 else if(g.t==='texto'&&!g.mexeu&&!cheio('t')){const a=JSON.stringify(e);P().t.push({q:[...M2(...p),lvl],s:'Texto'});ferramenta('mover');sel={t:'t',i:P().t.length-1};fecha(a);const c=$('sb').querySelector('input');c.focus();c.select()}pede()};
cv.onpointerup=cv.onpointercancel=solta;cv.oncontextmenu=ev=>ev.preventDefault();
cv.addEventListener('wheel',ev=>{ev.preventDefault();zoom(Math.exp(-ev.deltaY*(ev.deltaMode?.05:.0016)),...onde(ev))},{passive:false});
addEventListener('keydown',ev=>{if(!e||ev.target.matches('input,textarea,select'))return;const k=ev.key.toLowerCase(),c=ev.ctrlKey||ev.metaKey;if(gesto)return;
 if(c&&(k==='z'||k==='y')){ev.preventDefault();k==='y'||ev.shiftKey?volta(refeito,feito):volta(feito,refeito);return}if(c||ev.altKey)return;
 if(k===' '&&!ev.target.closest('button,summary,a')){ev.preventDefault();play?para():toca();return}if(k==='escape'){if(play)para();else if(sel){sel=null;pintaS();pede()}else ferramenta('mover');return}if(play)return;
 const f={v:'mover',c:'risco',g:'gran',t:'texto'}[k];if(f)return ferramenta(f);
 if((k==='delete'||k==='backspace')&&sel){ev.preventDefault();tira();return}
 const s={arrowleft:[-1,0],arrowright:[1,0],arrowup:[0,1],arrowdown:[0,-1]}[k];if(s&&sel&&ev.target===cv){ev.preventDefault();const o=alvo(),n=ev.shiftKey?80:16;muda(()=>{if(sel.t==='d')o.c=o.c.map(q=>[q[0]+s[0]*n,q[1]+s[1]*n]);else{o.q=[o.q[0]+s[0]*n,o.q[1]+s[1]*n,o.q[2]];if(sel.t==='g'){o.l='';o.nome='';o.ja=0}}})}});
// outra aba mexeu: atualiza a lista; a estratégia aberta aqui continua como está
addEventListener('storage',ev=>{if(ev.key==='estrategias'){EST=leEst();if(!e)pinta()}else if(ev.key==='salvas'||ev.key==='listas')pintaG()});
addEventListener('hashchange',async()=>{const l=await leLink();if(l)carrega(l.m,l.q);else if(location.hash.startsWith('#e='))aviso(RUIM)});
const RUIM='Este link de estratégia está quebrado ou incompleto.';
$('mp').innerHTML=Object.keys(MAPAS).map(m=>`<option value="${m}">${nomeM(m)}</option>`).join('');$('mp').onchange=()=>{const m=$('mp').value;history.replaceState(null,'',`?mapa=${m}`);carrega(m)};
(async()=>{const l=await leLink();if(!l&&location.hash.startsWith('#e='))setTimeout(()=>aviso(RUIM),300);let u=null;try{u=localStorage.getItem('estrategias_mapa')}catch(x){}const m=[l&&l.m,new URLSearchParams(location.search).get('mapa'),u,'de_mirage'].find(q=>q&&Object.hasOwn(MAPAS,q));ferramenta('mover');carrega(m,l&&l.q)})();
document.fonts?.ready.then(()=>pede());
// teclas trocadas (teclas.js)
BIND.onde=()=>!e||document.querySelector('dialog[open]')?null:['quadro'];
BIND.muda=()=>{for(const[f,n,t]of[['mover','Mover','V'],['risco','Caminho','C'],['gran','Granada','G'],['texto','Texto','T']])document.querySelector(`#fe [data-f=${f}]`).title=`${n} (${BIND.t('quadro',t)})`};BIND.muda();
