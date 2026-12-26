// trabalhador: guarda o mapa e testa fatias de arremessos
const cobre=(c,p,T)=>{let n=0,t=0;for(let i=0;i<T.length;i+=3){const x=Math.floor((T[i]-p[0])/20)+16,y=Math.floor((T[i+1]-p[1])/20)+16,z=Math.floor((T[i+2]-p[2])/20)+16;if(x<0||y<0||z<0||x>31||y>31||z>31){t++;continue}const j=(z*32+y)*32+x;let v=c[j];if(v===-2)for(const d of[x<31?1:0,x?-1:0,y<31?32:0,y?-32:0])v=Math.max(v,c[j+d]);if(v===-2)continue;t++;if(v>=0)n++}return t?n/t:0};
let W,ac;self.onmessage=async e=>{const m=e.data;try{
 if(m.c==='abre'){if(m.foto){W=(await WebAssembly.instantiate(m.wasm)).instance.exports;const f=m.foto.byteLength-W.memory.buffer.byteLength;if(f>0)W.memory.grow(f/65536);new Uint8Array(W.memory.buffer).set(new Uint8Array(m.foto));postMessage({c:'pronto'});return}W=(await WebAssembly.instantiate(m.wasm)).instance.exports;const n=m.dados.byteLength,p=W.pede(n);new Uint8Array(W.memory.buffer,p,n).set(new Uint8Array(m.dados));W.carrega(p,n);const q=W.memory.buffer.slice(0);postMessage({c:'pronto',foto:q},[q]);return}
 if(m.c==='alvo'){const p=W.pede(m.a.length*4);new Float32Array(W.memory.buffer,p,m.a.length).set(m.a);W.alvo(p,m.a.length/4,m.dz);return}
 if(m.c==='cegar'){const p=W.pede(m.a.length*4);new Float32Array(W.memory.buffer,p,m.a.length).set(m.a);W.cegar(p,m.a.length/3,m.min);return}
 if(m.c==='cobre'){const r=new Float32Array(m.L.length);m.L.forEach((p,i)=>{W.fumaca(...p);r[i]=cobre(new Float32Array(W.memory.buffer,W.sai(),32768),p,m.T)});postMessage({c:'fim',r});return}
 const n=m.c==='busca'?W.busca(...m.a):W.refina(...m.a),k=m.c==='busca'?9:12;postMessage({c:'fim',id:m.id,r:new Float32Array(W.memory.buffer,W.sai(),n*k).slice()})
}catch(x){postMessage({c:'erro',id:m.id,e:String(x)})}};
