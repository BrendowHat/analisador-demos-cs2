// Leitura tática dos rounds: só regras fixas sobre posição, tempo, granadas e abates. Sem IA.
function lerTatica(D,MP){
const D2=(a,b,c,d)=>Math.hypot(a-c,b-d),R=D.rounds,S=D.step,RAIO=950,at=(a,i)=>{let r=a[0][1];for(const q of a){if(q[0]>i)break;r=q[1]}return r};
// centro de cada bomb: média das plantadas da partida; sem plantada, o ponto do radar
const site={};for(const s of['A','B']){const p=R.filter(r=>r.bomb&&r.bomb.site===s).map(r=>r.bomb);if(p.length)site[s]=[p.reduce((a,b)=>a+b.x,0)/p.length,p.reduce((a,b)=>a+b.y,0)/p.length];else if(MP&&MP['bomb'+s+'_x']!=null)site[s]=[MP.x+MP['bomb'+s+'_x']*MP.s*1024,MP.y-MP['bomb'+s+'_y']*MP.s*1024]}
const temSites=site.A&&site.B,vert=temSites&&D2(...site.A,...site.B)<700&&MP&&MP.low,no=(p,i,s,r)=>{if(!site[s]||at(p.h,i)<=0)return false;if(vert&&p.z&&(at(p.z,i)?'B':'A')!==s)return false;return D2(p.x[i],p.y[i],...site[s])<r};
const outro=s=>s==='A'?'B':'A',gr=n=>n.k==='smoke'||n.k==='flash'||n.k==='fire'||n.k==='he';
return R.map(r=>{
 const T=r.pl.filter(p=>p.side==='T'),C=r.pl.filter(p=>p.side==='CT'),N=D.nades.filter(n=>n.r===r.n),fim=(r.e-r.s)/64,nI=r.pl[0].x.length,iF=Math.min(nI-1,Math.floor(fim/S)),tP=r.bomb?r.bomb.t:null,o={n:r.n,alvo:null,entrada:null,tags:[],fatos:[]};
 const vivos=(L,i)=>L.filter(p=>at(p.h,i)>0).length;
 // entrada: primeiro momento em que 3 TRs (ou todos os vivos, se menos) pisam no mesmo bomb
 if(temSites){const ate=tP!=null?Math.floor(tP/S):iF;const ent=s=>{for(let i=0;i<=ate;i++){const v=vivos(T,i),m=Math.min(3,v);if(m>1&&T.filter(p=>no(p,i,s,RAIO)).length>=m)return i*S}return null};
  if(r.bomb){o.alvo=r.bomb.site;const e=ent(o.alvo);o.entrada=e!=null?e:tP}else{const a=ent('A'),b=ent('B');if(a!=null||b!=null){o.alvo=b==null||a!=null&&a>b?'A':'B';o.entrada=o.alvo==='A'?a:b}}}
 else if(r.bomb){o.alvo=r.bomb.site;o.entrada=tP}
 // estilo da entrada
 if(o.entrada!=null&&temSites){const e=o.entrada,i=Math.min(nI-1,Math.floor(e/S)),cai=(s,de,a)=>N.filter(n=>n.side==='T'&&gr(n)&&n.t>=de&&n.t<=a&&D2(n.l[0],n.l[1],...site[s])<1500),u=cai(o.alvo,e-14,e+4),f=cai(outro(o.alvo),0,e-6);
  o.util=u.length;const sm=cai(o.alvo,e-20,e+4).filter(n=>n.k==='smoke').length;
  if(e<=35)o.estilo='rush';else if(u.length>=4&&sm>=1)o.estilo='execução';else if(e>=80)o.estilo='lento';else o.estilo='entrada direta';
  // dividido: os TRs chegam por lados opostos do bomb
  const j=Math.max(0,i-Math.round(4/S)),V=T.filter(p=>at(p.h,j)>0).map(p=>[p.x[j],p.y[j]]).filter(p=>{const d=D2(...p,...site[o.alvo]);return d>350&&d<2600}),an=V.map(p=>Math.atan2(p[1]-site[o.alvo][1],p[0]-site[o.alvo][0])).sort((a,b)=>a-b);
  if(an.length>=3&&!vert){let best=null;for(let a=0;a<an.length;a++)for(let b=a+1;b<an.length;b++){const g1=an.slice(a,b),g2=[...an.slice(b),...an.slice(0,a).map(x=>x+2*Math.PI)];if(Math.min(g1.length,g2.length)<1||g1.length+g2.length<4&&Math.min(g1.length,g2.length)<1)continue;const m=x=>x.reduce((s,y)=>s+y,0)/x.length,w=x=>Math.max(...x)-Math.min(...x),dd=Math.abs(((m(g2)-m(g1)+3*Math.PI)%(2*Math.PI))-Math.PI);if(w(g1)<1.05&&w(g2)<1.05&&dd>1.45&&(!best||dd>best))best=dd}if(best)o.tags.push('dividido')}
  if(f.length>=3&&cai(o.alvo,0,e-6).length<f.length&&Math.max(...f.map(n=>n.t))<e-6&&T.filter(p=>{const q=Math.min(nI-1,Math.floor(f[f.length-1].t/S));return no(p,q,outro(o.alvo),1900)}).length<=2)o.tags.push('fake');
  // troca de bomb: 3 ou mais grudados no outro bomb antes
  for(let q=0;q<i;q+=2)if(T.filter(p=>no(p,q,outro(o.alvo),RAIO)).length>=3){o.tags.push('troca de bomb');break}
 }else o.estilo='sem entrada';
 // defesa: onde os CTs estavam aos 20 s de round
 if(temSites){const q=Math.min(iF,Math.round(20/S)),c={A:0,B:0,meio:0};for(const p of C){if(at(p.h,q)<=0)continue;if(vert){c[at(p.z,q)?'B':'A']++;continue}const a=D2(p.x[q],p.y[q],...site.A),b=D2(p.x[q],p.y[q],...site.B);if(Math.min(a,b)>1700||Math.abs(a-b)<350)c.meio++;else c[a<b?'A':'B']++}o.def=c}
 // abertura e troca de abate
 const K=r.kills.filter(q=>q.a!=null&&r.pl[q.a].side!==r.pl[q.v].side);if(K[0]){const k=K[0];o.abre={side:r.pl[k.a].side,a:k.a,v:k.v,t:k.t};const tr=r.kills.find(q=>q.v===k.a&&q.t>k.t&&q.t-k.t<=5&&q.a!=null&&r.pl[q.a].side===r.pl[k.v].side);if(tr)o.abre.troca=tr.t-k.t}
 // vantagem numérica, virada e clutch
 let a={T:T.length,CT:C.length},pior=0,cl=null;if(r.win){const w=r.win,l=w==='T'?'CT':'T';for(const q of r.kills){if(q.t>fim+.05)break;a[r.pl[q.v].side]--;if(a[l]-a[w]>pior){pior=a[l]-a[w];o.virada={de:a[w],contra:a[l],t:q.t}}if(a[w]===1&&!cl&&a[l]>=1){const j=r.pl.findIndex((p,z)=>p.side===w&&!r.kills.some(k=>k.v===z&&k.t<=q.t));cl={j,contra:a[l],t:q.t}}}if(pior<2)delete o.virada;if(cl&&cl.contra>=2)o.clutch=cl;
  o.vivos={T:a.T,CT:a.CT};
  if(tP!=null){const pv=r.kills.filter(q=>q.t<=tP&&r.pl[q.v].side==='CT').length;o.pos={ct:C.length-pv,tr:T.length-r.kills.filter(q=>q.t<=tP&&r.pl[q.v].side==='T').length,ret:w==='CT'}}
  const v=r.kills.filter(q=>q.t<=fim+.05);if(a[l]>0&&/ct_killed|t_killed|[89]$/.test(String(r.why))===false&&a[l]>=1&&(w==='T'&&tP!=null||w==='CT'&&tP==null)&&!v.some(q=>q.t>fim-6))o.guardou=a[l]}
 return o})}
