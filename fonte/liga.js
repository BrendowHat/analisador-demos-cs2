// ---------- ligação com o CS2, igual em todas as páginas. Dois caminhos:
// pasta: o navegador grava direto em DemosCS2 (Chrome, Edge, Opera e parecidos)
// copia: o site copia o pacote e o receber-do-site.bat, aberto no PC, grava (Firefox, Brave, Steam e qualquer outro)
const LIGA=(()=>{const le=k=>{try{return localStorage.getItem(k)}catch(e){return null}},poe=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}},temPasta=!!window.showDirectoryPicker&&!navigator.brave&&!/Valve|Steam/i.test(navigator.userAgent);
 const db=()=>new Promise((ok,no)=>{const q=indexedDB.open('analisador-cs2-pasta',1);q.onupgradeneeded=()=>q.result.createObjectStore('h');q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)});
 const pasta=async v=>{const d=await db();return new Promise((ok,no)=>{const s=d.transaction('h',v?'readwrite':'readonly').objectStore('h'),q=v?s.put(v,'h'):s.get('h');q.onsuccess=()=>ok(q.result);q.onerror=()=>no(q.error)})};
 const modo=()=>le('cs2modo')||(temPasta?'pasta':'copia'),nav=()=>{const u=navigator.userAgent;return/Valve|Steam/i.test(u)?'Steam':navigator.brave?'Brave':/Firefox/.test(u)?'Firefox':/OPR\//.test(u)?'Opera':/Edg\//.test(u)?'Edge':/Vivaldi/.test(u)?'Vivaldi':/Chrome\//.test(u)?'Chrome':/Safari/.test(u)?'Safari':'outro'};
 async function versao(h){try{return(await(await(await h.getFileHandle('ligado.txt')).getFile()).text()).trim()}catch(e){return''}}
 const serve=v=>/^versao [45]$/.test(v);
 async function copia(t){try{await navigator.clipboard.writeText(t);return true}catch(e){}const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;left:0;top:0;opacity:0';(document.querySelector('dialog[open]')||document.body).append(a);a.focus();a.select();let ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return ok}
 const junta=L=>`#ANALISADOR-CS2 1 ${Date.now()}\n`+L.map(([n,t])=>`#ARQUIVO ${n}\n${t.replace(/\s+$/,'')}\n`).join('')+'#FIM\n';
 // devolve 'pasta', 'copia', 'falta' (ainda não ligou), 'nao' (sem permissão) ou 'erro'
 async function manda(L){if(modo()==='copia'){if(le('cs2copia')!=='1')return'falta';return await copia(junta(L))?'copia':'erro'}
  let h=null;try{h=await pasta()}catch(e){}if(!h||!window.showDirectoryPicker)return'falta';
  try{if(await h.queryPermission({mode:'readwrite'})!=='granted'&&await h.requestPermission({mode:'readwrite'})!=='granted')return'nao';if(!serve(await versao(h)))return'falta';
   for(const[n,t]of L){let d=h;const p=n.split('/'),f=p.pop();for(const x of p)d=await d.getDirectoryHandle(x,{create:true});const w=await(await d.getFileHandle(f,{create:true})).createWritable();await w.write(t);await w.close()}return'pasta'}catch(e){console.error(e);return e.name==='NotFoundError'?'falta':'erro'}}
 return{modo,poeModo:m=>poe('cs2modo',m),nav,temPasta,pasta,versao,serve,manda,copia,le,poe,junta,ok:async()=>modo()==='copia'?le('cs2copia')==='1':!!(await pasta().catch(()=>null)),
  // frase para quem mandou; tecla: o que apertar no jogo
  diz:(r,tecla)=>r==='pasta'?`Pronto. No CS2, aperte ${tecla}.`:r==='copia'?`Copiado. Com o receptor aberto no PC, vá ao CS2 e aperte ${tecla}.`:r==='nao'?'Sem permissão para gravar na pasta. Clique de novo e permita.':'Não consegui mandar. Abra Ligar com o CS2 e confira a ligação.',
  guia:(m,g,l)=>[[`treinos/Analisador/${m}.txt`,g],['lista.txt',l],['guia.txt',`exec demos/lista.txt\nannotation_load ${m}\n`],['pos.txt','ad_prox\n']]}})();
