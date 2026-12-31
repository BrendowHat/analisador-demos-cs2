// Simulador de granadas do CS2: caixa de 4 unidades varrida contra os triângulos de colisão do mapa
pub type V=[f32;3];
#[inline(always)]pub fn sub(a:V,b:V)->V{[a[0]-b[0],a[1]-b[1],a[2]-b[2]]}
#[inline(always)]pub fn add(a:V,b:V)->V{[a[0]+b[0],a[1]+b[1],a[2]+b[2]]}
#[inline(always)]pub fn mul(a:V,k:f32)->V{[a[0]*k,a[1]*k,a[2]*k]}
#[inline(always)]pub fn dot(a:V,b:V)->f32{a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
#[inline(always)]pub fn cross(a:V,b:V)->V{[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}
pub fn norm(a:V)->V{let l=dot(a,a).sqrt();if l>0.{mul(a,1./l)}else{a}}
#[derive(Clone,Copy)]pub struct Tri{pub v:[V;3],pub n:V,pub a:u8}
#[derive(Clone,Copy)]struct No{mn:V,e:u32,mx:V,q:u32} // q>0: folha com q triângulos a partir de e; senão filhos e, e+1
struct Cx{l:V,h:V} // caixa de um triângulo; o número dele anda junto, num vetor à parte, para caber na memória já solta
pub struct Mapa{pub t:Vec<Tri>,no:Vec<No>}
#[derive(Clone,Copy)]pub struct Hit{pub f:f32,pub n:V,pub a:u8,pub i:u32}
impl Mapa{
 pub fn novo(mut t:Vec<Tri>)->Mapa{t.retain(|t|dot(t.n,t.n)>0.5);let n=t.len();let mut m=Mapa{t,no:Vec::with_capacity(n)};if n>0{
  // a divisão mexe só nas caixas; os triângulos mudam de lugar uma vez, no fim
  let mut cs:Vec<Cx>=m.t.iter().map(|t|{let[a,b,c]=t.v;Cx{l:[0,1,2].map(|k|a[k].min(b[k]).min(c[k])),h:[0,1,2].map(|k|a[k].max(b[k]).max(c[k]))}}).collect();let mut id:Vec<u32>=(0..n as u32).collect();
  m.no.push(No{mn:[0.;3],e:0,mx:[0.;3],q:0});m.faz(&mut cs,&mut id,0,0,n);
  for i in 0..n{if id[i]==u32::MAX{continue}let g=m.t[i];let mut j=i;loop{let o=id[j]as usize;id[j]=u32::MAX;if o==i{m.t[j]=g;break}m.t[j]=m.t[o];j=o}}}m}
 fn faz(&mut self,cs:&mut[Cx],id:&mut[u32],i:usize,a:usize,b:usize){#[inline(always)]fn mi(a:f32,b:f32)->f32{if a<b{a}else{b}}#[inline(always)]fn ma(a:f32,b:f32)->f32{if a>b{a}else{b}}
  let(mut mn,mut mx,mut cn,mut cx)=([1e9;3],[-1e9f32;3],[1e9f32;3],[-1e9f32;3]);
  for t in &cs[a..b]{for k in 0..3{let(l,h)=(t.l[k],t.h[k]);mn[k]=mi(l,mn[k]);mx[k]=ma(h,mx[k]);let c=(l+h)*0.5;cn[k]=mi(c,cn[k]);cx[k]=ma(c,cx[k])}}
  self.no[i].mn=mn;self.no[i].mx=mx;let q=b-a;if q<=3{self.no[i].e=a as u32;self.no[i].q=q as u32;return}
  // divisão por SAH em 12 faixas, os três eixos na mesma passada
  const B:usize=12;let mut bb=[[([1e9f32;3],[-1e9f32;3],0usize);B];3];let w=sub(cx,cn);
  for t in &cs[a..b]{for k in 0..3{if w[k]<1e-3{continue}let c=(t.l[k]+t.h[k])*0.5;let z=(((c-cn[k])/w[k]*B as f32)as usize).min(B-1);let s=&mut bb[k][z];for j in 0..3{s.0[j]=mi(s.0[j],t.l[j]);s.1[j]=ma(s.1[j],t.h[j])}s.2+=1}}
  let mut best=(1e30f32,0usize,0f32);for k in 0..3{if w[k]<1e-3{continue}let bb=&bb[k];
   // área e quantidade à esquerda e à direita de cada corte
   let mut r=[[(0f32,0usize);B];2];for(d,r)in r.iter_mut().enumerate(){let(mut l,mut h,mut n)=([1e9f32;3],[-1e9f32;3],0);for z in 0..B{let g=if d==0{z}else{B-1-z};let s=&bb[g];for j in 0..3{l[j]=mi(l[j],s.0[j]);h[j]=ma(h[j],s.1[j])}n+=s.2;if n>0{let d=sub(h,l);r[g]=(d[0]*d[1]+d[1]*d[2]+d[2]*d[0],n)}}}
   for z in 1..B{let(x,y)=(r[0][z-1],r[1][z]);if x.1==0||y.1==0{continue}let c=x.0*x.1 as f32+y.0*y.1 as f32;if c<best.0{best=(c,k,cn[k]+w[k]*z as f32/B as f32)}}}
  let mut m=a;if best.0<1e29{let(k,p)=(best.1,best.2);for j in a..b{if (cs[j].l[k]+cs[j].h[k])*0.5<p{cs.swap(j,m);id.swap(j,m);m+=1}}}
  if m==a||m==b{m=(a+b)/2}
  let f=self.no.len();self.no.push(No{mn:[0.;3],e:0,mx:[0.;3],q:0});self.no.push(No{mn:[0.;3],e:0,mx:[0.;3],q:0});self.no[i].e=f as u32;self.no[i].q=0;self.faz(cs,id,f,a,m);self.faz(cs,id,f+1,m,b)}
 /// caixa de meia-aresta h, de p até p+d; máscara de camadas
 pub fn varre(&self,p:V,d:V,h:V,masc:u32)->Option<Hit>{let inv=d.map(|x|if x.abs()<1e-12{1e12f32.copysign(x)}else{1./x});let mut best=Hit{f:1.0,n:[0.;3],a:0,i:u32::MAX};let mut pil=[0u32;64];let mut s=1;
  while s>0{s-=1;let n=&self.no[pil[s]as usize];if !cx(n,p,inv,h,best.f){continue}
   if n.q>0{for i in n.e..n.e+n.q{let t=&self.t[i as usize];if masc>>t.a&1==0{continue}if let Some((f,q))=tri(t,p,d,h,best.f){best=Hit{f,n:q,a:t.a,i}}}}
   else{let e=n.e;let(a,b)=(&self.no[e as usize],&self.no[e as usize+1]);let c=sub(add(a.mn,a.mx),add(b.mn,b.mx));if dot(c,d)<0.{pil[s]=e+1;pil[s+1]=e}else{pil[s]=e;pil[s+1]=e+1}s+=2}}
  if best.i==u32::MAX{None}else{Some(best)}}
}
#[inline(always)]fn cx(n:&No,p:V,inv:V,h:V,mf:f32)->bool{let(mut a,mut b)=(0f32,mf);for k in 0..3{let x=(n.mn[k]-h[k]-p[k])*inv[k];let y=(n.mx[k]+h[k]-p[k])*inv[k];a=a.max(x.min(y));b=b.min(x.max(y))}a<=b}
/// SAT com movimento; devolve instante de entrada e a normal
#[inline]fn tri(t:&Tri,p:V,d:V,h:V,mf:f32)->Option<(f32,V)>{
 let nd=dot(t.n,d);if nd>=0.{return None}
 let v=[sub(t.v[0],p),sub(t.v[1],p),sub(t.v[2],p)];let r=h[0]*t.n[0].abs()+h[1]*t.n[1].abs()+h[2]*t.n[2].abs();let s=-dot(t.n,v[0]); // distância do centro ao plano
 if s+r<0.{return None}
 let mut te=(r-s)/nd;let mut ts=(-r-s)/nd;let mut nn=t.n;if te>mf||ts<0.{return None}
 macro_rules! eixo{($l:expr,$u:expr)=>{let l:V=$l;let(a,b,c)=(dot(l,v[0]),dot(l,v[1]),dot(l,v[2]));let r=h[0]*l[0].abs()+h[1]*l[1].abs()+h[2]*l[2].abs();let(mn,mx)=(a.min(b).min(c)-r,a.max(b).max(c)+r);let w=dot(l,d);
   if w.abs()<1e-9{if mn>=0.||mx<=0.{return None}}else{let(x,y)=(mn/w,mx/w);let(x,y)=if x<y{(x,y)}else{(y,x)};if x>te+1e-5{te=x;nn=mul(l,if w>0.{-1.}else{1.})}if y<ts{ts=y}if te>ts||te>mf{return None}}}}
 eixo!([1.,0.,0.],0);eixo!([0.,1.,0.],0);eixo!([0.,0.,1.],0);
 for i in 0..3{let e=sub(v[(i+1)%3],v[i]);for l in[[0.,-e[2],e[1]],[e[2],0.,-e[0]],[-e[1],e[0],0.]]{let q=dot(l,l);if q<1e-8*dot(e,e){continue}let l=mul(l,1./q.sqrt());eixo!(l,0);}}
 if te< -0.02/dot(d,d).sqrt().max(1e-6)||ts<0.{return None}
 Some((te.max(0.),nn))}
