import vpk,re,collections,json,os,sys
exec(open('deps.py').read().split("print(D.get")[0])
def le(f):
    m=D.get_file_meta(f);a=m['archive_index']
    q=U+f'pak01_{a:03d}.vpk'
    if a==0x7fff:return D[f].read()
    if not os.path.exists(q):return None
    h=open(q,'rb');h.seek(m['archive_offset']);return m['preload']+h.read(m['file_length'])
def vmats(mp):
    p=vpk.open(U+f'maps/{mp}.vpk');need=set()
    for f in p:
        if f.endswith(('vmdl_c','vents_c')) and 'physics' not in f:need|={x for x in refs(p[f].read()) if x.endswith('vmat')}
    return {x for x in need if x+'_c' in DN}
if __name__=='__main__':
    falta=collections.Counter();TA=collections.Counter();tot=set()
    for mp in sys.argv[1:]:
        V=vmats(mp);fa=[x for x in V if le(x+'_c') is None];T=set()
        for x in V:
            b=le(x+'_c')
            if b:T|={t for t in refs(b) if t.endswith('vtex') and re.search(r'color|albedo|_diff|basetexture',t)}
        T={t for t in T if t+'_c' in DN};tot|=T
        for x in fa:falta[D.get_file_meta(x+'_c')['archive_index']]+=1
        z=sum(D.get_file_meta(t+'_c')['file_length'] for t in T);print(mp,'vmat',len(V),'sem arquivo',len(fa),'texturas cor',len(T),round(z/1e6),'MB em',len({D.get_file_meta(t+'_c')['archive_index'] for t in T}),'paks')
    print('paks de vmat que faltam',dict(falta))
