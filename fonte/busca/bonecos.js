// ---------- bonecos de teste, dano e cegueira. Os números saíram de 3 demos de campeonato (dust2, ancient, cache):
// bang: 5,35 s na cara, cai em linha reta até 0 a 3000 unidades; 70% de lado, 40% de canto, 20% de costas. Erro mediano de 0,003 s em 425 casos
// HE: 98,7 x exp(-d²/2·114,4²), colete segura 40%. Erro médio de 1,4 de vida em 98 casos
// fogo: um tranco a cada 0,2 s, tirando 1, 2, 3, 4, 4, 5, 6, 7 e depois 8 sempre; colete não ajuda
const CEGA=0b100001011,COLR={T:[.86,.36,.13],CT:[.24,.52,.86]};
const linhaR=(a,b)=>{const d=b.map((v,i)=>v-a[i]);return W.varrer(...a,...d,0,0,CEGA)?sai(1)[0]:1};
function cegaDe(q,e,yaw,pit){const v=q.map((c,i)=>c-e[i]),D=Math.max(1,Math.hypot(...v));if(D>=3000)return 0;const a=pit*rad,w=yaw*rad,dot=(v[0]*Math.cos(a)*Math.cos(w)+v[1]*Math.cos(a)*Math.sin(w)-v[2]*Math.sin(a))/D;let f=linhaR(q,e)>.99?1:0;
 // sem linha direta, o jogo ainda testa um ponto acima e dois dos lados do estouro: cada um vale um sexto
 if(!f){const F=v.map(c=>-c/D),h=Math.hypot(F[0],F[1])||1e-6,r=[F[1]/h,-F[0]/h,0],u=[-F[2]*F[0]/h,-F[2]*F[1]/h,h];for(const o of[u.map(c=>c*50),r.map((c,i)=>c*75+u[i]*10),r.map((c,i)=>-c*75+u[i]*10)]){const s=linhaR(q,q.map((c,i)=>c+o[i]))*.99;if(linhaR(q.map((c,i)=>c+o[i]*s),e)>.99)f+=.167}}
 return(dot>=.6?5.35:dot>=.3?3.745:dot>=-.2?2.14:1.07)*(1-D/3000)*f}
const altB=b=>b.ag?54:72,olhoB=b=>[b.p[0],b.p[1],b.p[2]+(b.ag?46.05:64.06)];
function danoHE(q,p,alt,colete){const L=[[p[0],p[1],p[2]+alt/2],[p[0],p[1],p[2]+alt-8],[p[0],p[1],p[2]+8]];const Q=[q[0],q[1],q[2]+2];if(!L.some(e=>linhaR(Q,e)>.99))return 0;const d2=(q[0]-p[0])**2+(q[1]-p[1])**2+(q[2]-p[2]-50)**2;return Math.max(0,Math.floor(98.7*Math.exp(-d2/(2*114.4**2))*(colete?.6:1)))}
// fogo: até 16 chamas que andam pelo chão a partir do ponto da queda; parede e degrau alto seguram
function chamas(q){const N=[];let z0=null;const i0=Math.round(q[0]/16),j0=Math.round(q[1]/16);let c0=null,b=1e9;for(let a=-2;a<=2;a++)for(let c=-2;c<=2;c++)for(const z of CEL.get((i0+a)*65536+j0+c)||[]){const d=Math.hypot(a,c)*16+(z>q[2]+20?500:Math.max(0,q[2]-z)*.6);if(q[2]-z<128&&d<b){b=d;c0=[i0+a,j0+c,z]}}if(!c0)return[{p:[...q],t:0}];
 const M=new Map,id=(i,j,z)=>`${i},${j},${Math.round(z/12)}`,Q=[[0,...c0]];M.set(id(...c0),[0,...c0]);while(Q.length){let m=0;for(let i=1;i<Q.length;i++)if(Q[i][0]<Q[m][0])m=i;const[d,i,j,z]=Q.splice(m,1)[0];if(d>M.get(id(i,j,z))[0])continue;for(const[a,c]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const e=d+16*Math.hypot(a,c);if(e>132)continue;for(const w of CEL.get((i+a)*65536+j+c)||[]){if(w-z>20||z-w>70)continue;const h=id(i+a,j+c,w),o=M.get(h);if(o&&o[0]<=e+.01)continue;const v=[e,i+a,j+c,w];M.set(h,v);Q.push(v)}}}
 const C=[...M.values()].map(([d,i,j,z])=>({p:[i*16,j*16,z],d}));let c=C.reduce((a,v)=>v.d<a.d?v:a,C[0]);while(c&&N.length<16){N.push({p:c.p,t:c.d/132*.95});let bm=null,bd=36;for(const v of C){let m=1e9;for(const n of N)m=Math.min(m,Math.hypot(v.p[0]-n.p[0],v.p[1]-n.p[1],(v.p[2]-n.p[2])*.7));if(m>bd){bd=m;bm=v}}c=bm}return N}