/// camadas: 0 sólido, 1 deixa bala passar, 2 só jogador, 3 jogador atravessa, 4 só granada, 8 granada atravessa
pub const G:u32=0b11011;pub const P:u32=0b100000111;pub const VIS:u32=0b100001011;
#[derive(Clone,Copy)]pub struct Par{pub h:f32,pub el:f32,pub masc:u32,pub eps:f32,pub lim:f32}
impl Default for Par{fn default()->Par{Par{h:2.,el:0.45,masc:G,eps:0.03125,lim:96000.}}}
#[derive(Clone,Copy,PartialEq)]pub enum Tipo{Smoke,Flash,He,Fogo,Isca}
#[derive(Clone,Copy)]pub struct Est{pub p:V,pub v:V,pub parou:bool,pub b:u32,pub chao:bool}
pub const DT:f32=1./64.;
impl Mapa{
 fn anda(&self,p:V,d:V,k:&Par)->(V,Option<Hit>){let l=dot(d,d).sqrt();if l<1e-6{return(p,None)}match self.varre(p,d,[k.h;3],k.masc){None=>(add(p,d),None),Some(x)=>{let nd=-dot(x.n,d)/l;let f=(x.f-k.eps/(l*nd.max(0.05))).max(0.);(add(p,mul(d,f)),Some(Hit{f,..x}))}}}
 /// nada do mapa dentro desta caixa? Olha só as caixas dos triângulos: na dúvida diz que não
 fn vazio(&self,mn:V,mx:V)->bool{let mut pil=[0u32;64];let mut s=1;while s>0{s-=1;let n=&self.no[pil[s]as usize];if (0..3).any(|k|n.mn[k]>mx[k]||n.mx[k]<mn[k]){continue}if n.q>0{return false}pil[s]=n.e;pil[s+1]=n.e+1;s+=2}true}
 pub fn passo(&self,e:&mut Est,k:&Par){if e.parou{return}e.chao=false;let nz=e.v[2]-320.*DT;let mv=[e.v[0]*DT,e.v[1]*DT,(e.v[2]+nz)*0.5*DT];e.v[2]=nz;let(p,h)=self.anda(e.p,mv,k);e.p=p;
  if let Some(h)=h{e.b+=1;let mut v=sub(e.v,mul(h.n,2.*dot(e.v,h.n)));v=mul(v,k.el);let s=dot(v,v);
   if h.n[2]>0.7{e.chao=true;if s>k.lim{let l=dot(norm(v),h.n);if l>0.5{v=mul(v,1.-l+0.5)}}if s<400.{e.v=[0.;3];e.parou=true;return}}
   e.v=v;let r=(1.-h.f)*DT;let(p,_)=self.anda(e.p,mul(v,r),k);e.p=p}}
}
/// posição e velocidade iniciais a partir do jogador
pub fn solta(olho:V,pitch:f32,yaw:f32,forca:f32,vel:V)->(V,V){let p=if pitch>180.{pitch-360.}else{pitch};let p=p-(90.-p.abs())*10./90.;let(a,b)=(p.to_radians(),yaw.to_radians());let f=[a.cos()*b.cos(),a.cos()*b.sin(),-a.sin()];let s=675.*(forca*0.7+0.3);
 (add([olho[0],olho[1],olho[2]+forca*12.-12.],mul(f,16.)),add(mul(f,s),mul(vel,1.25)))}
