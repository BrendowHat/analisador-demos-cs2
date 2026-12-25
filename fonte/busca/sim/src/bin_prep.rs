use sim::*;use std::io::Write;
// mapa.bin + nascimentos -> pacote compacto: vértices e triângulos na ordem da árvore + células onde dá para pisar
fn vz(o:&mut Vec<u8>,x:i64){let mut u=((x<<1)^(x>>63))as u64;loop{let b=(u&127)as u8;u>>=7;if u==0{o.push(b);break}o.push(b|128)}}
fn main(){let a:Vec<String>=std::env::args().collect();let t:Vec<Tri>=le(&std::fs::read(&a[1]).unwrap()).into_iter().filter(|t|t.a!=6&&t.a!=7).collect();let nt=t.len();let m=Mapa::novo(t);
 let ini:Vec<V>=std::fs::read_to_string(&a[2]).unwrap().lines().map(|l|{let v:Vec<f32>=l.split(' ').map(|x|x.parse().unwrap()).collect();[v[0],v[1],v[2]]}).collect();
 let c=m.pisa(&ini);let(mut mn,mut mx)=([1e9f32;3],[-1e9f32;3]);for x in &c{for(k,v)in[x.0 as f32*16.,x.1 as f32*16.,x.2].into_iter().enumerate(){mn[k]=mn[k].min(v);mx[k]=mx[k].max(v)}}
 // fora do alcance de qualquer granada não serve para nada
 let perto=|t:&Tri|{(0..2).all(|k|t.v.iter().any(|v|v[k]>mn[k]-1900.)&&t.v.iter().any(|v|v[k]<mx[k]+1900.))};
 let ts:Vec<&Tri>=m.t.iter().filter(|t|perto(t)).collect();
 let mut o=vec![];let mut map=std::collections::HashMap::new();let(mut vs,mut is,mut at)=(vec![],vec![],vec![]);let mut ul=[0i64;3];let mut n=0i64;
 for t in &ts{at.push(t.a);for v in t.v{let q=v.map(|x|(x as f64*32.).round()as i64);match map.get(&q){Some(&i)=>vz(&mut is,n-i as i64),None=>{map.insert(q,n);n+=1;vz(&mut is,0);for k in 0..3{vz(&mut vs,q[k]-ul[k])}ul=q}}}}
 let mut cs=vec![];let(mut li,mut lj,mut lz)=(0i64,0i64,0i64);for x in &c{let(i,j,z)=(x.0 as i64,x.1 as i64,(x.2*2.).round()as i64);vz(&mut cs,i-li);if i!=li{lj=0}vz(&mut cs,j-lj);vz(&mut cs,z-lz);cs.push(x.3 as u8);li=i;lj=j;lz=z}
 for x in[0x33474443u32,ts.len()as u32,n as u32,vs.len()as u32,is.len()as u32,c.len()as u32,cs.len()as u32]{o.extend(x.to_le_bytes())}o.extend(&vs);o.extend(&is);o.extend(&at);o.extend(&cs);std::fs::File::create(&a[3]).unwrap().write_all(&o).unwrap();
 println!("{} tri {}->{} vert {} celulas {} em pe {} z {}..{} bytes {}",a[1],nt,ts.len(),n,c.len(),c.iter().filter(|x|x.3).count(),mn[2],mx[2],o.len())}
