// ---------- editor do movimento gravado, como um editor de vídeo. Nada da gravação se perde: b.sg guarda só as partes que ficam, em segundos do original [[de, até], ...]
let ED=null;const MINP=.15,SALTO=40;
const fimB=b=>(b.tr.length-1)/16,sgB=b=>b.sg&&b.sg.length?b.sg:[[0,fimB(b)]],durB=b=>sgB(b).reduce((s,[a,z])=>s+z-a,0);
// segundo da edição para o segundo do original: [segundo, parte, quanto já andou nela]
function fonteB(b,u){const S=sgB(b);for(let i=0;i<S.length;i++){const d=S[i][1]-S[i][0];if(u<d||i===S.length-1)return[S[i][0]+Math.max(0,Math.min(d,u)),i,u];u-=d}}
// o contrário; null: esse pedaço foi cortado
function editB(b,x){let o=0;const S=sgB(b);for(let i=0;i<S.length;i++){const[a,z]=S[i];if(x>=a&&(x<z||i===S.length-1&&x<=z+1e-6))return o+x-a;o+=z-a}return null}
const pausaB=b=>ED?!ED.play||b.pz!=null&&b!==ED.b:b.pz!=null;
// lugar e mira gravados no segundo x do original
const posB=(b,x)=>{const L=b.tr,q=Math.max(0,Math.min(L.length-1,x*16)),i=Math.min(L.length-2,Math.floor(q)),f=q-i,A=L[i],B=L[i+1];return[0,1,2].map(k=>A[k]+(B[k]-A[k])*f).concat(A[3]+difA(B[3],A[3])*f,A[4]+(B[4]-A[4])*f)};
// quanto ele salta na emenda antes da parte i
const saltoB=(b,i)=>{const S=sgB(b);if(!i||S[i][0]-S[i-1][1]<1e-6)return 0;const A=posB(b,S[i-1][1]),B=posB(b,S[i][0]);return Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2])};
// emenda pequena: em vez de um tranco, ele escorrega do fim de uma parte para o começo da outra
function emendaB(b,i,u){if(!i||u>.16)return null;const s=saltoB(b,i);if(s>=SALTO)return null;const S=sgB(b);if(S[i][0]-S[i-1][1]<1e-6)return null;const A=posB(b,S[i-1][1]),B=posB(b,S[i][0]),f=u/.16,g=1-f*f*(3-2*f);return[A[0]-B[0],A[1]-B[1],A[2]-B[2],difA(A[3],B[3]),A[4]-B[4]].map(v=>v*g)}
// ---------- tela
const pzED=()=>Math.max(1,$('edt').clientWidth);
function abreED(b){if(!TN||vista!=='3d'||par||R3||GX)return aviso('Abra o 3D primeiro.');if(REC)paraP(1);EU.fechaPer(false);solta();tec3.clear();const p=posB(b,sgB(b)[0][0]);
 ED={b,T:0,play:false,arr:false,sel:0,des:[],ref:[],cy:p[3],cp:16,cd:230,zoom:0};AB=b;limpaED();$('toast').classList.remove('on');$('edm').hidden=false;document.body.classList.add('ed');EU.cala();painelED();$('edp').focus({preventScroll:true});pede()}
