// ---------- teclas que a pessoa troca, iguais em todas as páginas. Fica antes dos outros ouvintes de teclado
// os comandos continuam lendo a tecla de fábrica (e.code e e.key); aqui a tecla apertada vira a de fábrica do comando que ela faz agora
// guardado em localStorage 'teclas': {grupo:{tecla de fábrica:[tecla escolhida, nome dela]}}, só o que mudou
const BIND=(()=>{
 const NM={Space:'Espaço',ControlLeft:'Ctrl',ControlRight:'Ctrl direito',ShiftLeft:'Shift',ShiftRight:'Shift direito',AltLeft:'Alt',ArrowRight:'→',ArrowLeft:'←',ArrowUp:'↑',ArrowDown:'↓',Delete:'Del',Period:'.',Comma:',',Equal:'=',Minus:'-',Backquote:"'",CapsLock:'Caps Lock',PageUp:'Page Up',PageDown:'Page Down',NumpadAdd:'Num +',NumpadSubtract:'Num -',NumpadMultiply:'Num *',NumpadDivide:'Num /',NumpadEnter:'Num Enter',NumpadDecimal:'Num ,',Mouse3:'Botão do meio',Mouse4:'Mouse 4',Mouse5:'Mouse 5',RodaCima:'Roda ↑',RodaBaixo:'Roda ↓'},
  KY={Space:' ',Period:'.',Comma:',',Equal:'=',Minus:'-',Backquote:"'"},
  key=c=>KY[c]||(/^Key/.test(c)?c[3].toLowerCase():/^(Digit|Numpad)\d$/.test(c)?c.at(-1):c.replace(/Left$|Right$/,m=>/^Arrow/.test(c)?m:'')),
  nome=c=>NM[c]||(/^Key/.test(c)?c[3]:/^Digit/.test(c)?c[5]:/^Numpad\d/.test(c)?'Num '+c[6]:c);
 // [parte, [o que faz, teclas de fábrica]...]
 const G={
  jogo:['Treino 3D',['Andar',['Para a frente','KeyW'],['Para trás','KeyS'],['Para a esquerda','KeyA'],['Para a direita','KeyD'],['Pular','Space'],['Agachar. A segunda também agacha o boneco da mira','ControlLeft','KeyC'],['Andar devagar','ShiftLeft'],['Voar e voltar a andar','AltLeft']],
   ['Granadas',['HE','Digit6'],['Bang','Digit7'],['Smoke','Digit8'],['Molotov','Digit0'],['Repetir a última','Digit5'],['Apagar todas','Backquote']],
   ['Armas',['Arma','Digit1'],['Pistola','Digit2'],['Faca','Digit3'],['Granada. De novo, a próxima','Digit4'],['Recarregar','KeyR'],['Inspecionar','KeyF'],['Meu personagem','Period']],
   ['Marcar',['Jogo daqui','KeyE'],['Um lugar ou vários','Comma'],['Pintar o alvo. Na mira do boneco, troca o papel','KeyG'],['Mudar o objetivo','KeyU'],['Apagar o alvo ou o boneco da mira','Backspace','Delete'],['Procurar','Enter']],
   ['Lineups',['Próximo','ArrowRight','ArrowDown'],['Anterior','ArrowLeft','ArrowUp'],['Marcar e desmarcar','KeyX'],['Ir ao lugar','KeyT'],['Voltar para onde estava','Home'],['Assistir','KeyQ'],['Só parado','Numpad1'],['Só andando','Numpad2'],['Só correndo','Numpad3'],['Só sem pulo','Numpad4'],['Só com pulo','Numpad5'],['Só W no pulo','Numpad6']],
   ['Guardar',['Salvar','KeyK'],['Listas','Equal'],['Pôr no pacote','KeyP'],['Testar no CS2','KeyO'],['Copiar setpos','KeyI']],
   ['Bonecos',['Pôr um boneco','KeyB'],['Gravar um que copia você','Digit9'],['Menu dos bonecos','Minus'],['Melhor granada contra ele','KeyJ']],
   ['Em grupo',['Mostrar o lineup, ou ir ao que mostraram','F2'],['Marcar um ponto','F3'],['Contagem da execução','F4'],['Rever a execução','F6']],
   ['Tela',['Câmera. Na mira do boneco, troca CT e TR','KeyV'],['Ajudas. Na mira do boneco, colete','KeyH'],['Mira de alinhamento','KeyL'],['Detalhe do 3D. Na mira do boneco, olhar para mim','KeyN'],['Mapa ou 3D','KeyM'],['Tela cheia','KeyY'],['Lista de atalhos','KeyZ']]],
  rep2:['Replay 2D',['Tempo',['Reproduzir ou pausar','Space'],['Voltar 5 segundos','ArrowLeft'],['Avançar 5 segundos','ArrowRight'],['Lance anterior','Comma'],['Próximo lance','Period'],['Round anterior','ArrowUp'],['Próximo round','ArrowDown']],
   ['Mapa',['Para cima','KeyW'],['Para baixo','KeyS'],['Para a esquerda','KeyA'],['Para a direita','KeyD'],['Aproximar','Equal'],['Afastar','Minus'],['Mapa inteiro','Digit0'],['Nomes','KeyN'],['Rastros','KeyR'],['Sons','KeyM']]],
  rep3:['Replay 3D',['Tempo e câmera',['Reproduzir ou pausar','Space'],['Voltar','ArrowLeft'],['Avançar','ArrowRight'],['Trocar a câmera','KeyC'],['Sons','KeyM'],['Ver a granada de novo','KeyR']],
   ['Câmera livre',['Para a frente','KeyW'],['Para trás','KeyS'],['Para a esquerda','KeyA'],['Para a direita','KeyD'],['Subir','KeyE'],['Descer','KeyQ'],['Mais rápido','ShiftLeft']]],
  quadro:['Mapa e estratégias',['Mapa 2D',['Assistir ou parar','Space'],['Selecionar','KeyV'],['Desenhar','KeyD'],['Granada','KeyG'],['Texto','KeyT'],['Achar lineup','KeyL'],['Apagar o que está marcado','Delete','Backspace']]]};
 const fab=g=>G[g].slice(1).flatMap(p=>p.slice(1).flatMap(l=>l.slice(1))),FAB=Object.fromEntries(Object.keys(G).map(g=>[g,new Set(fab(g))])),
  oQue=(g,s)=>{for(const p of G[g].slice(1))for(const l of p.slice(1))if(l.indexOf(s)>0)return l[0].split('.')[0]};
 // nome na tela de cada tecla de fábrica, como os textos do site escrevem
 const ROT=Object.fromEntries(Object.keys(G).map(g=>[g,Object.fromEntries([...FAB[g]].map(c=>[nome(c),c]))]));ROT.rep2['+']='Equal';ROT.rep2['−']='Minus';
 const limpo=s=>String(s).slice(0,16).replace(/[<>&"]/g,c=>({'<':'‹','>':'›','&':'＆','"':'″'}[c]));
 let B={};
 function le(){B={};let o=null;try{o=JSON.parse(localStorage.getItem('teclas'))}catch(e){}
  for(const g in G){const b=B[g]={},u=new Set;for(const[s,v]of Object.entries(o&&o[g]||{}))if(FAB[g].has(s)&&Array.isArray(v)&&typeof v[0]==='string'&&v[0]!==s)b[s]=[v[0],limpo(v[1]||nome(v[0]))];
   // guardado estragado, com a mesma tecla em dois comandos: volta tudo ao padrão nesse grupo
   for(const s of FAB[g]){const c=de(g,s);if(u.has(c)){B[g]={};break}u.add(c)}}}
 const de=(g,s)=>B[g][s]?B[g][s][0]:s,rot=(g,s)=>B[g][s]?B[g][s][1]:g==='rep2'&&s==='Equal'?'+':nome(s);le();
 const grava=()=>{const o={};for(const g in B)if(Object.keys(B[g]).length)o[g]=B[g];try{Object.keys(o).length?localStorage.setItem('teclas',JSON.stringify(o)):localStorage.removeItem('teclas')}catch(e){}};
 // quem já usava a tecla fica com a que este comando largou, para nada ficar sem tecla
 function poe(g,s,c,n){const a=[de(g,s),rot(g,s)],o=[...FAB[g]].find(x=>x!==s&&de(g,x)===c),um=(x,v)=>{if(v[0]===x)delete B[g][x];else B[g][x]=v};um(s,[c,limpo(n)]);if(o)um(o,a);grava();mudou();return o&&[oQue(g,o),a[1]]}
 // ---------- textos: t troca o nome da tecla de fábrica pelo da escolhida; k devolve em <kbd>
 const um=(g,q)=>{const c=ROT[g][q];return c&&B[g][c]?rot(g,c):q},t=(g,s)=>ROT[g][s]?um(g,s):s.replace(/Num \d|[^\s+]+/g,q=>um(g,q)),k=(g,s)=>`<kbd>${t(g,s)}</kbd>`;
 // textos fixos da página: [seletor, grupo]. data-f no kbd: tecla que não troca
 const FX=[];const pinta=()=>{for(const[q,g]of FX)for(const e of document.querySelectorAll(q+' kbd:not([data-f])')){e.dataset.t??=e.textContent;e.textContent=um(g,e.dataset.t)}for(const e of document.querySelectorAll('[data-so]')){const[g,s]=e.dataset.so.split(' ');e.hidden=!!B[g][s]}};
 const API={onde:null,preso:()=>!!document.pointerLockElement,livreRoda:()=>true,muda:null,t,k,textos(q,g){FX.push([q,g]);pinta()},abre,de};
 function mudou(){pinta();API.muda&&API.muda();dispatchEvent(new Event('teclas'))}
 // ---------- a troca, antes de todo mundo
 // devolve a tecla de fábrica, '' se a tecla ficou sem função, ou null para deixar passar como veio
 function trad(P,x){const o=API.onde&&API.onde(P);if(!o)return null;const[g,f]=o,el=x&&x.composedPath()[0],vale=s=>!f||f.has(s);
  if(!API.preso()&&el&&el.closest){if(/^(Space|Enter)$/.test(P)&&el.closest('button,summary,a'))return null;if(/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName)&&el.type!=='checkbox'&&(g!=='rep3'||/^Arrow/.test(P)))return null}
  for(const s in B[g])if(B[g][s][0]===P&&vale(s))return s;return B[g][P]&&vale(P)?'':null}
 const seg=new Map,MOD=/^(Control|Shift|Alt)/;
 function troca(e){const P=e.code;if(!P||P==='Tab'||P==='Escape')return;let s;if(seg.has(P)&&(e.type==='keyup'||e.repeat))s=seg.get(P);else if(e.type==='keyup')return;else{s=(e.ctrlKey||e.metaKey||e.altKey)&&!MOD.test(P)&&!API.preso()?null:trad(P,e);seg.set(P,s)}
  if(e.type==='keyup')seg.delete(P);if(s===null)return;const d=(n,v)=>Object.defineProperty(e,n,{value:v,configurable:true});
  d('code',s);d('key',s?key(s):'Unidentified');if(MOD.test(P))for(const m of['ctrlKey','shiftKey','altKey'])d(m,false);
  // o foco pode estar num botão, que só entende a tecla dele
  if(s){d('target',document.body);d('composedPath',()=>[document.body,document.documentElement,document,window]);e.preventDefault()}}
 addEventListener('keydown',e=>{if(!ouve)return troca(e);e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)ouviu(e.code,e.key)},true);
 addEventListener('keyup',e=>{if(e.code===mudo){mudo='';e.preventDefault();e.stopImmediatePropagation();return}troca(e)},true);addEventListener('blur',()=>seg.clear());
 // ---------- mouse: botão do meio, 4 e 5 e a roda viram tecla, só quando foram escolhidos
 const BT={1:'Mouse3',3:'Mouse4',4:'Mouse5'},aperta=(t,c,e)=>(document.activeElement||document.body).dispatchEvent(new KeyboardEvent(t,{code:c,key:c,shiftKey:!!e&&e.shiftKey,bubbles:true,cancelable:true})),para=e=>{e.preventDefault();e.stopImmediatePropagation()},bot=new Set;let tR=0;
 addEventListener('pointerdown',e=>{const c=BT[e.button];if(c&&(ouve||trad(c)))e.stopImmediatePropagation()},true);
 addEventListener('mousedown',e=>{const c=BT[e.button];if(!c)return;if(ouve){para(e);bot.add(c);return ouviu(c)}if(!trad(c))return;para(e);bot.add(c);aperta('keydown',c,e)},true);
 for(const n of['mouseup','auxclick'])addEventListener(n,e=>{const c=BT[e.button];if(!c||!bot.has(c))return;para(e);if(n==='mouseup'){if(seg.has(c))aperta('keyup',c);setTimeout(()=>bot.delete(c),50)}},true);
 addEventListener('wheel',e=>{if(!e.deltaY)return;const c=e.deltaY<0?'RodaCima':'RodaBaixo';if(ouve){if(ouve.g==='jogo'){para(e);ouviu(c)}return}if(!API.preso()||!API.livreRoda()||!trad(c))return;para(e);const q=performance.now();if(q-tR<70)return;tR=q;aperta('keydown',c,e);setTimeout(()=>aperta('keyup',c),50)},{capture:true,passive:false});
 // ---------- a tela de trocar
 let dl=null,ga='jogo',ouve=null,mudo='';
 const CSS=`:root #tkd{box-sizing:border-box;width:min(620px,calc(100vw - 24px));max-width:none;height:min(760px,calc(100dvh - 32px));background:#1b1b21;color:#fff;border:0;border-radius:26px;padding:22px!important;overflow:hidden;font:400 16px/1.4 var(--tx)}#tkd[open]{display:flex;flex-direction:column}#tkd::backdrop{background:#0b0b0dbf}#tkd h2{margin:0 0 4px;font:800 22px/1.2 var(--tx)}#tkd h3{margin:20px 0 4px;font:600 15px/1.3 var(--tx);color:#ffe100}#tkd p{margin:0;color:#b9b9c2;font-size:15px}#tkd button{font:600 15px var(--tx);color:#fff;background:#2a2a32;border:0;border-radius:12px;min-height:40px;padding:0 14px;cursor:pointer}#tkd .tkg{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 0}#tkd .tkg button{border-radius:99px;min-height:38px}#tkd .tkg button[aria-pressed=true]{background:#f3f3ee;color:#0b0b0d}#tkl{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;margin:8px -8px 0 0;padding:0 8px 12px 0;scrollbar-width:thin;scrollbar-color:#3a3a44 transparent}#tkl>div{display:flex;align-items:center;gap:10px;padding:4px 0;border-bottom:1px solid #ffffff12}#tkl>div>span:first-child{flex:1;min-width:0}#tkl .tkb{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:6px;flex:none;max-width:60%}#tkl button{min-width:58px}#tkl button.m{box-shadow:inset 0 0 0 2px #ffe100}#tkl button.o{background:#ffe100;color:#0b0b0d}#tkd :focus-visible{outline:2px solid #ffe100;outline-offset:2px}#tkl :focus-visible{outline-offset:-2px;outline-color:#fff}#tkn{min-height:44px;display:flex;align-items:center;padding:6px 0}#tkf{display:flex;justify-content:space-between;gap:8px}#tkd #tkp{background:#ffe100;color:#0b0b0d}#tkd button:disabled{opacity:.4;cursor:default}@media(hover:hover){#tkd button:not(:disabled):not(.o):not([aria-pressed=true]):not(#tkp):hover{background:#3a3a44}}@media(pointer:coarse){#tkd button{min-height:44px}}`;
 const $q=q=>dl.querySelector(q),diz=s=>{$q('#tkn').textContent=s},DICA='Clique numa tecla e aperte a nova.';
 function monta(){dl=document.createElement('dialog');dl.id='tkd';dl.setAttribute('aria-labelledby','tkt');const st=document.createElement('style');st.textContent=CSS;document.head.append(st);
  dl.innerHTML=`<h2 id="tkt">Trocar teclas</h2><p>Vale só neste navegador. No Treino 3D também dá para usar os botões 4 e 5 e a roda do mouse.</p><div class="tkg" role="group" aria-label="Onde">${Object.keys(G).map(g=>`<button type="button" data-g="${g}">${G[g][0]}</button>`).join('')}</div><div id="tkl"></div><p id="tkn" role="status"></p><div id="tkf"><button type="button" id="tkz">Voltar ao padrão</button><button type="button" id="tkp">Pronto</button></div>`;document.body.append(dl);
  dl.addEventListener('click',e=>{const b=e.target.closest('button');if(e.target===dl){const r=dl.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dl.close();return}if(!b)return void(ouve&&larga());if(b.dataset.g){ga=b.dataset.g;ouve=null;diz(DICA);lista();$q('#tkl').scrollTop=0}else if(b.dataset.s){const era=ouve&&ouve.s===b.dataset.s;larga();if(!era){ouve={g:ga,s:b.dataset.s};const n=$q(`[data-s="${ouve.s}"]`);n.classList.add('o');n.textContent='Aperte';n.focus({preventScroll:true});diz(`Aperte a nova tecla de “${oQue(ga,b.dataset.s)}”. Esc cancela.`)}}else if(b.id==='tkz'){ouve=null;B[ga]={};grava();mudou();lista();diz(`${G[ga][0]}: teclas de volta ao padrão.`)}else dl.close()});
  dl.addEventListener('close',()=>{ouve=null})}
 const larga=()=>{if(ouve){const s=ouve.s;ouve=null;lista();foca(s);diz(DICA)}},foca=s=>$q(`[data-s="${s}"]`)?.focus({preventScroll:true});
 function lista(){for(const b of dl.querySelectorAll('[data-g]'))b.setAttribute('aria-pressed',b.dataset.g===ga);$q('#tkl').innerHTML=G[ga].slice(1).map(p=>`<h3>${p[0]}</h3>`+p.slice(1).map(l=>`<div><span>${l[0]}</span><span class="tkb">${l.slice(1).map(s=>`<button type="button" data-s="${s}"${B[ga][s]?' class="m"':''} aria-label="${l[0]}: ${rot(ga,s)}. Trocar">${rot(ga,s)}</button>`).join('')}</span></div>`).join('')).join('');$q('#tkz').disabled=!Object.keys(B[ga]).length}
 function ouviu(c,q){const{g,s}=ouve;mudo=/^(Mouse|Roda)/.test(c)?'':c;if(c==='Escape')return larga();
  if(!c||/^(Tab|Meta|F11$|F12$|PrintScreen|AltRight|ContextMenu|Unidentified)/.test(c))return diz('Essa tecla é do navegador ou do Windows. Aperte outra, ou Esc para cancelar.');
  if(g!=='jogo'&&/^(Control|Alt|Mouse3)/.test(c))return diz('Aqui essa não dá, porque mistura com atalhos do navegador e do mapa. Aperte outra, ou Esc para cancelar.');
  // letra e sinal pelo que está escrito no teclado da pessoa
  const n=q&&q.length===1&&q!==' '&&!/^Numpad/.test(c)?q.toUpperCase():nome(c);ouve=null;const o=poe(g,s,c,n);lista();foca(s);diz(`${oQue(g,s)}: ${n}.${o?` “${o[0]}” ficou com ${o[1]}.`:''}`)}
 function abre(g){if(!dl)monta();for(const d of document.querySelectorAll('dialog[open]'))d.close();if(document.pointerLockElement)document.exitPointerLock();ga=g||'jogo';ouve=null;lista();diz(DICA);dl.showModal();$q('#tkl').scrollTop=0}
 addEventListener('storage',e=>{if(e.key==='teclas'||e.key===null){le();mudou();if(dl&&dl.open&&!ouve)lista()}});
 return API})();
