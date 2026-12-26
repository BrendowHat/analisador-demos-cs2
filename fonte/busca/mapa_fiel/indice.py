# pak01_dir.vpk reduzido: só o que está em paks presentes e sem normais/AO/rugosidade
import vpk,struct,os,re,collections
U='/mnt/user-data/uploads/csgo/';O='/root/jogo/csgo/';D=vpk.open(U+'pak01_dir.vpk')
ok={int(f[6:9]) for f in os.listdir(U) if re.fullmatch(r'pak01_\d{3}\.vpk',f)}
for i in ok:
    q=O+f'pak01_{i:03d}.vpk'
    if not os.path.lexists(q):os.symlink(U+f'pak01_{i:03d}.vpk',q)
for n in('gameinfo.gi','bin','maps'):
    if not os.path.lexists(O+n):os.symlink(U+n,O+n)
T=collections.defaultdict(lambda:collections.defaultdict(list));nd=0;dat=b''
for f in D:
    if not f.endswith(('vmat_c','vtex_c','vmdl_c','vmesh_c')):continue
    if f.endswith('vtex_c') and re.search(r'normal|_ao_|_ao\.|rough|_nrm|ambientocc|particle|panorama',f):continue
    m=D.get_file_meta(f);a=m['archive_index']
    if a!=0x7fff and a not in ok:continue
    d,b=os.path.split(f);n,e=b.rsplit('.',1);pre=m['preload'];off,le=m['archive_offset'],m['file_length']
    if a==0x7fff:x=D[f].read();pre=b'';off=len(dat);le=len(x);dat+=x
    T[e][d or ' '].append((n,m['crc32'],pre,a,off,le));nd+=1
z=lambda s:s.encode()+b'\0';t=b''.join(z(e)+b''.join(z(d)+b''.join(z(n)+struct.pack('<IHHIIH',c,len(p),a,o,l,0xffff)+p for n,c,p,a,o,l in L)+b'\0' for d,L in X.items())+b'\0' for e,X in T.items())+b'\0'
open(O+'pak01_dir.vpk','wb').write(struct.pack('<III',0x55aa1234,1,len(t))+t+dat);print('paks',len(ok),'arquivos',nd)
