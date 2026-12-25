use sim::*;use std::io::{Read,Write};
// lê casos: n, cada um p(3) v(3) ticks; grava posições por tique
fn main(){let a:Vec<String>=std::env::args().collect();let m=Mapa::novo(le(&std::fs::read(&a[1]).unwrap()));let mut k=Par::default();for x in &a[2..]{let(n,v)=x.split_once('=').unwrap();let v:f32=v.parse().unwrap();match n{"h"=>k.h=v,"el"=>k.el=v,"masc"=>k.masc=v as u32,"eps"=>k.eps=v,"lim"=>k.lim=v,_=>panic!()}}
 let mut b=vec![];std::io::stdin().read_to_end(&mut b).unwrap();let mut o=vec![];let t0=std::time::Instant::now();let mut tk=0;
 for c in b.chunks_exact(28){let g=|i:usize|f32::from_le_bytes(c[i*4..i*4+4].try_into().unwrap());let mut e=Est{p:[g(0),g(1),g(2)],v:[g(3),g(4),g(5)],parou:false,b:0,chao:false};for _ in 0..g(6)as usize{m.passo(&mut e,&k);tk+=1;for x in e.p{o.extend(x.to_le_bytes())}for x in e.v{o.extend(x.to_le_bytes())}o.extend((e.b as f32).to_le_bytes())}}
 eprintln!("{} tiques em {:?}",tk,t0.elapsed());std::io::stdout().write_all(&o).unwrap()}