function fechaED(volta){const D=ED;if(!D)return;ED=null;$('edm').hidden=true;document.body.classList.remove('ed');const L=BN(),t=performance.now();limpaED();for(const b of L){if(b._t)b._t=t-D.T*1000;const e=ANB.get(b);if(e){e.uB=null;e.r=null}}gravaB();$('ob').hidden=true;pede();if(volta)EU.abrePer('b')}
// tira do mapa só o que as granadas dos bonecos deixaram
function limpaED(){if(TN){TN.vs=TN.vs.filter(v=>!v.bon);TN.sms=TN.sms.filter(e=>!e.ev)}EF=EF.filter(e=>!e.ev);RB.clear();for(const b of BN()){const e=ANB.get(b);if(e){e.uB=null;e.tiB=null}}}
const vaiED=t=>{const D=durB(ED.b);ED.T=Math.max(0,Math.min(D,t));limpaED();pede()},tocaED=v=>{if(v&&ED.T>=durB(ED.b)-.02)ED.T=0;if(v)limpaED();ED.play=v;botED();pede()};
const poeSG=(b,S)=>{if(S)b.sg=S;else delete b.sg};
function mudaED(f){const F=ED.b.sg;f();ED.des.push(F);if(ED.des.length>60)ED.des.shift();ED.ref=[];depoisED()}
function depoisED(){const S=sgB(ED.b);ED.sel=Math.max(0,Math.min(S.length-1,ED.sel));ED.T=Math.min(ED.T,durB(ED.b));limpaED();gravaB();painelED();pede()}
const desED=(A,B)=>{if(!A.length)return;B.push(ED.b.sg);poeSG(ED.b,A.pop());depoisED()};
function divideED(){const b=ED.b,[x,i]=fonteB(b,ED.T),S=sgB(b);if(x-S[i][0]<MINP||S[i][1]-x<MINP)return aviso('Leve a agulha para o meio de uma parte antes de dividir.');mudaED(()=>{b.sg=[...S.slice(0,i),[S[i][0],+x.toFixed(3)],[+x.toFixed(3),S[i][1]],...S.slice(i+1)];ED.sel=i+1})}
function apagaED(){const b=ED.b,S=sgB(b);if(S.length<2)return aviso('Esta é a única parte. Divida antes, ou arraste as pontas dela.');const i=ED.sel;mudaED(()=>{const t=S.slice(0,i).reduce((s,[a,z])=>s+z-a,0);b.sg=S.filter((_,j)=>j!==i);ED.T=t})}
const cortadoB=b=>!!b.sg&&(b.sg.length>1||b.sg[0][0]>.001||b.sg[0][1]<fimB(b)-.001);
// ---------- desenho da linha do tempo
const LED=()=>ED.zoom||durB(ED.b);
function botED(){const p=ED.play;$('edp').setAttribute('aria-label',p?'Pausar':'Reproduzir');$('edp').innerHTML=p?'<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14" stroke-width="4"/></svg>':'<svg viewBox="0 0 24 24"><path d="M7 4v16l13-8z" fill="currentColor"/></svg>'}
function painelED(){if(!ED)return;const b=ED.b,S=sgB(b),D=LED(),pc=v=>(v/D*100).toFixed(3)+'%',L=BN();botED();$('edh').textContent=`Editar ${nomeB(L.indexOf(b)).toLowerCase()}`;$('edz').disabled=!ED.des.length;$('edr').disabled=!ED.ref.length;$('edx').disabled=S.length<2;$('edo').disabled=!cortadoB(b);
 let o=0;$('edc').innerHTML=S.map(([a,z],i)=>{const d=z-a,s=saltoB(b,i),h=`<div class="pt${i===ED.sel?' on':''}" data-p="${i}" style="left:${pc(o)};width:${pc(d)}"><button type="button" data-p="${i}" aria-pressed="${i===ED.sel}" aria-label="Parte ${i+1} de ${S.length}, ${num(d)} segundos"></button><i data-l="0"></i><i data-l="1"></i></div>${s>=SALTO?`<em style="left:${pc(o)}" title="Neste corte ele salta de um lugar para o outro">salta ${cmT(s)}</em>`:''}`;o+=d;return h}).join('');
 $('edg').innerHTML=(b.ac||[]).filter(e=>e[1]==='j').map(e=>{const t=editB(b,e[0]);return t==null?'':`<span style="left:${pc(t)};--k:${KC[e[2]]}" title="${K[e[2]]}, ${num(t)} s">${ic(IG[e[2]],16)}</span>`}).join('');ondaED();agulhaED()}
