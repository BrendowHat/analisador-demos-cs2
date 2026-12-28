import sys,struct,json,gzip,collections,os,re
sys.path.insert(0,'/root/arm');import pak
def parte(f):
    b=open(f,'rb').read()
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    n=struct.unpack('<I',b[4:8])[0];return json.loads(b[8:8+n])
MAPAS=['de_ancient','de_anubis','de_cache','de_dust2','de_inferno','de_mirage','de_nuke','de_overpass','de_train','de_vertigo']
VM=collections.defaultdict(list)
for f in pak.F:
    if f.endswith('.vmat_c'):VM[f.rsplit('/',1)[-1][:-7]].append(f)
mats=lambda m:parte(f'/tmp/mapas/{m}.vis')['mat']