pub fn le(b:&[u8])->Vec<Tri>{b.chunks_exact(40).map(|c|{let g=|i:usize|f32::from_le_bytes(c[i*4..i*4+4].try_into().unwrap());let v=[[g(0),g(1),g(2)],[g(3),g(4),g(5)],[g(6),g(7),g(8)]];Tri{v,n:norm(cross(sub(v[1],v[0]),sub(v[2],v[0]))),a:c[36]}}).collect()}

pub const PE:V=[16.,16.,36.];pub const AG:V=[16.,16.,27.];
#[derive(Clone,Copy,Default)]pub struct Fim{pub p:V,pub t:u32,pub b:u32,pub ok:bool}
impl Mapa{
 pub fn chao(&self,x:f32,y:f32,z:f32,q:f32)->Option<f32>{self.varre([x,y,z+27.],[0.,0.,-q],AG,P).filter(|h|h.n[2]>=0.7).map(|h|z-q*h.f+0.03)}
 pub fn cabe(&self,p:V,h:V)->bool{let c=[p[0],p[1],p[2]+h[2]+0.5];self.varre(c,[0.,0.,0.4],[h[0]-0.1,h[1]-0.1,h[2]-0.1],P).is_none()&&self.varre([c[0]-3.,c[1],c[2]],[6.,0.,0.],[h[0]-3.2,h[1]-0.2,h[2]-0.6],P).is_none()&&self.varre([c[0]+3.,c[1],c[2]],[-6.,0.,0.],[h[0]-3.2,h[1]-0.2,h[2]-0.6],P).is_none()}
 /// onde dá para pisar, andando, pulando e caindo a partir dos nascimentos; passo de 16
 pub fn pisa(&self,ini:&[V])->Vec<(i32,i32,f32,bool)>{use std::collections::HashMap;let g=16.;let mut m:HashMap<(i32,i32),Vec<f32>>=HashMap::new();let mut fila=vec![];
  for p in ini{let(i,j)=((p[0]/g).round()as i32,(p[1]/g).round()as i32);if let Some(z)=self.chao(i as f32*g,j as f32*g,p[2]+8.,200.){m.entry((i,j)).or_default().push(z);fila.push((i,j,z))}}
  while let Some((i,j,z))=fila.pop(){for(a,b)in[(1,0),(-1,0),(0,1),(0,-1)]{let(x,y)=(i as f32*g,j as f32*g);let(k,l)=(i+a,j+b);
    for up in[18f32,62.]{let c=[x,y,z+27.];let u=self.varre(c,[0.,0.,up],AG,P).map_or(up,|h|(up*h.f-0.1).max(0.));if up>18.&&u<=18.{break}
     let d=[a as f32*g,b as f32*g,0.];if self.varre([x,y,z+27.+u],d,AG,P).is_some(){continue}
     if let Some(w)=self.chao(x+d[0],y+d[1],z+u,1200.+u){let e=m.entry((k,l)).or_default();if !e.iter().any(|q|(q-w).abs()<9.){e.push(w);fila.push((k,l,w))}break}else{break}}}}
  let mut o:Vec<_>=m.into_iter().flat_map(|((i,j),v)|v.into_iter().map(move|z|(i,j,z))).map(|(i,j,z)|(i,j,z,self.cabe([i as f32*16.,j as f32*16.,z],PE))).collect();o.sort_by(|a,b|(a.0,a.1).cmp(&(b.0,b.1)).then(a.2.total_cmp(&b.2)));o}
 /// tec: 0 parado, 1 agachado, 2 pulo, 3 tecla de andar apertada junto com o pulo, saindo parado (W, ou a direção dos bits 11 a 13)
 /// quanto a mão desce: no jogo ela acompanha o chão embaixo do centro do corpo, não a caixa inteira (rampa, degrau, beirada)
 pub fn desce(&self,pe:V)->f32{let k=pe.map(|v|v.to_bits());if let Some((q,d))=DESCE.get(){if q==k{return d}}let c=[pe[0],pe[1],pe[2]+30.];let d=self.varre(c,[0.,0.,-60.],[3.,3.,0.5],P).map_or(0.,|h|(60.*h.f-29.5).clamp(0.,11.));let d=if d<0.1{0.}else{d};DESCE.set(Some((k,d)));d}
 /// tem espaço para a cabeça do começo do pulo até a granada sair? `d` é o quanto o jogador anda nesse tempo. O corpo sobe 25,82 (agachado 26,15) em 0,104 s
 pub fn pula(&self,pe:V,d:V,ab:bool)->bool{let(alt,sobe)=if ab{(54.,26.15)}else{(72.,25.82)};let n=if d[0]==0.&&d[1]==0.{1}else{7};let z=|i:u32|{let t=i as f32/n as f32*0.104;(301.993*t-400.*t*t)/27.081*sobe};
  // só os 20 de cima da caixa, um tico mais estreita: assim o chão e a parede encostada não contam. Parede quase em pé só desvia o corpo, como no jogo
  let mut c=[pe[0],pe[1],pe[2]+alt-10.];for i in 0..n{let mut m=[d[0]/n as f32,d[1]/n as f32,z(i+1)-z(i)];for _ in 0..4{match self.varre(c,m,[15.9,15.9,10.],P){None=>{c=add(c,m);break}Some(h)=>{if h.n[2]< -0.1{return false}c=add(add(c,mul(m,h.f)),mul(h.n,0.03));let r=mul(m,1.-h.f);m=sub(r,mul(h.n,dot(r,h.n).min(0.)))}}}}true}
 pub fn inicio(&self,pe:V,pit:f32,yaw:f32,tec:u32,f:f32)->Est{const NAO:Est=Est{p:[0.,0.,-9000.],v:[0.;3],parou:false,b:0,chao:false};if (4..=6).contains(&(tec&15))||tec&15==8{return match self.corrida(pe,yaw,tec){Some((_,b,v))=>{let(o,z)=if tec&15==6||tec&15==8{(89.88,218.79)}else{(64.06-self.desce(b),0.)};self.sai_da_mao([b[0],b[1],b[2]+o],[v[0],v[1],z],pit,yaw,f)}None=>NAO}}let y=(yaw+45.*(tec>>11&7)as f32).to_radians();let tec=tec&15;
  if matches!(tec,2|3|7)&&!self.pula(pe,if tec==3{[2.5*y.cos(),2.5*y.sin(),0.]}else{[0.;3]},tec==7){return NAO}
  let(o,v)=match tec{1=>(46.05-self.desce(pe),[0.;3]),2=>(89.88,[0.,0.,218.79]),3=>(89.88,[30.*y.cos(),30.*y.sin(),218.79]),7=>(72.2,[0.,0.,221.914]),_=>(64.06-self.desce(pe),[0.;3])};
  let q=if tec==3{2.5}else{0.};let ol=[pe[0]+q*y.cos(),pe[1]+q*y.sin(),pe[2]+o];self.sai_da_mao(ol,v,pit,yaw,f)}
 /// granada solta com o olho em `ol` e o jogador a `v`
 pub fn sai_da_mao(&self,ol:V,v:V,pit:f32,yaw:f32,f:f32)->Est{let(p,v)=solta(ol,pit,yaw,f,v);let ol=[ol[0],ol[1],ol[2]+f*12.-12.];let d=sub(p,ol);
  // o jogo encosta a granada na parede se não houver espaço à frente (varre 22 e recua 6)
  let q=mul(d,22./16.);let p=match self.varre(ol,q,[2.;3],G){Some(h)=>sub(add(ol,mul(q,h.f)),mul(d,6./16.)),None=>p};Est{p,v,parou:false,b:0,chao:false}}
 pub fn voa(&self,mut e:Est,tipo:u32,mut pt:impl FnMut(V))->Fim{let k=Par::default();let n=match tipo{0=>900,2=>130,_=>104};let(mut livre,mut nao,mut pulo)=(0u32,0u32,8u32);
  for t in 1..=n{
   // trecho de voo com o caminho vazio: anda sem testar parede, com as mesmas contas de passo()
   if livre==0&&nao==0{let q=pulo;let d=q as f32*DT;let z=e.v[2];let f=e.p[2]+z*d-160.*d*d;let alto=if z>0.{e.p[2]+z*z/640.}else{e.p[2]};let g=3.;let(x,y)=(e.p[0]+e.v[0]*d,e.p[1]+e.v[1]*d);
    if self.vazio([e.p[0].min(x)-g,e.p[1].min(y)-g,e.p[2].min(f)-g],[e.p[0].max(x)+g,e.p[1].max(y)+g,alto.max(f)+g]){livre=q;pulo=(q*2).min(32)}else if q>4{pulo=q/2;nao=0;if pulo<4{pulo=4}}else{nao=4}}
   if livre>0{livre-=1;let nz=e.v[2]-320.*DT;let mv=[e.v[0]*DT,e.v[1]*DT,(e.v[2]+nz)*0.5*DT];e.v[2]=nz;e.p=add(e.p,mv);pt(e.p);if e.p[2]< -4000.{return Fim::default()}continue}
   nao=nao.saturating_sub(1);let b=e.b;let ant=e.p;self.passo(&mut e,&k);pt(e.p);
   if tipo==2&&e.b>b&&e.chao{let _=ant;return Fim{p:e.p,t,b:b,ok:true}}
   if e.parou&&(tipo==0||tipo==2){return Fim{p:e.p,t,b:e.b-1,ok:t>=1}}
   if e.p[2]< -4000.{return Fim::default()}}
  // a molotov que estoura no ar joga o fogo no chão embaixo dela, até 128 unidades: vale o lugar do fogo. Mais alto que isso não pega fogo.
  // Conferido em 567 molotovs paradas de profissionais que estouraram no ar: a altura vai até 124 e corta ali
  if tipo==2{let c=[e.p[0],e.p[1],e.p[2]+10.];return match self.varre(c,[0.,0.,-138.],[1.;3],P){Some(h)=>Fim{p:[c[0],c[1],c[2]-138.*h.f+1.],t:n,b:e.b,ok:true},None=>Fim{p:e.p,t:n,b:e.b,ok:false}}}
  Fim{p:e.p,t:n,b:e.b,ok:tipo!=0}}
}

