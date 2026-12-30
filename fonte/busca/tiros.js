// ---------- tiro: clarão no cano, rastro da bala e coice, com os números dos arquivos do CS2 (particles/unified_weapon_fx, weapon_tracers e weapons.vdata). Tudo sai do tempo e de um sorteio fixo, então dá para voltar e adiantar
// que clarão cada arma usa. r fuzil, a aug, s luneta de ferrolho, S luneta automática, m submetralhadora, p pistola, d deagle, h metralhadora, e escopeta, q com silenciador
const CLA={ak47:'r',m4a4:'r',famas:'r',galilar:'r',sg556:'r',aug:'a',awp:'s',ssg08:'s',g3sg1:'S',scar20:'S',mac10:'m',mp9:'m',mp7:'m',ump45:'m',p90:'m',bizon:'m',deagle:'d',revolver:'d',m249:'h',negev:'h',nova:'e',xm1014:'e',mag7:'e',sawedoff:'e',m4a1_silencer:'q',usp_silencer:'q',mp5sd:'q',glock18:'p',hkp2000:'p',p250:'p',fiveseven:'p',tec9:'p',cz75a:'p',elite:'p'},
 // labaredas: quantas, onde começam e acabam à frente do cano, tamanho ao longo delas, vida, força, folha, cor
 LAB={fogo:{n:6,x:[3,20],r:[[0,4.64],[.16,10],[.48,7.98],[.66,5.73],[1,2.75]],e:[.5,.75],v:[.05,.05],a:[.24,.59],b:4,k:'gb',f:[.5,.7,5],w:[100,150]},
  vapor:{n:6,x:[0,15],r:[[0,3.43],[.1,7.39],[.36,5.86],[.65,4.45],[1,2.24]],e:[.75,1],v:[.05,.095],a:[.7,.78],b:4,k:'va',f:[.35,.85,9],w:[550,550],c:[205,133,63]},
  deagle:{n:9,x:[15,40],r:[[0,8],[.1,6.26],[.18,3.94],[.75,3.7],[1,3.7]],e:[1,1],v:[.056,.075],a:[.7,.78],b:3,k:'gb',f:[.6,.7,5],w:[60,60]},
  sub:{n:6,x:[3,10],r:[[0,3.83],[.05,8],[.62,3.83],[1,4.73]],e:[.5,.75],v:[.05,.075],a:[.35,.39],b:2,k:'gb',f:[.5,.7,5],w:[0,0]},
  sub2:{n:6,x:[0,15],r:[[0,3.43],[.1,7.39],[.36,5.86],[.65,4.45],[1,2.24]],e:[.75,1],v:[.052,.075],a:[.7,.78],b:4,k:'gb',f:[.35,.85,9],w:[0,0],c:[205,133,63]},
  pis:{n:6,x:[0,10],r:[[0,2.21],[.05,4],[.62,2.21],[1,2.6]],e:[1,1.5],v:[.05,.05],a:[.2,.39],b:4,k:'gb',f:[.5,.7,5],w:[0,0]},
  pis2:{n:6,x:[0,13],r:[[0,2.39],[.24,4.26],[.45,4.2],[.65,2.97],[1,1.71]],e:[1.2,1.7],v:[.05,.075],a:[.2,.39],b:4,k:'gb',f:[.35,.85,9],w:[0,0],c:[205,175,142]},
  aug:{n:12,x:[3,15],r:[[0,3.33],[.05,6.87],[.28,5.85],[.67,3.42],[1,2.16]],e:[1,1.5],v:[.056,.056],a:[.35,.39],b:2,k:'gb',f:[.5,.6,5],w:[0,0]},
  luneta:{n:4,x:[1,3],r:[[0,9.3],[.2,11.8],[.55,6.4],[1,5.4]],e:[1,1.6],v:[.09,.12],a:[.47,.7],b:2,k:'gb',f:[.72,.8,1.5],w:[10,60]}},
 // de cada classe: labaredas possíveis (uma por tiro), línguas para os lados [quantas, tamanho], faíscas, fumaça [bolas, raio, força], luz [raio, força, duração]
 CLB={r:{l:['fogo','vapor','vapor',0],g:[3,12],fa:.67,fu:[2,7,.2],z:[80,1.6,.05]},a:{l:['aug'],g:[4,11],fa:0,fu:[1,6,.16],z:[80,1.6,.05]},s:{l:['luneta'],g:[2,26],fa:1,fu:[5,13,.28],z:[90,1.9,.05]},S:{l:['luneta'],g:[3,20],fa:1,fu:[3,9,.24],z:[80,1.7,.05]},m:{l:['sub','sub2'],g:[4,12],fa:.67,fu:[2,5,.15],z:[60,1.2,.04]},p:{l:['pis','pis2'],g:[1,9],fa:.67,fu:[3,6,.18],z:[60,1.2,.04]},d:{l:['deagle'],g:[4,14],fa:.67,fu:[4,11,.3],z:[100,2.4,.045]},h:{l:['vapor'],g:[4,14],fa:.67,fu:[1,6,.12],z:[80,1.6,.05]},e:{l:['fogo','vapor'],g:[4,14],fa:.9,fu:[4,13,.34],z:[90,1.9,.05]},q:{l:[0],g:[2,5],fa:.3,fu:[2,5,.13],z:null}},
 // rastro: velocidade, comprimento máximo, tempo de cauda, largura mínima na tela
 RAS={r:[20500,1200,.092,.00095],a:[20500,1200,.092,.00095],s:[30000,1200,.1,.0012],S:[30000,1200,.1,.0011],m:[18000,900,.07,.0008],p:[18000,900,.05,.0008],d:[18000,900,.05,.0009],h:[15500,1200,.09,.001],e:[24200,900,.04,.0007],q:[20500,1200,.085,.0008]},
 cu1=(L,x)=>{let i=0;while(i<L.length-2&&x>L[i+1][0])i++;return faz(x,L[i][0],L[i+1][0],L[i][1],L[i+1][1])};
