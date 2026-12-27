import re,json,gzip,struct
S='/root/v18site/busca/'
for m in 'dust2 mirage ancient anubis nuke overpass train vertigo cache inferno'.split():
    E=open(f'/root/g3d/m/de_{m}.ents').read();s=[x for x in re.split(r'\n\t*values = ',E)[1:] if 'classname = "light_environment"' in x][0]
    v=lambda k:re.search(r'\n\s*'+k+r' = "?\[?([^"\]\n]*)',s)[1];h3=lambda k:[float(x) for x in v(k).split(',')]
    p=S+f'de_{m}.luz';b=gzip.decompress(open(p,'rb').read());n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);h['sol']=dict(ang=h3('angles')[:2],cor=h3('color'),f=float(v('brightness'))*float(v('brightnessscale')));j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(p,'wb').write(gzip.compress(b[:4]+struct.pack('<I',len(j))+j+b[8+n:],9,mtime=0));print(m,h['sol'],h['e'])