// ---------- busca
#[derive(Clone,Copy)]pub struct Arr{pub yaw:f32,pub pit:f32,pub tec:u32,pub f:f32}
pub struct Alvo{pub c:Vec<[f32;4]>,pub dz:f32,pub olho:Vec<V>,pub min:f32}
pub const ALC:f32=1400.;
thread_local!{static DESCE:std::cell::Cell<Option<([u32;3],f32)>> =const{std::cell::Cell::new(None)};static CORRE:std::cell::RefCell<std::collections::HashMap<(u32,u32,[u32;3]),Option<(V,V,V)>>> =std::cell::RefCell::new(std::collections::HashMap::new());static GROSSO:std::cell::Cell<bool> =const{std::cell::Cell::new(false)};}
impl Alvo{pub fn tem(&self,p:V)->bool{self.c.iter().any(|c|{let(x,y)=(p[0]-c[0],p[1]-c[1]);x*x+y*y<=c[3]*c[3]&&(p[2]-c[2]).abs()<self.dz})}}
impl Mapa{
 /// quanto a queda ficou longe da área (0 dentro)
 pub fn longe(p:V,al:&Alvo)->f32{al.c.iter().map(|c|(((p[0]-c[0]).powi(2)+(p[1]-c[1]).powi(2)).sqrt()-c[3]).max(0.)+((p[2]-c[2]).abs()-al.dz).max(0.)*1.5).fold(1e9,f32::min)}
 pub fn acerta(&self,pe:V,a:Arr,tipo:u32,al:&Alvo)->(bool,Fim){let f=self.voa(self.inicio(pe,a.pit,a.yaw,a.tec,a.f),tipo,|_|{});(f.ok&&if al.olho.is_empty(){al.tem(f.p)}else{self.cega(f.p,&al.olho,al.min)>=al.min},f)}
 /// parte dos olhos que veem o estouro da bang; desiste cedo quando já não chega ao mínimo
 pub fn cega(&self,p:V,o:&[V],min:f32)->f32{let n=o.len();let erra=((1.-min)*n as f32).floor()as usize;let(mut v,mut x)=(0,0);for e in o{let d=sub(*e,p);if dot(d,d)<ALC*ALC&&self.varre(p,mul(d,0.995),[0.;3],VIS).is_none(){v+=1}else{x+=1;if x>erra{return 0.}}}v as f32/n.max(1)as f32}
 /// corre reto por `n` passos de 1/64 s, no ritmo do CS2; None se bater em parede ou cair
 pub fn corre(&self,pe:V,yaw:f32,n:u32,mx:f32)->Option<(V,V)>{let(sy,cy)=yaw.to_radians().sin_cos();let mut p=pe;let mut s=0f32;for _ in 0..n{s=(s-s.max(80.)*5.2/64.).max(0.);s+=(mx-s).min(5.5*if mx<200.{130.}else{245.}/64.).max(0.);let d=[cy*s/64.,sy*s/64.,0.];let h=[16.,16.,35.5];let mut z=p[2];
   if self.varre([p[0],p[1],z+36.6],d,h,P).is_some(){z+=18.;if self.varre([p[0],p[1],z+36.6],d,h,P).is_some(){return None}}
   let q=[p[0]+d[0],p[1]+d[1],z];match self.varre([q[0],q[1],z+36.6],[0.,0.,-(z-p[2])-19.],h,P){Some(c)if c.n[2]>0.7=>p=[q[0],q[1],z-((z-p[2])+19.)*c.f+1.1],_=>return None}}Some((p,[cy*s,sy*s,0.]))}
 /// onde o pé está ao soltar, onde está quando a granada sai, e a velocidade
 pub fn corrida(&self,pe:V,yaw:f32,tec:u32)->Option<(V,V,V)>{let yaw=if GROSSO.get(){(yaw*2.).round()/2.}else{yaw};let k=(yaw.to_bits(),tec,pe.map(|x|x.to_bits()));if let Some(r)=CORRE.with_borrow(|c|c.get(&k).copied()){return r}
  let(t,n)=(tec&15,tec>>4&127);let yaw=yaw+45.*(tec>>11&7)as f32;let mx=if t==5||t==8{127.4}else{245.};let r=self.corre(pe,yaw,n,mx).and_then(|(a,v)|if t==6||t==8{let d=mul(v,7./64.);if self.varre([a[0],a[1],a[2]+36.6+20.],d,[16.,16.,35.5],P).is_some()||!self.pula(a,d,false){None}else{Some((a,add(a,d),v))}}else{self.corre(pe,yaw,n+7,mx).map(|(b,v)|(a,b,v))});
  CORRE.with_borrow_mut(|c|{if c.len()>40000{c.clear()}c.insert(k,r);});r}
 /// folga da mira: testa a vizinhança e fica com o centro do maior círculo de acertos (em graus)
 pub fn refina(&self,pe:V,a:Arr,tipo:u32,al:&Alvo)->Option<(Arr,f32,Fim)>{const N:i32=6;const W:usize=(2*N+1)as usize;
  let grade=|a:Arr,p:f32|->Option<(Arr,f32)>{let cy=1./a.pit.to_radians().cos().max(0.2);let at=|i:i32,j:i32|Arr{yaw:a.yaw+i as f32*p*cy,pit:(a.pit+j as f32*p).clamp(-89.,89.),..a};let mut g=[false;W*W];
   for j in -N..=N{for i in -N..=N{g[((j+N)as usize)*W+(i+N)as usize]=self.acerta(pe,at(i,j),tipo,al).0}}
   let ruim:Vec<(i32,i32)>=(0..W*W).filter(|&q|!g[q]).map(|q|((q%W)as i32-N,(q/W)as i32-N)).collect();let mut b=(0f32,1e9f32,0,0);
   for j in -N..=N{for i in -N..=N{if !g[((j+N)as usize)*W+(i+N)as usize]{continue}let borda=(N+1-i.abs().max(j.abs()))as f32;let d=ruim.iter().map(|r|(((r.0-i).pow(2)+(r.1-j).pow(2))as f32).sqrt()).fold(borda,f32::min);let c=((i*i+j*j)as f32).sqrt();if d>b.0+0.01||(d>b.0-0.01&&c<b.1){b=(d,c,i,j)}}}
   if b.0<=0.{None}else{Some((at(b.2,b.3),(b.0-0.5)*p))}};
  let(mut q,mut g)=grade(a,0.3)?;if g<0.5{if let Some((q2,g2))=grade(q,0.12){q=q2;g=g2}}
  let q=Arr{yaw:(q.yaw*100.).round()/100.,pit:(q.pit*100.).round()/100.,..q};let(k,f)=self.acerta(pe,q,tipo,al);if k{Some((q,g,f))}else{None}}
 /// distância em graus até o detalhe mais próximo da mira (quina, borda, céu); 9 se não achar em 4 graus
 pub fn marco(&self,ol:V,yaw:f32,pit:f32)->(f32,bool){let r=|y:f32,p:f32|{let(a,b)=(p.to_radians(),y.to_radians());let d=[a.cos()*b.cos(),a.cos()*b.sin(),-a.sin()];self.varre(ol,mul(d,9000.),[0.;3],VIS).map(|h|(h.f*9000.,h.n))};
  let c=r(yaw,pit);let cy=1./pit.to_radians().cos().max(0.2);let muda=|a:&Option<(f32,V)>,b:&Option<(f32,V)>|match(a,b){(None,None)=>false,(Some(x),Some(y))=>dot(x.1,y.1)<0.9||(x.0-y.0).abs()>x.0.min(y.0)*0.12+16.,_=>true};
  let mut m=9f32;for k in 0..16{let t=k as f32*std::f32::consts::PI/8.;let mut ant=c;for i in 1..=16{let g=i as f32*0.25;let q=r(yaw+t.cos()*g*cy,pit+t.sin()*g);if muda(&ant,&q){m=m.min(g);break}ant=q}}(m,c.is_none())}
 /// encosta no canto ou na parede mais perto; 0 nada, 1 parede, 2 canto
 pub fn encosta(&self,p:V)->(V,u32){let ds:[V;4]=[[1.,0.,0.],[-1.,0.,0.],[0.,1.,0.],[0.,-1.,0.]];let base=|p:V|[p[0],p[1],p[2]+36.+1.];let h=[16.,16.,35.];let vai=|p:V,d:V,q:f32|self.varre(base(p),mul(d,q),h,P).filter(|h|h.n[2].abs()<0.3).map(|h|(add(p,mul(d,(q*h.f-0.03).max(0.))),h.n));
  let chao=|p:V|self.varre([p[0],p[1],p[2]+45.],[0.,0.,-80.],[16.,16.,27.],P).filter(|h|h.n[2]>0.7).map(|h|[p[0],p[1],p[2]+18.-80.*h.f+0.03]);
  let mut b:Option<(f32,V,u32)>=None;let mut poe=|q:V,k:u32,s:f32|if let Some(c)=chao(q){if (c[2]-p[2]).abs()<20.{let s=s;if b.map_or(true,|z|s<z.0){b=Some((s,c,k))}}};
  for d in ds{if let Some((q,n))=vai(p,d,72.){let s=(q[0]-p[0]).hypot(q[1]-p[1]);poe(q,1,s+40.);let lado:[V;2]=[[-n[1],n[0],0.],[n[1],-n[0],0.]];for l in lado{let l=norm(l);if let Some((r,n2))=vai(sub(q,mul(d,0.1)),l,72.){if dot(n2,n).abs()<0.8{poe(r,2,(r[0]-p[0]).hypot(r[1]-p[1]))}}}}}
  match b{Some((_,q,k))=>(q,k),None=>(p,0)}}
}
/// pacote compacto da web
pub fn abre(b:&[u8])->(Vec<Tri>,Vec<[f32;3]>,Vec<u8>){let u=|i:usize|u32::from_le_bytes(b[i*4..i*4+4].try_into().unwrap())as usize;assert_eq!(u(0),0x33474443);let(nt,nv,lv,li,nc)=(u(1),u(2),u(3),u(4),u(5));let mut p=28;
 fn vz(b:&[u8],p:&mut usize)->i64{let(mut r,mut s)=(0u64,0);loop{let c=b[*p];*p+=1;r|=((c&127)as u64)<<s;s+=7;if c<128{break}}((r>>1)as i64)^-((r&1)as i64)}
 let mut vs:Vec<V>=Vec::with_capacity(nv);let mut l=[0i64;3];for _ in 0..nv{for k in 0..3{l[k]+=vz(b,&mut p)}vs.push(l.map(|x|x as f32/32.))}p=28+lv;let mut n=0i64;let mut idx=Vec::with_capacity(nt*3);for _ in 0..nt*3{let d=vz(b,&mut p);if d==0{idx.push(n as u32);n+=1}else{idx.push((n-d)as u32)}}p=28+lv+li;
 let t=(0..nt).map(|i|{let v=[0,1,2].map(|k|vs[idx[i*3+k]as usize]);Tri{v,n:norm(cross(sub(v[1],v[0]),sub(v[2],v[0]))),a:b[p+i]}}).collect();p+=nt;let(mut c,mut e)=(Vec::with_capacity(nc),Vec::with_capacity(nc));let(mut i,mut j,mut z)=(0i64,0i64,0i64);for _ in 0..nc{let di=vz(b,&mut p);if di!=0{j=0}i+=di;j+=vz(b,&mut p);z+=vz(b,&mut p);c.push([i as f32*16.,j as f32*16.,z as f32/2.]);e.push(b[p]);p+=1}(t,c,e)}

