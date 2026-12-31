# peças do mapa que a malha publicada (.vis) não tem -> lista para o cenario.py montar busca/<mapa>.pec
# uso: python3 pecas.py <mapa> <gltf do worldnodes, com materiais> <log da extração> <.vis publicado> <saída.json>
# o material que não carregou só aparece no log; por isso a extração precisa dos .vpk com todas as texturas
import sys,json,struct,gzip,re,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import abre
M,GL,LG,VIS,SAI=sys.argv[1:6]
b=open(VIS,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;N={(t['n'] or '?').lower() for t in json.loads(b[8:8+struct.unpack('<I',b[4:8])[0]])['mat']}
J,acc=abre(GL);t=open(LG,errors='ignore').read();ru=set(re.findall(r'^Failed to load "([^"]+)\.vmat_c"',t,re.M));fl=collections.deque(x for x in re.findall(r'^--- Loading material: (.+)\.vmat',t[t.index('--- Creating mesh'):],re.M) if x in ru);L=[];C=collections.Counter()
for i,m in enumerate(J['meshes']):
    for k,p in enumerate(m['primitives']):
        v=J['materials'][p['material']]['name'] if 'material' in p else fl.popleft();x=v.rsplit('/',1)[-1].lower()
        if 'materials/tools/' in v or x.startswith('tools'):continue
        # material novo, ou modelo de fora do mapa (as malhas do próprio mapa começam com n0_)
        if x not in N or not m['name'].startswith('n0_'):L.append([i,k,v]);C[v]+=J['accessors'][p['indices']]['count']//3
json.dump(L,open(SAI,'w'));print(M,len(L),'peças',dict(C.most_common(6)))