// u segundos desde o tiro, c ponta do cano, B: [frente, direita, cima], es tamanho (primeira pessoa mexe nele), X partículas, Z luzes
function clarao3(u,c,B,cl,sd,es,X,Z,eu){const K=CLB[cl];if(!K||u<0||u>1)return;const[F,R,U]=B,em=(x,y,z)=>[0,1,2].map(i=>c[i]+F[i]*x*(eu?1:1)+R[i]*y+U[i]*z),L=LAB[K.l[Math.floor(ale(sd,1)*K.l.length)]],kb=1.5;
 if(L&&u<.13)for(let i=0;i<L.n;i++){const vi=mx1(L.v[0],L.v[1],ale(i,sd+2));if(u>=vi)continue;const p=mx1(.6,1,ale(sd,3))*i/(L.n-1),an=(1-Math.exp(-6.7*u))/6.7,x=mx1(L.x[0],L.x[1],p)+mx1(L.w[0],L.w[1],ale(i,sd+4))*an,r=cu1(L.r,p)*mx1(L.e[0],L.e[1],ale(i,sd+5))*es,w=ale(i,sd+6),q=[198,131,80].map(v=>mx1(v,216,w)/255),t=L.c?q.map((v,j)=>v*L.c[j]/255):q,f=(mx1(L.f[0],L.f[1],ale(i,sd+7))+L.f[2]*u)*15;
  poeFx(X,em(x*es,0,0),r,ale(i,sd+8)*6.28,ale(i,sd+9)>.5,t.map(v=>Math.pow(v,1.6)),mx1(L.a[0],L.a[1],ale(i,sd+10))*L.b*kb*Math.min(1,(vi-u)/.015),L.k,Math.floor(ale(i,sd+11)*3),Math.min(15,f),0,40)}
 // línguas de gás saindo pelos furos da ponta
 if(u<.05&&ale(sd,12)<.75)for(let i=0;i<K.g[0];i++){const a=(i+ale(sd,13))/K.g[0]*6.28,l=K.g[1]*mx1(.6,1.1,ale(i,sd+14))*es*mx1(.75,1.1,u/.05),d=[Math.cos(a),Math.sin(a)],f=mx1(-.15,.35,ale(i,sd+15)),v=[0,1,2].map(j=>(R[j]*d[0]+U[j]*d[1]+F[j]*f)*l);rastroFx(X,em(0,0,0),v,mx1(1.5,3,ale(i,sd+16))*es*(cl==='q'?.5:1),[1,.55,.16],3.2*kb*Math.min(1,(.05-u)/.015),'vj',i+Math.floor(ale(sd,17)*4),mx1(3,12,ale(i,sd+18)),0);X[X.length-4]+=40}
 // miolo branco e brilho em volta
 if(u<.05&&cl!=='q'){const k=Math.min(1,(.05-u)/.02);X.push(...em(2*es,0,0),22*es,1,0,0,0,1,.62,.28,1.1*k,44,0,0,0)}
 // faíscas: caem e apagam
 if(ale(sd,20)<K.fa){const n=4+Math.floor(ale(sd,21)*8);for(let i=0;i<n;i++){const vi=mx1(.05,.65,Math.pow(ale(i,sd+22),2.6));if(u>=vi)continue;const V=[mx1(200,400,ale(i,sd+23)),mx1(-300,300,ale(i,sd+24)),mx1(-300,300,ale(i,sd+25))],f=w=>{const t=(1-Math.exp(-6*w))/6,p=em(V[0]*t,V[1]*t,V[2]*t);p[2]-=250*w*w;return p},a=f(Math.max(0,u-.014)),b=f(u+.001),k=1-u/vi;X.push(...a,.22,b[0]-a[0],b[1]-a[1],b[2]-a[2],.0006,1,mx1(.5,.12,ale(i,sd+26)),.04,6*k,65,0,0,0)}}
 // fumaça que sobra
 for(let i=0;i<K.fu[0];i++){const vi=mx1(.3,.9,ale(i,sd+30))*(eu?.6:1);if(u>=vi)continue;const x=u/vi,t=(1-Math.exp(-7*u))/7,p=em((6+i*4+mx1(60,420,ale(i,sd+31))*t)*es,mx1(-40,40,ale(i,sd+32))*t,mx1(-40,40,ale(i,sd+33))*t);p[2]+=20*u*u;X.push(p[0],p[1],p[2],K.fu[1]*es*mx1(.6,1.9,vies(x,.75)),i&1?-1:1,0,0,ale(i,sd+34)*6.28,0,.6,0,K.fu[2]*(eu?.55:1)*Math.min(1,u/.03)*(1-x),2,i&3,4+x*8,1)}
 if(K.z&&u<K.z[2]*1.4&&Z){const[r,f,d]=K.z,k=f*Math.min(1,(d*1.4-u)/(d*.8))*mx1(.8,1.2,ale(sd,40));Z.push([...em(8,0,2),r*.5,1.35*k,.62*k,.17*k])}}