// ---------- interface para o navegador
static mut MAPA:Option<Mapa>=None;static mut CEL:Vec<[f32;3]>=Vec::new();static mut ALVO:Alvo=Alvo{c:Vec::new(),dz:80.,olho:Vec::new(),min:0.};static mut SAI:Vec<f32>=Vec::new();static mut VER:Vec<f32>=Vec::new();
#[allow(static_mut_refs)]mod web{use super::*;
 #[no_mangle]pub extern "C" fn pede(n:usize)->*mut u8{let mut v=vec![0u8;n];let p=v.as_mut_ptr();std::mem::forget(v);p}
 #[no_mangle]pub unsafe extern "C" fn carrega(p:*mut u8,n:usize)->u32{let b=Vec::from_raw_parts(p,n,n);let(t,c,_)=abre(&b);drop(b);let q=t.len();MAPA=Some(Mapa::novo(t));CEL=c;q as u32}
 unsafe fn m()->&'static Mapa{MAPA.as_ref().unwrap()}
 #[no_mangle]pub unsafe extern "C" fn sai()->*const f32{SAI.as_ptr()}
 #[no_mangle]pub unsafe extern "C" fn celulas()->u32{SAI.clear();for c in &CEL{SAI.extend(c)}CEL.len()as u32}
 /// triângulos visíveis para desenhar: 9 posições + 3 normal + camada
 #[no_mangle]pub unsafe extern "C" fn malha()->u32{VER.clear();for t in &m().t{if VIS>>t.a&1==1{for v in t.v{VER.extend(v)}}}(VER.len()/9)as u32}
 #[no_mangle]pub unsafe extern "C" fn malha_p()->*const f32{VER.as_ptr()}
 #[no_mangle]pub unsafe extern "C" fn solta_malha(){VER=Vec::new()}
 #[no_mangle]pub unsafe extern "C" fn alvo(p:*const f32,n:usize,dz:f32){ALVO.c=(0..n).map(|i|{let g=|k|*p.add(i*4+k);[g(0),g(1),g(2),g(3)]}).collect();ALVO.dz=dz;ALVO.olho.clear()}
 #[no_mangle]pub unsafe extern "C" fn cegar(p:*const f32,n:usize,min:f32){ALVO.olho=(0..n).map(|i|[*p.add(i*3),*p.add(i*3+1),*p.add(i*3+2)]).collect();ALVO.min=min}
 #[no_mangle]pub unsafe extern "C" fn cegos(x:f32,y:f32,z:f32)->f32{m().cega([x,y,z],&ALVO.olho,0.)}
 /// pé ao soltar xyz, pé quando a granada sai xyz, velocidade xyz
 #[no_mangle]pub unsafe extern "C" fn corrida(x:f32,y:f32,z:f32,yaw:f32,tec:u32)->u32{SAI.clear();match m().corrida([x,y,z],yaw,tec){Some((a,b,v))=>{SAI.extend(a);SAI.extend(b);SAI.extend(v);1}None=>0}}
 #[no_mangle]pub unsafe extern "C" fn varrer(x:f32,y:f32,z:f32,a:f32,b:f32,c:f32,hx:f32,hz:f32,masc:u32)->u32{SAI.clear();match m().varre([x,y,z],[a,b,c],[hx,hx,hz],masc){Some(h)=>{SAI.extend([h.f,h.n[0],h.n[1],h.n[2],h.a as f32]);1}None=>0}}
 #[no_mangle]pub unsafe extern "C" fn encosta(x:f32,y:f32,z:f32)->u32{let(p,k)=m().encosta([x,y,z]);SAI.clear();SAI.extend(p);k}
 /// varre uma fatia de direções; cada acerto: yaw, pitch, técnica, força, queda xyz, tempo, quiques
 #[no_mangle]pub unsafe extern "C" fn busca(x:f32,y:f32,z:f32,tipo:u32,tec:u32,f:f32,y0:f32,y1:f32,passo:f32)->u32{GROSSO.set(true);SAI.clear();let cega= !ALVO.olho.is_empty();let gr=if cega{passo}else{passo*2.};let mut testa=|yaw:f32,pit:f32|->f32{let(k,q)=m().acerta([x,y,z],Arr{yaw,pit,tec,f},tipo,&ALVO);if k{SAI.extend([yaw,pit,tec as f32,f,q.p[0],q.p[1],q.p[2],q.t as f32/64.,q.b as f32]);0.}else if q.t>0{Mapa::longe(q.p,&ALVO)}else{1e9}};
  // passada larga; perto da área, testa também os vizinhos
  let mut pit=-88f32;while pit<=50.{let cy=1./pit.to_radians().cos().max(0.15);let mut yaw=y0;while yaw<y1{let d=testa(yaw,pit);if !cega&&d<260.{let e=passo;for(a,b)in[(1.,0.),(0.,1.),(1.,1.)]{testa(yaw+a*e*cy,pit+b*e);}}yaw+=gr*cy}pit+=gr}
  GROSSO.set(false);(SAI.len()/9)as u32}
 #[no_mangle]pub unsafe extern "C" fn refina(x:f32,y:f32,z:f32,tipo:u32,yaw:f32,pit:f32,tec:u32,f:f32)->u32{SAI.clear();match m().refina([x,y,z],Arr{yaw,pit,tec,f},tipo,&ALVO){Some((a,g,q))=>{let o=if tec&15==1||tec&15==7{46.05}else{64.06}-m().desce([x,y,z]);let(mr,ceu)=m().marco([x,y,z+o],a.yaw,a.pit);SAI.extend([a.yaw,a.pit,tec as f32,f,q.p[0],q.p[1],q.p[2],q.t as f32/64.,q.b as f32,g,mr,ceu as u32 as f32]);1}None=>0}}
 #[no_mangle]pub unsafe extern "C" fn caminho(x:f32,y:f32,z:f32,tipo:u32,yaw:f32,pit:f32,tec:u32,f:f32)->u32{SAI.clear();let e=m().inicio([x,y,z],pit,yaw,tec,f);SAI.extend(e.p);let _=m().voa(e,tipo,|p|SAI.extend(p));(SAI.len()/3)as u32}
 /// arremesso na mão: olho xyz, velocidade do jogador, mira e força
 #[no_mangle]pub unsafe extern "C" fn pula(x:f32,y:f32,z:f32,a:f32,b:f32,ab:u32)->u32{m().pula([x,y,z],[a,b,0.],ab>0)as u32}
 #[no_mangle]pub unsafe extern "C" fn desce(x:f32,y:f32,z:f32)->f32{m().desce([x,y,z])}