const TRANCO=[1,2,3,4,4,5,6,7],DURF=7.03,danoTr=n=>{let s=0;for(let i=0;i<n;i++)s+=TRANCO[i]??8;return s};
// quando o fogo pega em quem está parado em p
const pegaFogo=(N,p)=>{let t=1e9;for(const n of N)if(Math.hypot(n.p[0]-p[0],n.p[1]-p[1])<48&&p[2]-n.p[2]<62&&n.p[2]-p[2]<50&&n.t<t)t=n.t;return t};
const mataFogo=()=>{let n=1;while(danoTr(n)<100)n++;return(n-1)*.2};
// ---------- estado
let BNS={},BA=0,tomB=null;try{BNS=JSON.parse(localStorage.getItem('bonecos')||'{}')}catch(e){}const BN=()=>Array.isArray(BNS[MAPA])?BNS[MAPA]:(BNS[MAPA]=[]),gravaB=()=>{try{localStorage.setItem('bonecos',JSON.stringify(BNS))}catch(e){}},alvoB=()=>BN()[BA]||null,MAXB=10;
const mexeB=()=>{gravaB();if(bonecando()||area.bon){area=[];area.bon=false;RS=[];sel=-1;anula()}CACHE={};if(OP.bon&&!BN().length)OP.bon=false;poeAreaB()};
function poeB(p,yaw){const L=BN();if(L.length>=MAXB){aviso(`Dá para pôr até ${MAXB} bonecos.`);return-1}L.push({p:p.map(n2),yaw:Math.round(yaw),ag:false,col:true,t:'T'});BA=L.length-1;mexeB();mostra();return BA}
function tiraB(i){const L=BN(),z=L.splice(i,1)[0];if(!z)return;BA=Math.max(0,Math.min(BA,L.length-1));limpaR();mexeB();mostra();aviso(`Boneco ${i+1} tirado.`,()=>{BN().splice(i,0,z);BA=i;mexeB();mostra()})}
const nomeB=i=>`Boneco ${i+1}`;
// boneco que está debaixo da mira
function miradoB(cam){let m=-1,b=1e9;const a=cam.pit*rad,y=cam.yaw*rad,F=[Math.cos(a)*Math.cos(y),Math.cos(a)*Math.sin(y),-Math.sin(a)];BN().forEach((o,i)=>{const h=altB(o);for(const z of[h*.2,h*.5,h*.8]){const v=[o.p[0]-cam.p[0],o.p[1]-cam.p[1],o.p[2]+z-cam.p[2]],d=v[0]*F[0]+v[1]*F[1]+v[2]*F[2];if(d<10||d>4000)continue;const e=Math.hypot(...v.map((c,k)=>c-F[k]*d));if(e<17+d*.006&&d<b){b=d;m=i}}});return m}
// ---------- efeito da granada em quem está por perto
let EF=[],RB=new Map,eu={ini:-1,s:0};const limpaR=()=>{RB.clear();EF=[];eu.s=0};
function estoura(kk,q,agora,quem){const L=BN(),R=[];if(kk==='smoke')return R;const N=kk==='fire'?chamas(q):null;EF.push({k:kk,q,t0:agora,N,s:Math.random()*20});if(EF.length>6)EF.shift();
 L.forEach((b,i)=>{let r=null;if(kk==='flash'){const s=cegaDe(q,olhoB(b),b.yaw,0);r={k:kk,s}}else if(kk==='he')r={k:kk,d:danoHE(q,b.p,altB(b),b.col)};else{const t=pegaFogo(N,b.p);r={k:kk,t:t<DURF?t:null}}r.t0=agora;RB.set(b,r);R.push([i,r])});
 if(quem&&kk==='flash'){const s=cegaDe(q,quem.p,quem.yaw,quem.pit);if(s>.25)eu={ini:agora,s}}
 return R}