// a onda é a velocidade dele: alta correndo, baixa parado. Por cima, tiros, pulos e a arma na mão
function ondaED(){const c=$('edn'),w=pzED(),h=c.clientHeight,d=devicePixelRatio||1;c.width=Math.round(w*d);c.height=Math.round(h*d);const y=c.getContext('2d');y.scale(d,d);const b=ED.b,L=b.tr,D=LED(),X=t=>t/D*w,R=18,H=h-R-4;
 y.font='600 12px Figtree,system-ui,sans-serif';y.fillStyle='#a9a9b2';y.textBaseline='top';const ps=[.5,1,2,5,10,20,30].find(s=>X(s)>=54)||60;for(let t=0;t<=D+.001;t+=ps){y.fillRect(Math.round(X(t)),12,1,5);y.textAlign=t===0?'left':X(t)>w-20?'right':'center';y.fillText(`${num(t,ps<1?1:0)} s`,X(t),0)}
 let o=0;for(const[a,z]of sgB(b)){const x0=X(o),x1=X(o+z-a);y.save();y.beginPath();y.roundRect(x0+1,R,Math.max(1,x1-x0-2),h-R,8);y.fillStyle='#2a2a32';y.fill();y.clip();y.beginPath();y.moveTo(x0,h);for(let x=x0;x<=x1+1;x+=2){const t=a+(x-x0)/w*D,i=Math.max(0,Math.min(L.length-2,Math.floor(t*16))),q=Math.min(1,Math.hypot(L[i+1][0]-L[i][0],L[i+1][1]-L[i][1])*16/250);y.lineTo(x,h-3-q*H*.62)}y.lineTo(x1,h);y.closePath();y.fillStyle='#ffe1005c';y.fill();
  y.fillStyle='#8fc4ff';for(let i=Math.ceil(a*16);i<z*16&&i<L.length;i++)if(L[i][6])y.fillRect(X(o+i/16-a),h-3,Math.max(1,w/D/16+.5),3);
  y.textAlign='left';let fx=-1;const ks=(b.ac||[]).filter(e=>e[1]==='k'),k0=ks.filter(e=>e[0]<=a).at(-1);for(const e of[k0&&[a,...k0.slice(1)],...ks.filter(e=>e[0]>a&&e[0]<z)]){if(!e)continue;const n=nomeArB(e[2]),x=X(o+e[0]-a)+8,l=y.measureText(n).width;if(x<fx||x+l>x1-4)continue;y.fillStyle='#f3f3ee';y.fillText(n,x,R+6);fx=x+l+10}
  y.fillStyle='#ff6a4d';for(const e of b.ac||[])if(e[1]==='t'&&e[0]>=a&&e[0]<z)y.fillRect(X(o+e[0]-a),R+22,2,9);y.restore();o+=z-a}}
function agulhaED(){const D=LED(),t=Math.min(ED.T,durB(ED.b)),s=`${num(t)} de ${num(durB(ED.b))} s`;$('edl').style.transform=`translateX(${(t/D*pzED()).toFixed(1)}px)`;if($('edu').textContent!==s)$('edu').textContent=s}
new ResizeObserver(()=>{if(ED)painelED()}).observe($('edt'));
// ---------- mexer na linha: clicar leva a agulha e escolhe a parte; as pontas aparam
let MED=null;$('edt').addEventListener('pointerdown',e=>{if(!ED||e.button)return;const a=e.target.closest('i[data-l]'),p=e.target.closest('[data-p]'),b=ED.b;e.preventDefault();$('edt').setPointerCapture(e.pointerId);ED.play=false;MED={x:e.clientX,F:ED.b.sg,m:'t'};
 if(a){const i=+a.parentNode.dataset.p,S=sgB(b);ED.sel=i;ED.zoom=durB(b);Object.assign(MED,{m:'p',i,l:+a.dataset.l,S})}else{if(p)ED.sel=+p.dataset.p;ED.arr=true;leED(e)}painelED();pede()});
const leED=e=>{const r=$('edt').getBoundingClientRect();vaiED((e.clientX-r.left)/r.width*LED())};
$('edt').addEventListener('pointermove',e=>{const M=MED;if(!ED||!M)return;const b=ED.b,dx=(e.clientX-M.x)/pzED()*LED();if(M.m==='t'){leED(e);agulhaED();return}if(!M.v&&Math.abs(e.clientX-M.x)<3)return;M.v=true;
 const S=M.S.map(s=>[...s]),s=S[M.i],o=S.slice(0,M.i).reduce((q,[a,z])=>q+z-a,0);if(M.l)s[1]=+Math.max(s[0]+MINP,Math.min(S[M.i+1]?S[M.i+1][0]:fimB(b),s[1]+dx)).toFixed(3);else s[0]=+Math.min(s[1]-MINP,Math.max(M.i?S[M.i-1][1]:0,s[0]+dx)).toFixed(3);b.sg=S;ED.T=M.l?o+s[1]-s[0]-.001:o;limpaED();painelED();pede()});