#[no_mangle]pub unsafe extern "C" fn arremessa(x:f32,y:f32,z:f32,a:f32,b:f32,c:f32,tipo:u32,yaw:f32,pit:f32,f:f32)->u32{SAI.clear();let e=m().sai_da_mao([x,y,z],[a,b,c],pit,yaw,f);SAI.extend(e.p);let _=m().voa(e,tipo,|p|SAI.extend(p));(SAI.len()/3)as u32}
 /// fumaça de uma smoke que estourou em xyz: 32768 cubos; -2 parede, -1 livre sem fumaça, 0..1 ordem de chegada
 #[no_mangle]pub unsafe extern "C" fn fumaca(x:f32,y:f32,z:f32)->u32{let g=m().paredes([x,y,z]);let d=enche(&g,&Fumo::default());let mx=d.iter().filter(|v|v.is_finite()).fold(1f32,|a,b|a.max(*b));SAI.clear();let mut n=0;for i in 0..d.len(){SAI.push(if g[i]{-2.}else if d[i].is_finite(){n+=1;d[i]/mx}else{-1.})}n}
}
// ---------- fumaça: cubos de 20 unidades numa grade de 32 por lado
impl Mapa{
 /// alguma parede dentro da caixa parada?
 pub fn toca(&self,c:V,h:V,masc:u32)->bool{let mut pil=[0u32;64];let mut s=1;while s>0{s-=1;let n=&self.no[pil[s]as usize];if (0..3).any(|k|n.mn[k]>c[k]+h[k]||n.mx[k]<c[k]-h[k]){continue}
  if n.q>0{for i in n.e..n.e+n.q{let t=&self.t[i as usize];if masc>>t.a&1==1&&cruza(t,c,h){return true}}}else{pil[s]=n.e;pil[s+1]=n.e+1;s+=2}}false}
}
fn cruza(t:&Tri,c:V,h:V)->bool{let v=[sub(t.v[0],c),sub(t.v[1],c),sub(t.v[2],c)];let sep=|l:V|{let(a,b,d)=(dot(l,v[0]),dot(l,v[1]),dot(l,v[2]));let r=h[0]*l[0].abs()+h[1]*l[1].abs()+h[2]*l[2].abs();a.min(b).min(d)>r||a.max(b).max(d)< -r};
 if sep([1.,0.,0.])||sep([0.,1.,0.])||sep([0.,0.,1.])||sep(t.n){return false}for i in 0..3{let e=sub(v[(i+1)%3],v[i]);for l in[[0.,-e[2],e[1]],[e[2],0.,-e[0]],[-e[1],e[0],0.]]{if sep(l){return false}}}true}
