// trabalhador: guarda o mapa e testa fatias de arremessos
let W,ac;self.onmessage=async e=>{const m=e.data;try{
 if(m.c==='abre'){if(m.foto){W=(await WebAssembly.instantiate(m.wasm)).instance.exports;const f=m.foto.byteLength-W.memory.buffer.byteLength;if(f>0)W.memory.grow(f/65536);new Uint8Array(W.memory.buffer).set(new Uint8Array(m.foto));postMessage({c:'pronto'});return}W=(await WebAssembly.instantiate(m.wasm)).instance.exports;const n=m.dados.byteLength,p=W.pede(n);new Uint8Array(W.memory.buffer,p,n).set(new Uint8Array(m.dados));W.carrega(p,n);const q=W.memory.buffer.slice(0);postMessage({c:'pronto',foto:q},[q]);return}
 if(m.c==='alvo'){const p=W.pede(m.a.length*4);new Float32Array(W.memory.buffer,p,m.a.length).set(m.a);W.alvo(p,m.a.length/4,m.dz);return}
 const n=m.c==='busca'?W.busca(...m.a):W.refina(...m.a),k=m.c==='busca'?9:12;postMessage({c:'fim',id:m.id,r:new Float32Array(W.memory.buffer,W.sai(),n*k).slice()})
}catch(x){postMessage({c:'erro',id:m.id,e:String(x)})}};
