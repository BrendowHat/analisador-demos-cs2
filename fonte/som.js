// ---------- sons do CS2, usados no replay 2D e no round em 3D
// busca/sons.bin traz os áudios, os eventos do jogo (volume, alcance, abafamento), o instante de cada som nas animações de arma e o tipo de chão de cada ponto do mapa
const w16=v=>(v+32768&65535)-32768,abre16=m=>{let a=m;if(typeof m==='string'){const s=atob(m),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);a=new Int16Array(u.buffer)}else a=new Int16Array(m);const q=a.length/6;for(let c=0;c<6;c++)for(let k=1;k<q;k++)a[c*q+k]=w16(a[c*q+k]+a[c*q+k-1]);return{a,q}};
const SOM=(()=>{const RA=Math.PI/180;let ac=null,saida=null,B=null,H=null,CH=null,baixa=null,bufs=[],L=[],LA=[],M=[],vivos=new Set,ult={},D=null,r=null,lig=false,vz=1;
 const zip=async b=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 async function baixar(){const q=await fetch('busca/sons.bin?v=2');if(!q.ok)throw Error('sons '+q.status);const b=new Uint8Array(await q.arrayBuffer()),n=new DataView(b.buffer).getUint32(4,true),h=JSON.parse(new TextDecoder().decode(await zip(b.subarray(8,8+n))));CH=await zip(b.subarray(8+n,8+n+h.gz));B=b.subarray(8+n+h.gz);H=h}
 // liga o áudio; o navegador só deixa tocar depois de um clique ou tecla
 async function liga(){lig=true;if(!ac){ac=new(window.AudioContext||window.webkitAudioContext)();/* só segura os picos que passariam do limite: apertar mais que isso tira a pancada do tiro */saida=ac.createDynamicsCompressor();saida.threshold.value=-3;saida.knee.value=3;saida.ratio.value=20;saida.attack.value=.002;saida.release.value=.1;const v=ac.createGain();v.gain.value=.8;saida.connect(v).connect(ac.destination)}
  if(!H){try{await(baixa||=baixar())}catch(e){baixa=null;throw e}}if(lig&&D&&!L.length)monta()}
 function desliga(){lig=false;para();if(ac)ac.suspend()}
 const buf=i=>bufs[i]??(bufs[i]={b:null,p:ac.decodeAudioData(B.slice(H.arq[i][0],H.arq[i][0]+H.arq[i][1]).buffer).then(b=>{bufs[i].b=b}).catch(()=>{})});
 const prepara=n=>{const e=H.ev[n];if(!e||e.pr)return;e.pr=1;e.f.forEach(buf);(e.h||[]).forEach(prepara)};
 // ---------- onde cada um está
 const arma=n=>{const k=String(n||'').replace(/^weapon_/,'').toLowerCase().replace(/[^a-z0-9]/g,'');const v=H.nome[k];return v&&!/^knife/.test(v)?v:(v||/knife|dagger|karambit|bayonet/.test(k)?'knife':null)},no=(a,i)=>{let v=a&&a[0]?a[0][1]:0;for(const q of a||[]){if(q[0]>i)break;v=q[1]}return v};
 function onde(j,t){const m=M[j];if(!m){const p=r.pl[j],i=Math.max(0,Math.min(p.x.length-1,Math.round(t/D.step)));return{p:[p.x[i],p.y[i],0],yaw:p.a[i],pit:0,ag:0}}
  const{a,q}=m,x=Math.max(0,Math.min(q-1.001,t*16)),i=Math.floor(x),g=(c,k)=>a[c*q+Math.min(q-1,k)],lo=Math.hypot(g(0,i+1)-g(0,i),g(1,i+1)-g(1,i))>120?0:x-i,l=c=>(g(c,i)+(g(c,i+1)-g(c,i))*lo)/2;return{p:[l(0),l(1),l(2)],yaw:g(3,i)/100,pit:g(4,i)/100,ag:(g(5,i)&127)/100}}
 // o chão embaixo do ponto: a superfície mais alta que não passa do pé
 function piso(x,y,z,mp=D.map){const m=H.mapas[mp];if(!m)return'Default';const[x0,y0,w,h,n,o]=m;if(!m.ix){m.ix=new Uint32Array(w*h+1);for(let i=0;i<w*h;i++)m.ix[i+1]=m.ix[i]+CH[o+i];m.z=new DataView(CH.buffer,CH.byteOffset+o+w*h+n)}
  const X=Math.floor(x/32)-x0,Y=Math.floor(y/32)-y0;let me=1e9,t=null;for(const[a,b]of[[0,0],[1,0],[-1,0],[0,1],[0,-1]]){const u=X+a,v=Y+b;if(u<0||v<0||u>=w||v>=h)continue;const c=v*w+u;for(let i=m.ix[c];i<m.ix[c+1];i++){const d=z-m.z.getInt16(i*2,true)*8,e=d<-20?1e9:Math.abs(d);if(e<me&&e<72){me=e;t=CH[o+w*h+i]}}if(t!=null)break}return t==null?'Default':H.chao[t]}
 const acha=(...N)=>N.find(n=>H.ev[n]),passo=(l,p,mp)=>{const s=piso(p[0],p[1],p[2],mp);return acha(`${l}_${s}.StepLeft`,`${l.toLowerCase()}_${s.toLowerCase()}.StepLeft`,`${l}_Default.StepLeft`)};
 // ---------- lista de sons do round. so: só quem está sendo visto escuta, como no jogo. g: som forte. Sem ninguém selecionado, os outros tocam mais baixo
 function monta(){L=[];LA=[];M=r.m3?r.m3.map(abre16):[];const S=D.step,A=(t,n,o)=>{if(n&&H.ev[n])L.push({t,n,...o})},clipe=(c,t0,o,ate=1e9)=>{for(const[u,n,so]of c||[])if(t0+u<ate)A(t0+u,n,{...o,so})},fim=(r.e-r.s)/64;
  const troca=r.pl.map(()=>[]);r.pl.forEach((p,j)=>{const w=p.w||[];w.forEach(([i,n],k)=>troca[j].push([k?i*S-.12:-9,n<0?null:arma(D.weapons[n])]))});const naMao=(j,t)=>{let k=null,d=1e9,a=-9;for(const[u,q]of troca[j]){if(u>t){d=u;break}k=q;a=u}return[k,d,a]};
  const morreu=r.pl.map(()=>1e9);for(const k of r.kills)morreu[k.v]=Math.min(morreu[k.v],k.t);
  r.pl.forEach((p,j)=>{const o={j},mo=morreu[j];troca[j].forEach(([t,k],i)=>{const a=k&&H.arma[k];if(i&&a&&t<mo)clipe(a.saca.e,t,o,Math.min(mo,troca[j][i+1]?.[0]??1e9))});
   (p.f||[]).forEach(([i,v],x)=>{const t=Math.max(0,i*S-.12),b=(p.f[x+1]?.[0]??1e9)*S-.12,ant=x?p.f[x-1][1]:0,[k,sai]=naMao(j,t+.13),a=k&&H.arma[k];if(!a)return;if((v>>1)!==(ant>>1)&&a.zoom&&t<mo)A(t+.12,a.zoom[v>>1?0:1],o);
    if(!(v&1)||ant&1||!a.rec)return;let f=b;for(let y=x+1;y<p.f.length&&p.f[y][1]&1;y++)f=(p.f[y+1]?.[0]??1e9)*S-.12;const c=a.rec,ate=Math.min(f+.35,sai,mo);
    // escopeta: põe um cartucho por volta, até acabar a recarga
    if(c.l){const[a0,b0]=c.l,q=b0-a0,u=f-(c.d-b0);for(const[z,n,so]of c.e)if(z<a0)A(t+z,n,{...o,so});else if(z<b0)for(let k=t+z;k<Math.min(u,ate)&&k<t+40;k+=q)A(k,n,{...o,so});else if(u+z-b0<ate)A(u+z-b0,n,{...o,so})}else clipe(c.e,t,o,ate)})});
  for(const[t,j]of r.shots){const[k,d]=naMao(j,t),a=k&&H.arma[k];if(!a||!a.tiro)continue;A(t,a.tiro,{j,g:1,tiro:1});clipe(a.fer,t,{j},Math.min(d,morreu[j]))}
  for(const[t,j]of r.fc||[])A(t,'Weapon_Knife.Slash',{j});
  // passos, pulos, quedas e escadas de mão, a partir do movimento. Andar devagar ou agachado não faz barulho
  M.forEach(({a,q},j)=>{const l=r.pl[j].side,o={j},z=k=>a[2*q+k]/2;let ac=.5,no=0,ul=-9,es=0;for(let k=1;k<q;k++){const t=k/16,F=a[5*q+k],vx=(a[k]-a[k-1])*8,vy=(a[q+k]-a[q+k-1])*8,vz=(z(k)-z(k-1))*16,v=Math.hypot(vx,vy);if(!(F&256)||v>900){ac=.5;no=0;continue}const P=()=>[a[k]/2,a[q+k]/2,z(k)];
    if(F&128){no++;const az=k>1?vz-(z(k-1)-z(k-2))*16:0;es=Math.abs(az)<12&&Math.abs(vz)>90&&no>3?es+1:0;if(es>4&&t-ul>.36){ul=t;A(t,acha(l+'_Ladder.StepLeft'),o)}
     if(no===1&&k+1<q&&(z(k+1)-z(k-1))*8>130){A(t,passo(l,P()),o);A(t,`Gear.JumpLand.${l}`,o)}continue}
    if(no>4&&es<4){const s=piso(...P());A(t,acha(`Land_${s}.StepLeft`,'Land_Default.StepLeft'),o);A(t,`Gear.JumpLand.${l}`,o);ac=0}no=0;es=0;
    if(v<140||(F&127)>50){ac=Math.min(ac,.5);if(v<40)ac=.5;continue}ac+=Math.min(1,Math.max(.72,v/250))/16/.31;if(ac>=1){ac-=1;A(t,passo(l,P()),o);A(t,`Gear.${l}`,o)}}});
  // granadas: pino, arremesso, batidas e o efeito
  const GN={smoke:['smokegrenade','SmokeGrenade.Bounce'],flash:['flashbang','Flashbang.Bounce'],he:['hegrenade','HEGrenade.Bounce'],decoy:['decoy','HEGrenade.Bounce'],fire:['molotov','Molotov.Bounce'],inc:['incendiarygrenade','IncGrenade.Bounce']};
  for(const n of D.nades){if(n.r!==r.n)continue;const inc=n.side==='CT',[k,ba]=GN[n.k==='fire'&&inc?'inc':n.k],a=H.arma[k],o={j:n.p},de=Math.max(naMao(n.p,n.t-.3)[2]+.5,n.t-1);clipe(a.pino.e,de,o,n.t);clipe(a.joga.e,n.t-.07,{...o,g:n.k!=='decoy'?1:0});
   const C=n.path,dt=(n.d-n.t)/Math.max(1,C.length-1);let u=-9;if(C[0]&&C[0].length>2)for(let i=1;i<C.length-1;i++){const d=[0,1,2].map(c=>(C[i+1][c]-2*C[i][c]+C[i-1][c])/dt+(c===2?320*dt:0)),t=n.t+i*dt;if(Math.hypot(...d)>120&&t-u>.16){u=t;A(t,ba,{p:C[i]})}}
   if(!n.ok||n.k==='decoy')continue;const p=n.l,e={p,g:1};if(n.k==='smoke')A(n.d,'BaseSmokeEffect.Sound',e);else if(n.k==='he')A(n.d,'BaseGrenade.Explode',e);
   else if(n.k==='flash'){A(n.d,'Flashbang.Explode',e);for(const[j,d]of[...(n.en||[]),...(n.al||[])])A(n.d,`Flashbang.Ring.${d>3?'Long':d>1.8?'Medium':'Short'}`,{j,eu:j})}
   else{const f=n.e??n.d+(inc?5.5:7);A(n.d,inc?'IncGrenade.Start':'Molotov.Start',e);LA.push({t:n.d+.2,f,n:'Inferno.Loop',p,g:1});A(f,f-n.d<4.5?'Molotov.Extinguish':'Inferno.FadeOut',e)}}
  // acertos e mortes: quem atirou, quem levou e quem está perto escutam sons diferentes
  const alvo=(b,v,a)=>({[-1]:b+'.Onlooker',[v]:b+'.Victim',...(a!=null&&a>=0&&a!==v?{[a]:b+'.AttackerFeedback'}:{})});
  for(const k of r.kills){const c=no(r.pl[k.v].ar,k.t/S),p=[k.x,k.y,M[k.v]?onde(k.v,k.t).p[2]:0],b=`Player.Death${k.hs?'HeadShot':'Body'}${(k.hs?c%10000>=1000:c%1000>0)?'Armor':''}`,q=alvo(b,k.v,k.a);A(k.t,q[-1],{p,q,g:1});if(!k.hs)A(k.t+.03,'Player.Death',{p,g:1})}
  for(const[t,v,a,f]of r.hu||[]){if(Math.abs(t-morreu[v])<.05||t>morreu[v])continue;if(f&4){A(t,f&8?'Weapon_Knife.Hit.Heavy.Flesh':'Weapon_Knife.Hit.Light.Flesh',{j:v});continue}const q=alvo(`Player.Damage${f&1?'HeadShot':'Body'}${f&2?'Armor':''}`,v,a);A(t,q[-1],{j:v,q})}
  // bomba
  if(r.bomb){const b=r.bomb,p=[b.x,b.y,M[b.p]?onde(b.p,b.t).p[2]:0],o={p,g:1},w=String(r.why),ex=/explod|^1$/.test(w),ds=/defus|^7$/.test(w),ate=ex||ds?fim:b.t+40;clipe(H.arma.c4.plant.e,b.t-3.2,{j:b.p},b.t);A(b.t,'c4.plant',o);for(let t=b.t+1;t<Math.min(ate,b.t+39.8);t+=Math.max(.15,.1+.9*(40-(t-b.t))/40))A(t,t>b.t+30?'C4.PlantSound_10sec':'C4.PlantSound',{...o,bip:1});for(const[t]of r.df||[])A(t,'c4.disarmstart',o);if(ex){A(fim-1,'C4.ExplodeWarning',o);A(fim,'c4.explode',o)}if(ds)A(fim,'c4.disarmfinish',o)}
  L.sort((x,y)=>x.t-y.t);for(const n of new Set([...L,...LA].flatMap(x=>x.q?Object.values(x.q):[x.n])))prepara(n)}
 // ---------- tocar
 const curva=(c,d)=>{if(!c||!c.length)return 1;if(d<=c[0][0])return c[0][1];for(let i=1;i<c.length;i++)if(d<=c[i][0]){const[a,x]=c[i-1],[b,y]=c[i];return x+(y-x)*(d-a)/Math.max(1,b-a)}return c[c.length-1][1]};
 // posição do som em relação ao ouvido: direita, cima e frente
 function lugarS(x,e,t,E){const b=x.p||onde(x.j,t).p,s=[b[0],b[1],b[2]+(E.z??(x.j!=null&&!x.p?50:8))],d=s.map((v,i)=>v-E.ou[i]);return{s,d,n:Math.hypot(...d)}}
 function calc(x,ev,t,o){if(!o.ou)return{v:ev.v*(x.g?.7:.3),l:o.lado(x.p||onde(x.j,t).p)};const c=lugarS(x,ev,t,{z:ev.z,ou:o.ou.p}),y=o.ou.yaw*RA,a=o.ou.pit*RA,F=[Math.cos(a)*Math.cos(y),Math.cos(a)*Math.sin(y),-Math.sin(a)],R=[Math.sin(y),-Math.cos(y),0],U=[Math.sin(a)*Math.cos(y),Math.sin(a)*Math.sin(y),Math.cos(a)],k=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];return{v:ev.v*curva(ev.c,c.n),n:c.n,s:c.s,x:[k(c.d,R),k(c.d,U),-k(c.d,F)]}}
 function solta(x,n,t,o,laco){const ev=H.ev[n];if(!ev)return;if(!laco)for(const h of ev.h||[])solta(x,h,t,o);if(!ev.f.length)return;const c=calc(x,ev,t,o);if(!laco&&c.v<.004)return;const ch=n+'|'+(x.j??x.p);if(!laco&&ac.currentTime-(ult[ch]??-1)<.035)return;ult[ch]=ac.currentTime;
  const b=buf(ev.f[Math.random()*ev.f.length|0]);if(!b.b)return;const s=ac.createBufferSource(),g=ac.createGain(),z={s,g,x,ev,laco};s.buffer=b.b;s.loop=!!laco;if(laco){s.loopStart=.05;s.loopEnd=b.b.duration-.05}const q=ev.r||[0,0];s.playbackRate.value=((ev.p||1)+q[0]+Math.random()*(q[1]-q[0]))*Math.min(1,o.vel);let u=s;
  // atrás de parede o som chega mais baixo e sem agudos
  let ab=1;if(c.n>60&&ev.o&&o.tapa&&o.tapa(c.s)){const f=ac.createBiquadFilter();f.type='lowpass';f.frequency.value=600+5200*(1-ev.o);u.connect(f);u=f;ab=1-.5*ev.o}
  z.ab=ab;g.gain.value=laco?0:Math.min(1.6,c.v*ab);if(laco)g.gain.setTargetAtTime(c.v*ab,ac.currentTime,.12);u.connect(g);
  if(!c.x){const p=ac.createStereoPanner?ac.createStereoPanner():null;if(p){p.pan.value=c.l;g.connect(p).connect(saida)}else g.connect(saida)}else if(x.meu||!x.p&&x.j===o.eu&&c.n<90||curva(ev.s,c.n)>.5&&ev.s)g.connect(saida);
  else{const p=ac.createPanner();p.panningModel='HRTF';p.distanceModel='linear';p.rolloffFactor=0;poe(p,c.x,0);g.connect(p).connect(saida);z.p=p}
  s.onended=()=>{vivos.delete(z);g.disconnect()};vivos.add(z);s.start(ac.currentTime+(ev.a||0));return z}
 function poe(p,[x,y,z],m){const d=Math.hypot(x,y,z)||1,v=[x/d,y/d,z/d];['positionX','positionY','positionZ'].forEach((k,i)=>{if(p[k])m?p[k].setTargetAtTime(v[i],ac.currentTime,m):p[k].value=v[i]});if(!p.positionX)p.setPosition(...v)}
 function para(){for(const z of vivos){try{z.s.onended=null;z.s.stop()}catch(e){}z.g.disconnect()}vivos.clear();for(const l of LA)l.z=null}
 // chamado a cada quadro. o: {vel, eu: quem está sendo visto, ou: {p,yaw,pit} de onde se escuta, lado(p): lado no mapa quando não há ouvido, tapa(p): tem parede no meio}
 function anda(t0,t,o){if(!lig||!ac||!H||!D)return;if(ac.state==='suspended')ac.resume();if(o.vel>4){if(vivos.size)para();return}if(t<t0||t-t0>.6){para();t0=t}
  let a=0,b=L.length;while(a<b){const m=a+b>>1;L[m].t<=t0?a=m+1:b=m}for(;a<L.length&&L[a].t<=t;a++){const x=L[a];if(x.so&&x.j!==o.eu||x.eu!=null&&x.eu!==o.eu||o.vel>2&&(!x.g||x.tiro||x.bip))continue;solta(x,x.q&&o.eu!=null?x.q[o.eu]||x.n:x.n,t,o)}
  for(const l of LA){const on=t>=l.t&&t<l.f;if(on&&!l.z)l.z=solta(l,l.n,t,o,1);else if(!on&&l.z){const z=l.z;l.z=null;z.g.gain.setTargetAtTime(0,ac.currentTime,.15);z.s.stop(ac.currentTime+.8)}}
  // o ouvido gira e anda enquanto o som ainda toca
  if(o.ou)for(const z of vivos){if(!z.p&&!z.laco)continue;const c=calc(z.x,z.ev,t,o);if(z.p)poe(z.p,c.x,.03);z.g.gain.setTargetAtTime(Math.min(1.6,c.v*z.ab),ac.currentTime,.05)}}
 // treino: toca na hora, sem demo. p: de onde sai, ou nada para quem está jogando; o.laco: som contínuo por tantos segundos
 function agora(n,p,o){if(!lig||!ac||!H||!n||!H.ev[n])return;if(ac.state==='suspended')ac.resume();const q={vel:1,eu:null,...o},z=solta({p:p||[...o.ou.p],meu:!p},n,0,q,o.laco);if(o.laco&&z){const f=ac.currentTime+o.laco;z.g.gain.setTargetAtTime(0,f,.15);z.s.stop(f+.8)}return z}
 // deixa os áudios de uma arma prontos antes do primeiro uso
 const GRS={smokegrenade:['SmokeGrenade.Bounce','BaseSmokeEffect.Sound'],flashbang:['Flashbang.Bounce','Flashbang.Explode','Flashbang.Ring.Long','Flashbang.Ring.Medium','Flashbang.Ring.Short'],hegrenade:['HEGrenade.Bounce','BaseGrenade.Explode'],molotov:['Molotov.Bounce','Molotov.Start','Inferno.Loop'],incendiarygrenade:['IncGrenade.Bounce','IncGrenade.Start']};
 function pronta(k){if(!H||!ac)return;const a=H.arma[arma(k)];if(!a)return;for(const c of[a.saca,a.rec,a.pino,a.joga])for(const[,n]of c&&c.e||[])prepara(n);for(const[,n]of a.fer||[])prepara(n);for(const n of[a.tiro,...(a.zoom||[]),...(GRS[k]||[])])if(n)prepara(n);if(a.tiro)for(const n of Object.keys(H.ev).filter(n=>/\.BulletImpact$|^Bounce\./.test(n)))prepara(n);if(/^knife/.test(k))for(const n of['Weapon_Knife.Slash',...['Heavy','Light'].flatMap(t=>['Flesh','Thud'].map(q=>`Weapon_Knife.Hit.${t}.${q}`)),'Gear.T','Gear.CT','Gear.JumpLand.T','Gear.JumpLand.CT',...['','Armor'].flatMap(c=>['HeadShot','Body'].map(q=>`Player.Damage${q}${c}.AttackerFeedback`)),...Object.keys(H.ev).filter(n=>/^(T|CT|Land)_(Default|Concrete|Dirt|Tile|Wood|Metal|Gravel|Sand)\.StepLeft$/i.test(n))])prepara(n)}
 return{liga,desliga,anda,para,agora,prepara:pronta,arma:k=>H&&H.arma[arma(k)]||null,passo:(l,p,m)=>H?passo(l,p,m):null,queda:(p,m)=>H?acha(`Land_${piso(p[0],p[1],p[2],m)}.StepLeft`,'Land_Default.StepLeft'):null,get pronto(){return!!H},pausa(){if(ac&&ac.state==='running')ac.suspend()},solta1(){if(lig&&ac&&ac.state==='suspended')ac.resume()},round(d,i){para();D=d;r=d.rounds[i];L=[];LA=[];if(lig&&H)monta()},onde,get lista(){return L},get lacos(){return LA},get ligado(){return lig},get tocando(){return vivos.size},get ctx(){return ac}}})();