const txCega=s=>s<.05?'não cegou':`cego por ${num(s)} s${s<1.2?', quase nada':''}`,txR=r=>r.k==='flash'?txCega(r.s):r.k==='he'?r.d?`perdeu ${Math.min(100,r.d)} de vida${r.d>=100?', morreu':''}`:'não tomou dano':r.t==null?'o fogo não chega nele':`queima desde ${num(r.t)} s; parado, morre em ${num(r.t+mataFogo())} s`;
const bomR=r=>r.k==='flash'?r.s>=2.5?'ok':r.s>=1.2?'me':'di':r.k==='he'?r.d>=40?'ok':r.d>=15?'me':'di':r.t==null?'di':r.t<.5?'ok':'me';
// o que aparece em cima da cabeça enquanto o efeito dura
function rotuloB(b,agora){const r=RB.get(b);if(!r)return null;const u=(agora-r.t0)/1000;if(r.k==='flash'){if(r.s<.05)return u<4?['Não cegou','di']:null;const f=r.s-u;return f>0?[`Cego ${num(f)} s`,'ok']:u<r.s+2?[`Ficou ${num(r.s)} s cego`,'']:null}if(r.k==='he')return u<6?[r.d?`-${Math.min(100,r.d)}`:'Sem dano',r.d?'ok':'di']:null;if(r.t==null)return u<4?['O fogo não chega','di']:null;const n=Math.floor((Math.min(u,DURF)-r.t)/.2)+1,d=n>0?danoTr(n):0;return u>DURF+3||u<r.t?null:d>=100?['Morreu queimado','ok']:[`-${d}`,'ok']}
const mortoB=(b,agora)=>{const r=RB.get(b);if(!r)return false;const u=(agora-r.t0)/1000;return r.k==='he'?r.d>=100&&u<4:r.k==='fire'&&r.t!=null&&u<DURF+2&&danoTr(Math.floor((Math.min(u,DURF)-r.t)/.2)+1)>=100};
const corposB=(agora,mir)=>BN().map((b,i)=>{const r=RB.get(b),u=r?(agora-r.t0)/1000:0,c=r&&r.k==='flash'&&u<r.s?Math.min(.85,(r.s-u)/1.4):0,m=mortoB(b,agora);return{m:'boneco',p:m?[b.p[0],b.p[1],b.p[2]+5]:b.p,yaw:b.yaw,rola:m?-1.5:0,sz:b.ag?.75:1,lado:b.t==='CT'?'CT':'T',ag:b.ag,cor:COLR[b.t]||COLR.T,br:c,h:i===mir?1:i===BA&&OP.bon?.45:0}});
// partículas dos efeitos que ainda estão acontecendo
const ale=(a,b)=>{const v=Math.sin(a*127.1+b*311.7)*43758.5453;return v-Math.floor(v)};
function partes(agora,P,linhas){let vivo=false;EF=EF.filter(e=>agora-e.t0<(e.k==='fire'?DURF+2.5:e.k==='he'?3.2:2.2)*1000);for(const e of EF){vivo=true;const u=(agora-e.t0)/1000,q=e.q,sd=e.s;
 if(e.k==='fire'){e.N.forEach((n,i)=>{const v=u-n.t;if(v<0)return;const fim=Math.max(0,Math.min(1,(DURF-u+ale(i,sd)*.5)/.6)),f=Math.min(1,v/.35)*fim;P.push([n.p[0],n.p[1],n.p[2]+.6,34,4,Math.min(1,v/7),ale(i,3)+.01,.9*Math.min(1,v/.3)*(u<DURF?1:Math.max(0,1-(u-DURF)/2.4))]);if(f>0){for(let j=0;j<6;j++){const a=ale(i*7+j,sd)*6.28,r=j?8+ale(i*3+j,sd+2)*18:0,h=(j?17+ale(i+j*5,sd)*15:33)*(.80+.20*Math.sin(u*(5+ale(i,j)*4)+i*2+j*1.7))*f;P.push([n.p[0]+Math.cos(a)*r,n.p[1]+Math.sin(a)*r,n.p[2],h,0,0,ale(i*11+j,sd)+.01,.55+.45*f])}P.push([n.p[0],n.p[1],n.p[2]+16,72,3,0,.5,.24*f*(.8+.2*Math.sin(u*13+i))])}if(i%3===0&&u<DURF+2){const c=(u*.55+ale(i,9))%1;P.push([n.p[0]+Math.sin(u+i)*8,n.p[1],n.p[2]+38+c*62,16+c*24,2,c,ale(i,5)+.01,.20*Math.sin(c*3.14)*Math.min(1,v)*(u<DURF?1:.7)])}});
  if(u<.35)P.push([q[0],q[1],q[2]+18,90,3,0,.5,1.1*(1-u/.35)])}
 else if(e.k==='he'){if(u<.16)P.push([q[0],q[1],q[2]+10,190*(.5+u*4),3,0,-1,1.7*(1-u/.16)]);if(u<.4)P.push([q[0],q[1],q[2]+10,230,3,0,.5,1.2*(1-u/.4)]);
  for(let i=0;i<13;i++){const a=ale(i,sd)*6.28,h=ale(i,sd+1)*1.1-.12,g=Math.sqrt(Math.min(1,u/.42)),r=(18+ale(i,sd+4)*46)*g,v=u/.52;if(v<1)P.push([q[0]+Math.cos(a)*r*Math.cos(h),q[1]+Math.sin(a)*r*Math.cos(h),q[2]+8+Math.sin(h)*r+u*20,(17+ale(i,sd+2)*15)*(.5+g),1,v,ale(i,sd+6)+.01,Math.min(1,(1-v)*2.4)])}
  for(let i=0;i<12;i++){const v=u/(1.7+ale(i,sd)*1.3);if(v>=1||u<.05)continue;const a=ale(i,sd+8)*6.28,r=(20+ale(i,sd+9)*58)*(1-Math.exp(-u*4));P.push([q[0]+Math.cos(a)*r,q[1]+Math.sin(a)*r,q[2]+12+ale(i,sd+3)*46*(1-Math.exp(-u*3))+u*13,28+v*34,2,v,ale(i,sd+5)+.01,.62*(1-v)*Math.min(1,u/.12)])}
  if(u<.32)for(let i=0;i<18;i++){const a=ale(i,sd+12)*6.28,h=ale(i,sd+13)*1.35-.05,d=[Math.cos(a)*Math.cos(h),Math.sin(a)*Math.cos(h),Math.sin(h)],r=(120+ale(i,sd+14)*170)*(u/.32),l=26*(1-u/.32);linhas.push({p:[d.map((c,k)=>q[k]+c*r),d.map((c,k)=>q[k]+c*(r+l))],c:[1,.78,.35],g:1.8,o:1-u/.32})}}
 else{if(u<.09)P.push([q[0],q[1],q[2]+6,240,3,0,-.7,2.6*(1-u/.12)]);if(u<.3)P.push([q[0],q[1],q[2]+6,120*(1-u),3,0,-.3,1.8*(1-u/.3)]);if(u>.1)for(let i=0;i<8;i++){const v=(u-.1)/(.9+ale(i,sd)*1.1);if(v>=1)continue;const a=ale(i,sd+1)*6.28,r=(6+ale(i,sd+2)*20)*(1-Math.exp(-u*6));P.push([q[0]+Math.cos(a)*r,q[1]+Math.sin(a)*r,q[2]+6+ale(i,sd+3)*14+u*9,12+v*22,2,v,-ale(i,sd+5)-.01,.6*(1-v)])}
  if(u<.22)for(let i=0;i<14;i++){const a=ale(i,sd+6)*6.28,h=ale(i,sd+7)*2.4-1.1,d=[Math.cos(a)*Math.cos(h),Math.sin(a)*Math.cos(h),Math.sin(h)],r=(50+ale(i,sd+8)*80)*(u/.22);linhas.push({p:[d.map((c,k)=>q[k]+c*r),d.map((c,k)=>q[k]+c*(r+12))],c:[1,1,.92],g:1.6,o:1-u/.22})}}}
 return vivo}
