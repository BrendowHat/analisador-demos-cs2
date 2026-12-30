# acerta os pacotes da molotov: o osso do pano (molotov_rag_jiggle) é de física e não vem gravado nas animações, então ele segue a garrafa; e a garrafa vira vidro
# uso: python3 molotov.py <armas/molotov.bin> <gestos/molotov.bin>  (trocar o ?v= em corpos3d.js)
import gzip,json,struct,sys
J=['molotov','molotov_rag_jiggle','lighter','lighter_hinge','lighter_lever']
for f in sys.argv[1:]:
    b=bytearray(gzip.decompress(open(f,'rb').read()));n=struct.unpack_from('<I',b)[0];H=json.loads(b[4:4+n]);d=b[4+n:];assert H.get('juntas',J)==J
    for g in('v','w'):
        for c in H.get(g,{}).values():
            for k,w in(('q',4),('p',3)):o=c['a'][k][0];t=c['n']*w*2;d[o+t:o+2*t]=d[o:o+t]
    for L in H.get('malha',{}).get('niv',[]):
        for m in L:
            if m[0]=='lente':m[0]='vidro'
    h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-(4+len(h))%4);open(f,'wb').write(gzip.compress(struct.pack('<I',len(h))+h+d,9,mtime=0));print(f,len(d))