const largaED=()=>{const M=MED;MED=null;if(!ED||!M)return;ED.arr=false;ED.zoom=0;if(M.v){ED.des.push(M.F);ED.ref=[];depoisED()}else painelED()};$('edt').addEventListener('pointerup',largaED);$('edt').addEventListener('pointercancel',largaED);
// teclado e leitor de tela: o botão da parte também escolhe
$('edt').addEventListener('click',e=>{if(!ED||e.detail)return;const a=e.target.closest('button');if(!a)return;const p=+a.dataset.p;ED.sel=p;vaiED(sgB(ED.b).slice(0,p).reduce((s,[a,z])=>s+z-a,0));painelED();$('edt').querySelector(`button[data-p="${p}"]`)?.focus()});
$('edp').onclick=()=>tocaED(!ED.play);$('eds').onclick=divideED;$('edx').onclick=apagaED;$('edz').onclick=()=>desED(ED.des,ED.ref);$('edr').onclick=()=>desED(ED.ref,ED.des);$('edf').onclick=()=>fechaED(true);$('edo').onclick=()=>mudaED(()=>{delete ED.b.sg;ED.sel=0});
addEventListener('keydown',e=>{if(!ED||document.querySelector('dialog[open]')||/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName))return;const c=e.code,bt=e.target.tagName==='BUTTON',ct=e.ctrlKey||e.metaKey;if(c==='Tab'||bt&&c==='Enter'||e.altKey)return;if(bt&&c==='Space'&&e.target.closest('#edt'))return;e.stopImmediatePropagation();
 if(ct&&c==='KeyZ')e.shiftKey?desED(ED.ref,ED.des):desED(ED.des,ED.ref);else if(ct&&c==='KeyY')desED(ED.ref,ED.des);else if(ct)return;else if(c==='Space'){if(!e.repeat)tocaED(!ED.play)}else if(c==='KeyS')divideED();else if(c==='Delete'||c==='Backspace')apagaED();else if(c==='ArrowLeft'||c==='ArrowRight'){ED.play=false;botED();vaiED(ED.T+(c==='ArrowLeft'?-1:1)*(e.shiftKey?1:1/16))}else if(c==='Home'||c==='End')vaiED(c==='Home'?0:1e9);else if(c==='Escape')fechaED(true);e.preventDefault();pede()},true);
addEventListener('keyup',e=>{if(ED&&e.code==='Space'&&e.target.tagName==='BUTTON'&&!e.target.closest('#edt'))e.preventDefault()},true);
// ---------- câmera: gira em volta dele. Arraste para girar, roda para chegar perto
let CED=null;const c3E=$('c3');c3E.addEventListener('pointerdown',e=>{if(!ED)return;e.stopImmediatePropagation();e.preventDefault();c3.setPointerCapture(e.pointerId);CED={x:e.clientX,y:e.clientY}},true);c3E.addEventListener('pointermove',e=>{if(!ED)return;e.stopImmediatePropagation();if(!CED)return;ED.cy-=(e.clientX-CED.x)*.3;ED.cp=Math.max(-25,Math.min(85,ED.cp+(e.clientY-CED.y)*.25));CED={x:e.clientX,y:e.clientY};pede()},true);addEventListener('pointerup',()=>{CED=null});c3E.addEventListener('wheel',e=>{if(!ED)return;e.stopImmediatePropagation();e.preventDefault();ED.cd=Math.max(70,Math.min(1600,ED.cd*(e.deltaY>0?1.15:.87)));pede()},{capture:true,passive:false});
function camED(){const b=ED.b,a=ED.cp*rad,y=ED.cy*rad,c=[b.p[0],b.p[1],b.p[2]+18],v=[-Math.cos(a)*Math.cos(y),-Math.cos(a)*Math.sin(y),Math.sin(a)].map(q=>q*ED.cd);let f=1;if(W.varrer(...c,...v,5,5,VIS))f=Math.max(.1,sai(1)[0]-.03);return{p:c.map((q,i)=>q+v[i]*f),yaw:ED.cy,pit:ED.cp}}
// um quadro do editor: anda o relógio e, depois dos bonecos, troca a câmera
function passaED(dt){if(ED.play){ED.T+=dt;if(ED.T>=durB(ED.b)+.8)ED.T=0}agulhaED()}
function cenaED(o){const c=camED();o.mao=null;o.corpos=o.corpos.filter(x=>x.so!==1);if(o.fumos)o.fumos=longeF(o.fumos,c.p);return c}
