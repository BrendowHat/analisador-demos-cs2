self.onmessage=async e=>{const{f,wasm,mapas}=e.data;try{
 const ab=await new Response(new Blob([wasm]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();await wasm_bindgen({module_or_path:ab});
 postMessage({p:10,s:'Carregando o arquivo'});let b=/\.gz$/i.test(f.name)?await new Response(f.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():await f.arrayBuffer();
 const D=new wasm_bindgen.Demo(new Uint8Array(b));b=null;const d=analisar(D,(p,s)=>postMessage({p,s}),mapas);postMessage({d})}catch(x){postMessage({erro:String(x&&x.message||x)})}};