// clarão na sua tela: branco cheio e depois some, no tempo que o jogo dá
const calmo=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
function clarao(agora){const e=$('cg'),u=(agora-eu.ini)/1000;let a=0;if(eu.s>0&&OP.clr){if(u>=eu.s)eu.s=0;else{const c=Math.max(0,eu.s-2.6);a=u<c?1:Math.pow(1-(u-c)/(eu.s-c),1.4)*(eu.s>1.2?1:.55)}}if(calmo())a=Math.min(a,.5);const v=a.toFixed(3);if(e.dataset.v!==v){e.dataset.v=v;e.style.opacity=v;e.hidden=a<.004}return a>0}
// etiquetas em cima dos bonecos
function etiquetas(cam,agora){const w=c3.clientWidth,h=c3.clientHeight,a=cam.pit*rad,y=cam.yaw*rad,F=[Math.cos(a)*Math.cos(y),Math.cos(a)*Math.sin(y),-Math.sin(a)],L=[Math.sin(y),-Math.cos(y),0],U=[Math.sin(a)*Math.cos(y),Math.sin(a)*Math.sin(y),Math.cos(a)],es=h/2/Math.tan(36.87*rad),C=$('ets'),N=BN();while(C.children.length<N.length)C.append(document.createElement('span'));while(C.children.length>N.length)C.lastChild.remove();N.forEach((b,i)=>{const e=C.children[i],v=[b.p[0]-cam.p[0],b.p[1]-cam.p[1],b.p[2]+altB(b)+9-cam.p[2]],z=v[0]*F[0]+v[1]*F[1]+v[2]*F[2],r=rotuloB(b,agora);if(z<20||z>2600&&!r){e.hidden=true;return}e.hidden=false;const X=(v[0]*L[0]+v[1]*L[1])/z*es+w/2,Y=-(v[0]*U[0]+v[1]*U[1]+v[2]*U[2])/z*es+h/2;e.style.transform=`translate(${X.toFixed(1)}px,${Y.toFixed(1)}px) translate(-50%,-100%)`;const t=r?r[0]:nomeB(i),k=r?r[1]+' v':'';if(e.textContent!==t)e.textContent=t;if(e.className!==k)e.className=k})}
// granada no ar, girando
const corpoG=(k,c,t,cam)=>({m:k,p:c,yaw:t*430,rola:t*9.5,s:Math.max(1.5,Math.hypot(c[0]-cam.p[0],c[1]-cam.p[1],c[2]-cam.p[2])*.0034)});

