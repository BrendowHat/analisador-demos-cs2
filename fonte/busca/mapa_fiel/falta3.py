import json,struct,gzip,pickle,vpk,os,re,collections,subprocess,sys
U='/mnt/user-data/uploads/csgo/';D=vpk.open(U+'pak01_dir.vpk');DN={f.lower() for f in D};C='/root/g3d/cli/Source2Viewer-CLI'
ok={int(f[6:9]) for f in os.listdir(U) if re.fullmatch(r'pak01_\d{3}\.vpk',f)}
def meta(f):
    try:return D.get_file_meta(f)['archive_index']
    except KeyError:return None
def cab(m):
    b=gzip.decompress(open(f'/root/v18site/busca/{m}.vis','rb').read());n=struct.unpack('<I',b[4:8])[0];return json.loads(b[8:8+n])
def le(f):
    m=D.get_file_meta(f);a=m['archive_index'];h=open(U+f'pak01_{a:03d}.vpk','rb');h.seek(m['archive_offset']);return m['preload']+h.read(m['file_length'])
def cores(vm):
    open('/tmp/v.vmat_c','wb').write(le(vm+'_c'));t=subprocess.run([C,'-i','/tmp/v.vmat_c','-b','DATA'],capture_output=True,text=True).stdout
    return dict(re.findall(r'm_name = "(g_t\w+)"\s*m_pValue = resource(?:_name)?:"([^"]+)"',t)),t
if __name__=='__main__':
    P=collections.Counter();Q=collections.Counter()
    for m in 'dust2 mirage nuke anubis vertigo overpass ancient train cache inferno'.split():
        m='de_'+m;mats=pickle.load(open(m+'.pk','rb'))[0];H=cab(m);assert len(mats)==len(H['mat']),(m,len(mats),len(H['mat']))
        for (nm,_),t in zip(mats.items(),H['mat']):
            if t['a']:continue
            a=meta(nm+'_c')
            if a is None:print('fora do pak',m,nm);continue
            if a not in ok and a!=0x7fff:P[a]+=1;continue
            c,_t=cores(nm);k=[v for q,v in c.items() if re.search('Color|Albedo',q) and 'default' not in v and 'Mask' not in q and 'Tint' not in q]
            for v in k:
                b=meta(v+'_c')
                if b is not None and b not in ok:Q[b]+=1
            if not k:print('sem cor',m,nm,list(c.items())[:3])
    print('vmat',dict(P));print('tex',dict(Q));print(' '.join(map(str,sorted(set(P)|set(Q)))))
