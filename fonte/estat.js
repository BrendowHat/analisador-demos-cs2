// Estatísticas por jogador. Só contagens diretas da demo.
function estatisticas(D,lado){
 const S=D.players.map((p,i)=>({p,i,n:0,k:0,d:0,a:0,hs:0,ok:0,od:0,kast:0,tk:0,td:0,m:[0,0,0,0,0,0],cv:0,ct:0,awp:0,sm:0,nn:{smoke:0,flash:0,fire:0,he:0,decoy:0},g:0,en:0,fa:0,ut:0,dm:0,sv:0,temDm:true}));
 for(const r of D.rounds){const E=r.pl.map((p,j)=>!lado||p.side===lado),K=r.kills.map(q=>({...q,bom:q.a!=null&&r.pl[q.a].side!==r.pl[q.v].side})),k=r.pl.map(()=>0),as=r.pl.map(()=>0),morto=r.pl.map(()=>null),troc=r.pl.map(()=>0);
  let abriu=false;for(const q of K){if(morto[q.v]==null)morto[q.v]=q.t;if(q.bom){k[q.a]++;if(E[q.a]){const s=S[q.a];s.k++;s.hs+=q.hs;s.sm+=q.sm;if(q.w==='awp')s.awp++}if(!abriu){abriu=true;if(E[q.a])S[q.a].ok++;if(E[q.v])S[q.v].od++}}if(E[q.v])S[q.v].d++;if(q.as!=null&&r.pl[q.as].side!==r.pl[q.v].side){as[q.as]++;if(E[q.as]){S[q.as].a++;if(q.fa)S[q.as].fa++}}
   if(q.bom)for(const z of K)if(z.a===q.v&&z.bom&&z.t<q.t&&q.t-z.t<=5&&z.v!==q.a&&!z.tr){z.tr=1;troc[z.v]=1;if(E[q.a])S[q.a].tk++;if(E[z.v])S[z.v].td++}}
  // clutch: ficou sozinho contra pelo menos 1
  for(const L of['T','CT']){const O=L==='T'?'CT':'T',V=r.pl.map((p,j)=>p.side===L?j:-1).filter(j=>j>=0),W=r.pl.map((p,j)=>p.side===O?j:-1).filter(j=>j>=0),fim=(r.e-r.s)/64;let c=null;for(const q of K){if(q.t>fim)break;const a=V.filter(j=>morto[j]==null||morto[j]>q.t),b=W.filter(j=>morto[j]==null||morto[j]>q.t).length;if(a.length===1&&b>0){c={j:a[0],b};break}}if(c&&E[c.j]){S[c.j].ct++;if(r.win===L){S[c.j].cv++;(S[c.j].cl||=[]).push([c.b,r.n])}}}
  r.pl.forEach((p,j)=>{if(!E[j])return;const s=S[j];s.n++;s.m[Math.min(5,k[j])]++;const vivo=morto[j]==null;if(vivo)s.sv++;if(k[j]||as[j]||vivo||troc[j])s.kast++;if(r.dm)s.dm+=r.dm[j];else s.temDm=false})}
 for(const g of D.nades){const s=S[g.p];if(lado&&g.side!==lado)continue;s.g++;s.nn[g.k]++;s.en+=(g.en||[]).length;s.ut+=g.dmg||0}
 for(const s of S){const n=s.n||1;s.adr=s.temDm?s.dm/n:lado?null:s.p.dmg/n;s.dif=s.k-s.d;s.hp=s.k?s.hs/s.k:0;s.kp=s.kast/n;s.kpr=s.k/n;s.dpr=s.d/n;s.od2=s.ok+s.od?s.ok/(s.ok+s.od):null;s.ab=s.ok-s.od;s.multi=s.m[2]+s.m[3]+s.m[4]+s.m[5];s.epf=s.nn.flash?s.en/s.nn.flash:null;s.utr=s.ut/n;s.svp=s.sv/n;s.inc=s.nn.fire;s.smk=s.nn.smoke;s.fls=s.nn.flash;s.hes=s.nn.he;s.m2=s.m[2];s.m3=s.m[3];s.m4=s.m[4];s.m5=s.m[5]}
 return S}
