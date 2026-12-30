// ---------- mira configurável, com as mesmas opções, os mesmos 10 tipos e o mesmo código do CS2 (contas lidas no client.dll e no shader csgo_crosshair de dezembro de 2026)
// st tipo, re segue o coice, o contorno (0 sem, 1 completo, 2 meio), dot ponto, t sem a linha de cima, g espaço, l tamanho, th espessura, li limite da variação, sd is os ra pedaços da clássica, c cor, oc cor do contorno, h altura da tela em que foi feita, ds du ponto da luneta (só passa adiante no código)
// fica à parte porque o site inteiro usa: a página das demos e a dos Lineups
const MIRAC=(()=>{
 const CS={st:7,re:1,o:1,dot:0,t:0,g:4,l:8,th:2,li:255,sd:3,is:0,os:1,ra:1,c:[0,255,0,255],oc:[0,0,0,255],h:1080,ds:1,du:0};
 const LIM={st:[0,9],re:[0,1],o:[0,2],dot:[0,1],t:[0,1],g:[-3840,3840],l:[0,255],th:[0,32],li:[0,255],sd:[0,127],is:[0,1],os:[.3,1],ra:[0,1],h:[240,65535],ds:[.1,1.37],du:[0,1]};
 const lim=(v,a,b)=>Math.max(a,Math.min(b,v)),arruma=m=>{const r={};for(const q in LIM){const v=Number.isFinite(m&&m[q])?m[q]:CS[q],f=['is','os','ra','ds'].includes(q);r[q]=lim(f?v:Math.round(v),...LIM[q])}for(const q of['c','oc'])r[q]=Array.isArray(m&&m[q])&&m[q].length===4&&m[q].every(Number.isFinite)?m[q].map(v=>lim(Math.round(v),0,255)):[...CS[q]];return r};
 // ---------- código: número em base 57, o menos significativo primeiro; o byte 0 é a soma dos outros
 const AB='ABCDEFGHJKLMNOPQRSTUVWXYZabcdefhijkmnopqrstuvwxyz23456789',bytes=(s,n)=>{let v=0n;for(const c of[...s].reverse())v=v*57n+BigInt(AB.indexOf(c));const b=new Uint8Array(n);for(let i=n-1;i>=0;i--){b[i]=Number(v&255n);v>>=8n}return v?null:b},soma=b=>b.slice(1).reduce((a,v)=>a+v,0)&255,i8=v=>v<<24>>24,le=(b,i,n)=>{let v=0;for(let j=n-1;j>=0;j--)v=v*256+b[i+j];return v},bit=(v,i,n)=>Math.floor(v/2**i)%2**n;
 // devolve a mira, ou null se o código não vale. ap: código da época do CS:GO, que o CS2 não aceita mais, convertido por aproximação
 function le1(txt){const s=String(txt||'').trim().replace(/^apply_crosshair_code\s+/i,'').replace(/[\s"';]/g,'');
  if(/^CS[A-Za-z2-9]{44}$/.test(s)&&![...s.slice(2)].some(c=>!AB.includes(c))){const b=bytes(s.slice(2),32);if(!b||b[1]!==1||b[0]!==soma(b)||(b[4]&31)>9||!le(b,2,2))return null;const v=le(b,18,4),g=le(b,14,2);
   return{m:arruma({h:le(b,2,2),st:b[4]&31,re:b[4]>>5&1,dot:b[4]>>6&1,t:b[4]>>7,c:[...b.slice(5,9)],oc:[...b.slice(9,13)],th:b[13]&63,o:b[13]>>6,g:g>32767?g-65536:g,l:b[16],li:b[17],sd:bit(v,0,7),is:bit(v,7,7)/100,os:(Math.min(70,bit(v,14,7))+30)/100,ra:bit(v,21,7)/100,du:bit(v,28,1),ds:(b[22]+10)/100})}}
  const u=s.replace(/-/g,'').replace(/^CSGO/i,'');if(!/^CSGO/i.test(s)||u.length!==25||[...u].some(c=>!AB.includes(c)))return null;const b=bytes(u,18);if(!b||b[0]!==soma(b))return null;
  if(b[1]===3||b[1]===4){const v=le(b,10,4),a=b[6],st=b[2]&15;if(st>9||!le(b,14,2))return null;return{m:arruma({...CS,st,re:b[2]>>4&1,o:b[1]===4?bit(v,28,2):b[2]>>5&1,dot:b[2]>>6&1,t:b[2]>>7,c:[...b.slice(3,7)],oc:[0,0,0,a],g:b[7],l:b[8],li:b[9],sd:bit(v,0,7),is:bit(v,7,5)/20,os:(bit(v,12,4)+6)/20,ra:bit(v,16,7)/100,th:bit(v,23,5),h:le(b,14,2)})}}
  if(b[1]!==1)return null;
  // CS:GO: medidas em 1/480 da altura da tela e espaço contado a partir de 4 pixels
  const E=1080/480,st=[7,4,2,0,4,5][(b[13]&15)>>1],cor=[[250,50,50],[50,250,50],[250,250,50],[50,50,250],[50,250,250]][b[10]&7]||[...b.slice(4,7)],a=b[13]&64?b[7]:200;if(st==null)return null;
  return{ap:1,m:arruma({...CS,st,re:b[8]>>7,o:b[3]&&b[10]>>3&1,dot:b[13]>>4&1,t:b[13]>>7,g:Math.max(st===2?-10:0,4+i8(b[2])/10),l:b[14]/10*E,th:Math.max(1,b[12]/10*E),sd:b[8]&7,is:(b[10]>>4)/10,os:(b[11]&15)/10,ra:(b[11]>>4)/10,c:[...cor,a],oc:[0,0,0,a]})}}
 function codigo(m){const b=new Uint8Array(32),g=m.g&65535,v=m.sd+Math.round(m.is*100)*2**7+(Math.round(m.os*100)-30)*2**14+Math.round(m.ra*100)*2**21+m.du*2**28;b.set([0,1,m.h&255,m.h>>8,m.st|m.re<<5|m.dot<<6|m.t<<7,...m.c,...m.oc,m.th|m.o<<6,g&255,g>>8,m.l,m.li,v&255,v>>>8&255,v>>>16&255,v>>>24,Math.round(m.ds*100)-10]);b[0]=soma(b);let n=0n,s='';for(const x of b)n=n<<8n|BigInt(x);for(let i=0;i<44;i++){s+=AB[Number(n%57n)];n/=57n}return'CS'+s}
 // ---------- desenho: listas de retângulos e anéis em pixels inteiros em volta do centro (0,0). H: altura da imagem do jogo em pixels; d: o que a arma está fazendo
 // d.S dispersão, d.I imprecisão, d.P a parte dela que não vem de andar nem de pular, d.f tangente de meio campo de visão, d.k coice do tipo 5, d.v velocidade, d.ar no ar, d.ag agachado
 function formas(m,H,d={}){const k=H/m.h,ps=v=>v>0?Math.max(1,Math.round(k*v)):0,ge=m.g?Math.sign(m.g)*Math.max(1,Math.round(k*Math.abs(m.g))):0,len=ps(m.l),th=d.par?Math.max(2,2*Math.round(k*m.th/2)):ps(m.th),li=ps(m.li),sd=ps(m.sd),S=d.S||0,I=d.I||0,P=d.P||0,tot=S+I,f=d.f||.75,L=[],fl=Math.floor,ce=Math.ceil,imp=th&1,gr=fl((th+1)/2),pq=th-gr;
  const ret=(x0,y0,x1,y1,a)=>L.push({r:[x0,y0,x1,y1],a}),anel=(R,w,a,ang,off)=>L.push({R,w,a,g:ang,c:off?-.5:0}),barras=(gap,le,a=1)=>{if(le<=0||th<=0)return;const g=Math.max(0,gap),aj=imp?-1:0,x=fl(-g),X=ce(g)+aj,y=fl(-g-le),Y=ce(g)+aj;ret(x-le,-gr,x,pq,a);ret(X,-gr,X+le,pq,a);if(!m.t)ret(-gr,y,pq,y+le,a);ret(-gr,Y,pq,Y+le,a)};
  if(th>0&&(m.dot||m.st===6))ret(-gr,-gr,pq,pq,1);
  const px=v=>Math.round(v*H/2/f),b0=px(tot),M=li+64,s=.75*M,mole=x=>x<=s?x:M-(M-s)*Math.exp(-(x-s)/(M-s)),b4=Math.round(Math.max(Math.min(mole(b0),M),m.dot?th:0)),SP=S+P,al=1-.8*(SP===.25?tot>=.25?1:0:lim((tot-SP)/(.25-SP),0,1)),g0=Math.max(0,ge);
  if(m.st===0)barras(b4,len,al);
  else if(m.st===1)anel(b4+th,Math.max(1,th-1),al,0,imp);
  else if(m.st===2){const D=tot*320/f*.75,a=Math.round(H/480*D),b=Math.round(H/480*Math.min(D,sd));let o,i;if(a>0){o=ge+a;i=ge+b}else{o=Math.round((d.ar?8:d.ag?2:d.v>100?6:4)+ge-4);i=ge}if(D>sd){const l1=ce((1-m.ra)*len);barras(l1+o,fl(len*m.ra),m.os);barras(Math.max(0,i),l1,m.is)}else barras(o,len)}
  else if(m.st===3)anel(Math.max(1,ge)+th,Math.max(1,th-1),1,0,imp);
  else if(m.st===4)barras(g0,len);
  else if(m.st===5)barras(Math.round(g0+H*(d.k||0)/1200),len);
  else if(m.st===7){if(b0>0){if(b0<100&&b0<=px(SP)+10)anel(b4+Math.max(1,th-1),Math.max(1,th-1),al,0,imp);else anel(b4+th,th,al,P===.2?I>=.2?5:45:45-40*lim((I-P)/(.2-P),0,1),imp)}barras(g0,len)}
  else if(m.st===8&&th>0){const aj=m.dot&&imp?-1:0,a=fl(-g0-th+aj),b=fl(g0);ret(a,a,b+th,a+th,1);ret(a,b,b+th,b+th,1);ret(a,a,a+th,b+th,1);ret(b,a,b+th,b+th,1)}
  else if(m.st===9)anel(Math.max(1,ge)+th,th,1,90*m.ra,imp);
  return L}
 const sm=(a,b,x)=>{const t=lim((x-a)/(b-a),0,1);return t*t*(3-2*t)},PI=Math.PI;
 // preenchimento e contorno são duas camadas; em cada uma vale a parte mais opaca, sem somar, e o preenchimento fica por cima
 function pinta(cv,m,L,lado){const[o0,o1]=[[0,0],[1,1],[1,0]][m.o];let n=8;for(const e of L)n=Math.max(n,e.r?Math.max(...e.r.map(Math.abs))+2:Math.ceil(e.R)+3);n=Math.min(lado||4096,Math.ceil(n/16)*16);const N=2*n,F=new Float32Array(N*N),O=new Float32Array(N*N),ca=m.c[3],oa=m.o?m.oc[3]:0;
  for(const e of L){const af=Math.trunc(ca*e.a)/255,ao=Math.trunc(oa*e.a)/255;
   if(e.r){const[a,b,c,d]=e.r,enche=(B,x0,y0,x1,y1,v)=>{for(let y=Math.max(0,y0+n);y<Math.min(N,y1+n);y++)for(let x=Math.max(0,x0+n);x<Math.min(N,x1+n);x++)if(v>=B[y*N+x])B[y*N+x]=v};if(ao)enche(O,a-o0,b-o0,c+o1,d+o1,ao);enche(F,a,b,c,d,af);continue}
   const R=e.R,i=R-e.w,mx=(R+2)**2,mi=Math.max(0,i-2)**2,j=Math.ceil(R+3),me=e.g/2*PI/180;
   for(let y=Math.max(-n,-j);y<Math.min(n,j);y++)for(let x=Math.max(-n,-j);x<Math.min(n,j);x++){const dx=x-e.c,dy=y-e.c,q=dx*dx+dy*dy;if(q>mx||q<mi)continue;const l=Math.sqrt(q),an=Math.atan2(dx,-dy),t=Math.max(sm(0,PI/2,an),sm(-PI/2,-PI,an)),w=o0+(o1-o0)*t,w2=o1+(o0-o1)*t;let f=sm(R+.5,R-.5,l)*sm(i-.5,i+.5,l),o=sm(R+w+.5,R+w-.5,l)*sm(i-w2-.5,i-w2+.5,l);
    if(e.g){const z=Math.abs(an-Math.floor(an/(PI/2))*(PI/2)-PI/4),v=1/Math.max(l,1);f*=sm(me+.5*v,me-.5*v,z);o*=sm(me+(w+.5)*v,me+(w-.5)*v,z)}const p=(y+n)*N+x+n;F[p]=Math.max(F[p],f*af);O[p]=Math.max(O[p],o*ao)}}
  if(cv.width!==N){cv.width=cv.height=N}const y=cv.getContext('2d'),I=y.createImageData(N,N),D=I.data;for(let p=0;p<N*N;p++){const f=F[p],o=O[p]*(1-f),a=f+o;if(!a)continue;for(let c=0;c<3;c++)D[p*4+c]=(m.oc[c]*o+m.c[c]*f)/a;D[p*4+3]=a*255}y.putImageData(I,0,0);return n}
 // mira de quem jogou, tirada da demo: o código dela, sempre no formato que o CS2 aceita hoje. null quando não dá para ler
 const daDemo=c=>{const r=le1(c);return r&&{m:r.m,ap:!!r.ap,c:codigo(r.m)}};
 // imprecisão de quem está parado com a AK-47, para as prévias
 const PE={S:.0006,I:.00641,P:.00641};
 return{PE,CS,arruma,lim,le:le1,codigo,formas,pinta,daDemo}})();
