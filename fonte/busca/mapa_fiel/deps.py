import vpk,re,sys,collections
U='/mnt/user-data/uploads/csgo/';D=vpk.open(U+'pak01_dir.vpk');DN=set(D)
import struct
def refs(b):
    # blocos do recurso: RERL e texto com caminhos
    return set(x.decode().lower().strip() for x in re.findall(rb'[A-Za-z0-9_\-/\. ]+\.(?:vmat|vmdl|vtex|vmesh)(?=\0|"|\W)',b))
def arq(f):
    m=D.get_file_meta(f);return m
print(D.get_file_meta(next(iter(D))))
mp=sys.argv[1];p=vpk.open(U+f'maps/{mp}.vpk');need=set()
for f in p:
    if f.endswith(('vmdl_c','vwnod_c','vwrld_c','vents_c')) and 'physics' not in f:
        need|=refs(p[f].read())
print(len(need),collections.Counter(x.rsplit('.')[-1] for x in need));dp=[x+'_c' for x in need if x+'_c' in DN];print('no pak',len(dp),'faltam',[x for x in need if x+'_c' not in DN and x+'_c' not in set(p)][:8])
A=collections.Counter()
for f in dp:
    m=arq(f);A[m['archive_index']]+=m['file_length'] if 'file_length' in m else 0
print(len(A),A.most_common(80))
