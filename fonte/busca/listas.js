// ---------- listas de granadas salvas, como as coleções do Instagram: a mesma granada pode estar em várias. "Todas" é a lista de tudo que foi salvo
const abaL=()=>{const L=LST().l,n=i=>SV().filter(e=>temL(e,i)).length,q=listaA();return`<div class="chips lsa" role="group" aria-label="Listas">${[{id:'',nome:'Todas'},...L].map(l=>`<button data-l="abre" data-v="${l.id}" aria-pressed="${l.id===(q?q.id:'')}">${E(l.nome)} <small>${l.id?n(l.id):SV().length}</small></button>`).join('')}<button data-l="nova">+ Nova lista</button></div>${q?`<div class="lsc"><input class="nm" data-l="nome" value="${E(q.nome)}" maxlength="40" aria-label="Nome da lista"><div class="row">${SV().length?'<button data-l="poe">Escolher granadas</button>':''}<button data-l="apaga">Apagar lista</button></div></div>`:''}`};
const nomesL=e=>LST().l.filter(l=>temL(e,l.id)).map(l=>l.nome).join(', ');
function criaL(nome){const L=LST().l;nome=nome.trim().slice(0,40);const j=L.find(l=>l.nome.toLowerCase()===nome.toLowerCase());if(j)return j;const l={id:Date.now().toString(36)+Math.random().toString(36).slice(2,6),nome};L.push(l);if(gravaL())return l;L.pop();return null}
function naLista(e,id,on){const v=(e.ls||[]).filter(i=>i!==id);if(on)v.push(id);e.ls=v;gravaSV()}
// a janela serve para os dois lados: as listas de uma granada (DL.e) ou as granadas de uma lista (DL.l)
let DL=null;
function pintaDL(){const cx=(id,on,t,i)=>`<label class="cx"><input type="checkbox" data-v="${E(id)}"${on?' checked':''}> <span>${t}</span>${i}</label>`;$('lst').textContent=DL.e?'Em quais listas?':`Granadas da lista ${DL.l.nome}`;$('lsn').textContent=DL.e?DL.e.nome:'Marque as que você quer nesta lista.';$('lsf').hidden=!DL.e;
 const num=!matchMedia('(pointer:coarse)').matches;$('lsl').innerHTML=DL.e?LST().l.map((l,i)=>cx(l.id,temL(DL.e,l.id),E(l.nome),num&&i<9?`<kbd>${i+1}</kbd>`:'')).join('')||'<p class="mut">Você ainda não tem listas neste mapa. Crie a primeira.</p>':SV().map((e,i)=>cx(i,temL(e,DL.l.id),`${ic(IG[e.k],18,KC[e.k])}${E(e.nome)}`,'')).join('')}
function abreDL(o){DL={...o,pr:preso()};solta();pintaDL();$('lsi').value='';$('lsd').showModal();($('lsl').querySelector('input')||$('lsi')).focus()}
// a granada marcada, salvando antes se precisar; sem nenhuma marcada, a última jogada livre
function listasJ(){const r=RS[sel],acha=()=>SV().find(e=>e.id===idSv(r));let e;if(r){e=acha();if(!e){salva(r);e=acha()}}else if(TN&&TN.ult||!SV().includes(ULS)){ULS=null;salvaJ();e=ULS}else e=ULS;if(e)abreDL({e})}
$('lsl').onchange=e=>{const v=e.target.dataset.v,on=e.target.checked;if(DL.e)naLista(DL.e,v,on);else naLista(SV()[+v],DL.l.id,on)};
$('lsf').onsubmit=e=>{e.preventDefault();const n=$('lsi').value.trim();if(!n)return $('lsi').focus();const l=criaL(n);if(!l)return;naLista(DL.e,l.id,true);$('lsi').value='';pintaDL();$('lsl').lastElementChild.scrollIntoView({block:'nearest'})};
$('lsd').addEventListener('keydown',e=>{const D=/^(?:Digit|Numpad)([1-9])$/.exec(e.code),tx=e.target===$('lsi');if(tx||e.ctrlKey||e.metaKey||e.altKey)return;if(D&&DL.e){const c=$('lsl').querySelectorAll('input')[D[1]-1];if(c){e.preventDefault();c.click();c.focus()}}else if(e.key==='Enter'&&e.target.type==='checkbox'){e.preventDefault();$('lsd').close()}});
$('lsd').addEventListener('close',()=>{const d=DL;DL=null;if(d&&d.e){const n=nomesL(d.e);aviso(n?`Está em: ${n}.`:'Está só em Todas.')}mostra();pede();if(d&&d.pr&&vista==='3d')prende()});
$('sl').addEventListener('click',e=>{const b=e.target.closest('button[data-l]');if(!b)return;const q=b.dataset.l,l=listaA(),i=+b.dataset.i,foco=()=>$('sl').querySelector('.lsa [aria-pressed=true]')?.focus();
 if(q==='abre'){escolheL(b.dataset.v);mostra();foco();pede()}
 else if(q==='nova'){let n=LST().l.length+1;while(LST().l.some(x=>x.nome===`Lista ${n}`))n++;const x=criaL(`Lista ${n}`);if(x){escolheL(x.id);mostra();const c=$('sl').querySelector('[data-l=nome]');c.focus();c.select();pede()}}
 else if(q==='poe')abreDL({l});
 else if(q==='de')abreDL({e:SV()[i]});
 else if(q==='tira'){const z=SV()[i];naLista(z,l.id,false);mostra();pede();aviso(`Tirada de ${l.nome}. Continua em Todas.`,()=>{naLista(z,l.id,true);mostra();pede()})}
 else if(q==='apaga'){const L=LST().l,j=L.indexOf(l),M=LST();L.splice(j,1);escolheL('');mostra();foco();pede();aviso('Lista apagada. As granadas continuam em Todas.',()=>{M.l.splice(j,0,l);M.a=l.id;gravaL();mostra();pede()})}});
$('sl').addEventListener('change',e=>{if(e.target.dataset.l!=='nome')return;const l=listaA(),v=e.target.value.trim();if(l&&v){l.nome=v;gravaL()}
 // sem redesenhar tudo: o clique que tirou o foco do nome ainda precisa achar o botão dele
 if(l){e.target.value=l.nome;const b=$('sl').querySelector('.lsa [aria-pressed=true]');if(b)b.firstChild.data=l.nome+' '}});
$('pl').onchange=()=>{escolheL($('pl').value);mostra();pede()};