// rastro que viaja: a ponta anda na velocidade da bala do jogo e a cauda cresce atrás; só aparece depois de 20% do caminho e apaga ao chegar
function rastro3(u,a,b,cl,sd,X){const K=RAS[cl],d=b.map((v,i)=>v-a[i]),D=Math.hypot(...d);if(!K||u<0||D<60)return false;const x=u*K[0]/D;if(x<1){const al=faz(x,.2,.33,0,1)*faz(x,.95,1,1,0),l=Math.min(K[1],K[0]*K[2]*mx1(.5,1,ale(sd,50)))*Math.min(1,.15+u/.075),y=Math.max(0,x-l/D);if(al>0&&x>y){const p=a.map((v,i)=>v+d[i]*y),q=k=>d.map(v=>v*(x-y)*k);
   X.push(...p,.5,...q(1),K[3],1,.52,.13,3.4*al,65,0,0,0);const m=a.map((v,i)=>v+d[i]*mx1(y,x,.45));X.push(...m,.32,...q(.55),K[3]*.62,1,.9,.68,5*al,65,0,0,0)}}
 // a AWP e as outras de ferrolho deixam um fio de fumaça no ar
 if(cl==='s'&&u<1.9&&D>160){const f=Math.min(1,x),k=.6*(1-u/1.9)*Math.min(1,u/.05);if(f>.05){const n=[0,1,2].map(i=>a[i]+d[i]*20/D),v=d.map(c=>c*Math.max(0,f-20/D));n[2]+=u*2;X.push(...n,.5+u*1.1,...v,.0022,1.5,1.47,1.42,k,65,0,0,1)}}
 return true}
// ---------- coice: a mesma conta do treino e do jogo, por armas e sementes do weapons.vdata
function sorte(s){let id=s<0?s:-s,iy=0;const iv=[],g=()=>{if(id<=0||!iy){id=-id<1?1:-id;for(let j=39;j>=0;j--){const q=Math.floor(id/127773);id=16807*(id-q*127773)-2836*q;if(id<0)id+=2147483647;if(j<32)iv[j]=id}iy=iv[0]}const q=Math.floor(id/127773);id=16807*(id-q*127773)-2836*q;if(id<0)id+=2147483647;const j=Math.floor(iy/67108864);iy=iv[j];iv[j]=id;return iy};return(a,b)=>a+Math.min(g()/2147483647,1-1.2e-7)*(b-a)}
const RC={},recuo=(q,m)=>{const id=q+m;if(RC[id])return RC[id];const a=TABA[q],r=sorte(a.se),L=[];let A=0,M=0;for(let j=0;j<64;j++){const x=a.an[m]+r(-a.av[m],a.av[m]),y=a.mg[m]+r(-a.mv[m],a.mv[m]);if(a.au&&j){A+=(x-A)*.55;M+=(y-M)*.55}else{A=x;M=y}L.push([A,M])}return RC[id]=L},
 // o coice p (ângulo) e v (velocidade dele) depois de T segundos: volta sozinho
 decai=(p,v,T)=>{p=[...p];v=[...v];while(T>1e-6){const K=Math.min(T,1/64);T-=K;const e=Math.exp(-8*K),l=Math.hypot(p[0]*e,p[1]*e),s=l>18*K?(l-18*K)/l*e:0;for(let j=0;j<2;j++){p[j]=p[j]*s+v[j]*K*.5;v[j]*=Math.exp(-4.5*K);p[j]+=v[j]*K*.5}}return[p,v]},
 // coice do tiro i da rajada: velocidade que ele soma
 chute=(q,m,i)=>{const[A,M]=recuo(q,m)[Math.floor(i)%64],w=i<4&&TABA[q].au?.75+.25*i/4:1;return[-Math.cos(A*rad)*M*w,-Math.sin(A*rad)*M*w]},
 // no jogo o segundo modo é a luneta ou o silenciador posto; as armas de silenciador quase sempre estão com ele
 modoT=(q,zo)=>TABA[q].z?zo?1:0:/silencer/.test(q)?1:0;