pub const GF:usize=32;pub const FM:u32=G|1<<8;
#[inline(always)]pub fn ix(x:usize,y:usize,z:usize)->usize{(z*GF+y)*GF+x}
#[derive(Clone,Copy)]pub struct Fumo{pub vol:f32,pub sobe:f32,pub vazio:f32,pub desce:f32,pub diag:f32,pub h0:i32,pub teto:f32,pub raio:f32,pub chao:i32,pub paira:i32}
impl Default for Fumo{fn default()->Fumo{Fumo{vol:900.,sobe:1.2,vazio:1.7,desce:0.5,diag:1.2,h0:0,teto:7.,raio:9.,chao:9,paira:5}}}
impl Mapa{
 /// parede em cada cubo da grade (a grade nasce no ponto do estouro, que é o canto do cubo 16)
 pub fn paredes(&self,p:V)->Vec<bool>{let mut g=vec![false;GF*GF*GF];for z in 0..GF{for y in 0..GF{for x in 0..GF{g[ix(x,y,z)]=self.toca([p[0]+(x as f32-15.5)*20.,p[1]+(y as f32-15.5)*20.,p[2]+(z as f32-15.5)*20.],[10.;3],FM)}}}g}
}
/// medido em 1.447 smokes de 11 demos (os 44 pontos de onde o CS2 solta a fumaça vêm gravados nelas): a nuvem abre num quadrado baixo, e só
/// desce por uma beirada quando há chão a até uns 9 cubos (180 unidades). Sem chão por perto ela paira: para uns 5 cubos abaixo do estouro
/// enche a partir do centro pelo caminho livre mais curto, até o volume; devolve a ordem de chegada (distância) de cada cubo, ou inf
pub fn enche(g:&[bool],k:&Fumo)->Vec<f32>{use std::collections::BinaryHeap;use std::cmp::Reverse;let mut d=vec![f32::INFINITY;GF*GF*GF];let mut feito=vec![false;GF*GF*GF];let mut q=BinaryHeap::new();
 // começa no cubo livre mais perto do ponto do estouro
 let mut c:Vec<(i32,usize)>=vec![];for z in 12..22usize{for y in 12..20usize{for x in 12..20usize{if !g[ix(x,y,z)]{let e=((2*x as i32-31).pow(2)+(2*y as i32-31).pow(2))+4*(z as i32-16-k.h0).pow(2);c.push((e,ix(x,y,z)))}}}}c.sort();let m=match c.first(){Some(x)=>x.0,None=>return d};
 for(e,i)in c{if e<=m+4{d[i]=0.;q.push((Reverse(0u32),i))}}
 // colunas sem chão ao alcance
 let mut oco=[false;GF*GF];for i in 0..GF*GF{let mut z=16;while z>0&&!g[(z-1)*GF*GF+i]{z-=1}oco[i]=16-z as i32>k.chao}
 let mut n=0.;while let Some((_,i))=q.pop(){if feito[i]{continue}feito[i]=true;n+=1.;if n>k.vol{d[i]=f32::INFINITY;break}let(x,y,z)=((i%GF)as i32,(i/GF%GF)as i32,(i/GF/GF)as i32);
  for dz in -1..=1i32{for dy in -1..=1i32{for dx in -1..=1i32{let s=dx.abs()+dy.abs()+dz.abs();if s==0{continue}let(a,b,c)=(x+dx,y+dy,z+dz);if a<0||b<0||c<0||a>31||b>31||c>31{continue}let j=ix(a as usize,b as usize,c as usize);if g[j]||feito[j]{continue}
   // não passa em diagonal por entre duas paredes
   if s>1{let f=|u:i32,v:i32,w:i32|!g[ix(u as usize,v as usize,w as usize)];if !((dx==0||f(a,y,z))&&(dy==0||f(x,b,z))&&(dz==0||f(x,y,c))){continue}}
   let o=oco[b as usize*GF+a as usize];if o&&16-c>k.paira{continue}let vz=if dz>0{if o{k.vazio}else{k.sobe}}else if dz<0{k.desce}else{0.};let h=if dx!=0&&dy!=0{k.diag}else{(dx.abs()+dy.abs())as f32};let w=(h*h+vz*vz).sqrt();let e=d[i]+w;if e<d[j]{if (a as f32-15.5).abs().max((b as f32-15.5).abs())>k.raio||c as f32-16.>k.teto{continue}d[j]=e;q.push((Reverse((e*1024.)as u32),j))}}}}}
 for i in 0..d.len(){if !feito[i]||n>k.vol&&d[i].is_infinite(){d[i]=f32::INFINITY}}d}