// ---------- opções do boneco que está na mira: teclas pouco usadas, que só mudam de função enquanto a mira está nele
let MIR=-1,girT=0;const fimGiro=()=>{clearTimeout(girT);girT=0;mexeB();mostra()};
const giraB=(b,p)=>{b.yaw=Math.round(difA(b.yaw-p*15,0));clearTimeout(girT);girT=setTimeout(fimGiro,350);pede()};
const mudaB=(f,t)=>()=>{const b=BN()[MIR];if(!b)return;BA=MIR;f(b);mexeB();mostra();aviso(t(b))};
const OPB={KeyC:mudaB(b=>b.ag=!b.ag,b=>b.ag?'Boneco agachado.':'Boneco em pé.'),KeyV:mudaB(b=>b.t=b.t==='CT'?'T':'CT',b=>`Agora ele é ${b.t==='CT'?'CT':'TR'}.`),KeyH:mudaB(b=>b.col=!b.col,b=>b.col?'Com colete.':'Sem colete.'),KeyN:mudaB(b=>{const o=olho();b.yaw=Math.round(Math.atan2(o[1]-b.p[1],o[0]-b.p[0])/rad)},()=>'Ele olha para você.')};
// só vale o boneco que você enxerga, não o que está atrás da parede
const naMira=cam=>{const m=miradoB(cam);if(m<0)return-1;const b=BN()[m],h=altB(b);return[h*.85,h*.5].some(z=>linhaR(cam.p,[b.p[0],b.p[1],b.p[2]+z])>.985)?m:-1};
function cartaoB(){const e=$('ob'),b=BN()[MIR];if(!b||RISCO||segB||par||TN&&TN.bt){e.hidden=true;return}const h=[MIR,b.t,b.ag,b.col,b.yaw].join();e.hidden=false;if(e.dataset.h===h)return;e.dataset.h=h;e.innerHTML=`<b>${nomeB(MIR)}</b><dl>${[['Roda','girar',''],['C','postura',b.ag?'agachado':'em pé'],['V','lado',b.t==='CT'?'CT':'TR'],['H','colete',b.col?'sim':'não'],['N','olhar para mim',''],...(k==='smoke'?[]:[['J',`melhor ${Km[k]}`,'']]),['Backspace','tirar','']].map(([t,n,v])=>`<dt><kbd>${t}</kbd></dt><dd>${n}${v?` <b>${v}</b>`:''}</dd>`).join('')}</dl>`}
// ---------- barra de granadas, na ordem das teclas do CS2
const HUDK=[['he',6],['flash',7],['smoke',8],['fire',0]];
function hud(){$('hg').innerHTML=`<div>${HUDK.map(([q,t])=>`<button data-o="${q}" aria-pressed="${q===k}" aria-label="${K[q]}, tecla ${t}">${q===k?`<b>${K[q]}</b>`:""}${ic(IG[q],q===k?34:26)}<kbd>${t}</kbd></button>`).join('')}</div>`}
let modB=false;async function modelosB(){if(modB||!G3)return;modB=true;try{const r=await fetch('busca/bonecos.bin?v=1');if(!r.ok)throw r.status;G3.bonecos(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());pede()}catch(e){modB=false;console.error(e)}}
