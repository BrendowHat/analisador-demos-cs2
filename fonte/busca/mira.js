// ---------- a mira na tela do 3D e o painel de configurar. Códigos e desenho em miras.js
const MIRA=(()=>{
 const{CS,arruma,le:le1,codigo,formas,pinta}=MIRAC,SITE={...CS,st:4,re:0,l:9,c:[93,255,106,255],oc:[0,0,0,150],h:900};
 // ---------- na tela do 3D: o quadrado da mira tem lado par e nasce do mesmo centro do 3D
 let M=SITE,ult='';try{M=arruma({...SITE,...JSON.parse(localStorage.getItem('mira')||'{}')})}catch(e){}
 // a mira do site tem sempre grossura par, para o meio dela cair no centro exato; a que a pessoa configura segue o arredondamento do jogo
 const deCasa=()=>JSON.stringify(M)===CASA,CASA=JSON.stringify(arruma(SITE));
 const guarda=()=>{try{localStorage.setItem('mira',JSON.stringify(M))}catch(e){}ult='';if(typeof pede==='function')pede()};
 // de: mira de outra pessoa, no replay
 function poe(on,d={},de){const c=$('mr');c.hidden=!on;if(!on)return;centraM();if(!CM.h)return;const m=de||M,L=formas(m,Math.round(CM.h),{...d,par:!de&&deCasa()});let[x,y]=[0,0];if(m.re&&d.pu){const e=CM.h/2/(d.f||.75);x=Math.round(-Math.tan(d.pu[1]*rad)*e);y=Math.round(Math.tan(d.pu[0]*rad)*e);if(Math.hypot(x,y)<=1)x=y=0}
  const id=JSON.stringify([L,x,y,CM.id,m.c,m.oc,m.o]);if(id===ult)return;ult=id;const n=pinta(c,m,L),r=devicePixelRatio||1,s=c.style;s.width=s.height=2*n/r+'px';s.left=CM.x+(x-n)/r+'px';s.top=CM.y+(y-n)/r+'px'}
 // ---------- painel: aba Mira do Meu personagem
 const EST=['Cruz dinâmica','Círculo dinâmico','Cruz dinâmica (clássica)','Círculo estático','Cruz estática','Cruz dinâmica (antiga)','Apenas ponto','Quadrante dinâmico','Quadrado estático','Quadrante estático'],
  // [opção, nome, mínimo, máximo, passo, em que tipos aparece]
  OPS=[['l','Tamanho',0,64,1,[0,2,4,5,7]],['th','Espessura',0,16,1],['g','Espaçamento',0,64,1,[2,3,4,5,7,8,9]],['ra','Tamanho do quadrante',0,1,.01,[9]],['li','Limite da variação dinâmica',0,255,1,[0,1,7]],['sd','Distância de separação',0,32,1,[2]],['ra','Tamanho do pedaço exterior',0,1,.01,[2]],['is','Opacidade do pedaço interior',0,1,.01,[2]],['os','Opacidade do pedaço exterior',.3,1,.01,[2]]],
  CHS=[['dot','Ponto central',[0,1,2,3,4,5,7,8,9]],['t','Sem a linha de cima',[0,2,4,5,7]],['re','Seguir coice']],tem=(L)=>!L||L.includes(M.st),hex=c=>'#'+c.slice(0,3).map(v=>v.toString(16).padStart(2,'0')).join(''),CORES=[[0,255,0],[93,255,106],[0,255,255],[255,255,0],[255,60,200],[255,60,40],[255,255,255]],pm=$('pmi');
 let anda=0,assina='';const pct=(v,p)=>p<1?Math.round(v*100)+'%':v;
 function opcoes(){const Z=OPS.filter(o=>tem(o[5]));assina=M.st+'|'+M.o;$('mio').innerHTML=Z.map(([q,n,a,b,p])=>{if(q==='g'&&M.st===2)a=-10;return`<label class="mir"><span>${n}</span><output>${pct(M[q],p)}</output><input type="range" data-m="${q}" min="${Math.min(a,M[q])}" max="${Math.max(b,M[q])}" step="${p}" value="${M[q]}"></label>`}).join('')
   +`<div class="mir"><span id="mict">Contorno</span><div class="seg" id="mic" role="group" aria-labelledby="mict">${[[0,'Sem'],[2,'Meio'],[1,'Completo']].map(([v,n])=>`<button type="button" data-c="${v}" aria-pressed="${M.o===v}">${n}</button>`).join('')}</div></div>`
   +CHS.filter(c=>tem(c[2])).map(([q,n])=>`<label class="cx"><input type="checkbox" data-m="${q}"${M[q]?' checked':''}> ${n}</label>`).join('')
   +[['c','Cor'],...(M.o?[['oc','Cor do contorno']]:[])].map(([q,n])=>`<div class="mir"><span>${n}</span><div class="mik">${q==='c'?CORES.map(c=>`<button type="button" class="bol" data-k="${c}" style="--k:rgb(${c})" aria-label="Cor ${hex(c)}" aria-pressed="${c.every((v,i)=>v===M.c[i])}"></button>`).join(''):''}<input type="color" data-q="${q}" value="${hex(M[q])}" aria-label="${n}, qualquer cor"></div></div><label class="mir"><span>${q==='c'?'Opacidade':'Opacidade do contorno'}</span><output>${Math.round(M[q][3]/2.55)}%</output><input type="range" data-a="${q}" min="0" max="255" value="${M[q][3]}"></label>`).join('')}
 function painel(){if(pm.hidden)return;$('mis').value=M.st;opcoes();$('mid').parentNode.hidden=![0,1,2,5,7].includes(M.st);previa(0)}
 // prévia no tamanho de verdade da tela do 3D. Mexendo, usa o mesmo vaivém da prévia do jogo
 let kc=0,kp=0,ka=0;function previa(t){// parada: a mira de quem está de pé com a AK-47
  const c=$('mip'),b=c.parentNode.getBoundingClientRect(),r=devicePixelRatio||1,d={...MIRAC.PE,par:deCasa()};if(!b.width)return;if(anda&&t){d={};const s=t/1000;if(M.st===2)d.S=Math.max(0,Math.sin(s)*.15);else if(M.st===5){if(s>kp){kc=Math.min(25,kc+15);kp=s+.2+Math.random()*.4}kc=Math.max(0,kc-42*Math.min(.1,s-ka));ka=s;d.k=kc}else d.S=Math.abs(Math.sin(s))*.1}centraM();const W1=Math.round(b.width*r),n=pinta(c,M,formas(M,Math.round(CM.h||innerHeight*r),d),W1>>4<<3),x=Math.round((b.left+b.width/2)*r)/r-b.left,y=Math.round((b.top+b.height/2)*r)/r-b.top;c.style.cssText=`width:${2*n/r}px;height:${2*n/r}px;left:${x-n/r}px;top:${y-n/r}px`}
 const laco=t=>{if(!anda||pm.hidden||$('per').hidden){anda=0;return}previa(t);requestAnimationFrame(laco)};
 function mudou(tudo){guarda();if(tudo||assina!==M.st+'|'+M.o)painel();else if(!anda)previa(0)}
 function troca(m,s){const a=M;M=arruma(m);mudou(true);aviso(s,()=>{M=a;mudou(true)})}
 function importa(){const e=$('mix'),r=le1(e.value),z=$('mie');z.hidden=!!r;if(!r){z.textContent=e.value.trim()?'Este código não funciona. Copie de novo no CS2, em Compartilhar ou importar, nas configurações da mira.':'Cole aqui o código da mira.';e.setAttribute('aria-invalid','true');e.focus();return false}e.removeAttribute('aria-invalid');e.value='';troca(r.m,r.ap?'Mira importada. O código é da época do CS:GO, então o tamanho pode variar um pouco.':'Mira importada.');return true}
 $('mis').innerHTML=EST.map((n,i)=>`<option value="${i}">${n}</option>`).join('');$('mis').onchange=()=>{M.st=+$('mis').value;mudou(true)};
 $('mif').onsubmit=e=>{e.preventDefault();importa()};$('mix').oninput=()=>{$('mie').hidden=true;$('mix').removeAttribute('aria-invalid')};
 $('mil').onclick=async()=>{const s=codigo(M);try{await navigator.clipboard.writeText(s);aviso('Código copiado. No CS2, cole em Compartilhar ou importar.')}catch(e){$('mix').value=s;$('mix').select();aviso('O navegador não deixou copiar. O código está no campo: aperte Ctrl + C.')}};
 $('mio').oninput=e=>{const t=e.target,{m,a,q}=t.dataset;if(m)M[m]=t.type==='checkbox'?+t.checked:+t.value;else if(a)M[a][3]=+t.value;else if(q)M[q]=[1,3,5].map(i=>parseInt(t.value.slice(i,i+2),16)).concat(M[q][3]);else return;const o=t.parentNode.querySelector('output');if(o)o.textContent=a?Math.round(t.value/2.55)+'%':pct(+t.value,+t.step);if(q==='c')for(const b of $('mio').querySelectorAll('.bol'))b.setAttribute('aria-pressed',b.dataset.k===M.c.slice(0,3).join());mudou()};
 $('mio').onclick=e=>{const b=e.target.closest('[data-c],[data-k]');if(!b)return;const k=b.dataset.k,c=b.dataset.c;if(k)M.c=[...k.split(',').map(Number),M.c[3]];else M.o=+c;mudou(true);const f=$('mio').querySelector(k?`[data-k="${k}"]`:`[data-c="${c}"]`);if(f)f.focus({preventScroll:true})};
 $('mid').onchange=()=>{anda=+$('mid').checked;kp=ka=kc=0;if(anda)requestAnimationFrame(laco);else previa(0)};
 $('mir1').onclick=()=>troca(SITE,'Voltou a mira do site.');$('mir2').onclick=()=>troca(CS,'Mira padrão do CS2.');
 return{poe,painel,usa:troca,para(){anda=0;$('mid').checked=false},le:le1,codigo,formas,pinta,arruma,SITE,CS,get m(){return M},set m(v){M=arruma(v);mudou(true)}}})();
