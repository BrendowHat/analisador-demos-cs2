# pacote de cada arma para receber pintura. uso: pacote.py arma...  -> /root/w/sk/w/<arma>.<n|l>.bin
# n = desenho novo (usa a malha, a cor e o relevo que já estão em busca/armas); l = desenho antigo, com malha própria
import sys;sys.path.insert(0,'/root/w/s')
from mt import *
import io,gzip,struct,json,subprocess,tempfile,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
import types;sys.modules['fk']=types.ModuleType('fk')# as animações não entram aqui
import comum as CM
from comum import Pac,malha,E
from g import Glb
ARM='/home/user/analisador-demos-cs2/busca/armas/';OUT='/root/w/sk/w/'
def reduz(P,N,U,I,alvos):
    b=tempfile.mktemp(prefix='simp');np.asarray(P,'<f4').tofile(b+'.p');np.c_[N,U].astype('<f4').tofile(b+'.a');I.astype('<u4').tofile(b+'.i');x=subprocess.run(['node','/root/arm/simp.mjs',b,*map(str,alvos)],capture_output=True,text=True);assert not x.returncode,x.stderr
    r=[np.fromfile(f'{b}.o{k}','<u4') for k in range(len(alvos))];[os.remove(f) for f in glob.glob(b+'.*')];return r
CM.reduz=reduz
def im(t,l,ch='RGB'):
    f=png(t) if t else None
    if not f or not os.path.exists(f):return None
    i=Image.open(f);i=i.convert('RGBA') if ch=='RGBA' or 'A' in ch else (Image.merge('RGB',i.split()[:3]) if i.mode=='RGBA' else i.convert('RGB'))
    w,h=i.size;m=max(w,h)
    if m>l:i=i.resize((w*l//m,h*l//m),Image.BOX)
    return np.asarray(i)
def wb(a,q=None):
    f=io.BytesIO();i=Image.fromarray(a.astype('u1'))
    if q is None:i.save(f,'WEBP',lossless=True,quality=80,method=5)
    else:i.save(f,'WEBP',quality=q,method=5)
    return f.getvalue()
def menor(a,q):# máscaras chapadas ficam menores e exatas sem perda
    x=wb(a);y=wb(a,q);return x if len(x)<max(60000,len(y)*1.6) else y
def cinza(L,h,w):# três cinzas lado a lado na mesma cor: aqui a perda de cor do webp borraria, então vão empilhados
    return np.concatenate([np.asarray(Image.fromarray(x).resize((w,h),Image.BOX)) if x.shape!=(h,w) else x for x in L],0)
def ent(P,m,ci,novo):
    # o que a conta da pintura lê: a = sombra, fundo e gasto; k = máscaras; s = para onde a face aponta; p = lugar na arma
    ao=im(ci['g_tAmbientOcclusion'],1024,'RGBA');k=im(ci['g_tMasks'],1024);h,w=ao.shape[:2];r={}
    r['a']=P.poe(wb(cinza([ao[...,0],ao[...,1],ao[...,3]],h,w),82))
    r['k']=P.poe(menor(k,90)) if k is not None else None
    s=im(ci.get('g_tSurface'),512);r['s']=P.poe(wb(s,85)) if s is not None else None
    f=png(ci['g_tPosition'])[:-4]+'.f16' if ci.get('g_tPosition') else ''
    if os.path.exists(f):
        a=np.fromfile(f,'<f2').astype('f4');n=int((len(a)//4)**.5);a=a.reshape(n,n,4)[...,:3];a=np.nan_to_num(a);lo=a.min((0,1));hi=np.ptp(a,(0,1))+1e-6
        q=np.round((a-lo)/hi*4095).astype('<i4').transpose(2,0,1);d=np.diff(q,axis=2,prepend=np.zeros_like(q[:,:,:1]));d[:,1:,0]=np.diff(q[:,:,0],axis=1);r['p']=dict(n=n,lo=[*map(float,lo)],hi=[*map(float,hi)],d=P.poe(d.astype('<i2')))
    r['uv']=round(ci.get('g_flUvScale1',1),4);r['co']=round(ci.get('g_flWeaponLength1',36),3)
    if ci.get('F_SEPARATE_CHANNEL_INPUTS'):r['sep']=1
    return r
def base(P,m,ci,l):
    # cor, relevo com aspereza, e sombra com metal do material original
    c=im((ci or m).get('g_tColor'),l);n=im(m.get('g_tNormal'),1024);R=im((ci or m).get('g_tMetalness'),1024);ao=im((ci or m).get('g_tAmbientOcclusion'),512)
    if n is None or n.shape[0]<64:n=np.dstack([np.full((R.shape[0],R.shape[1]),128,'u1')]*2+[np.full(R.shape[:2],255,'u1')])
    h,w=n.shape[:2]
    if h<R.shape[0]:h,w=R.shape[:2]
    z=lambda a,h,w:np.asarray(Image.fromarray(a).resize((w,h),Image.BOX if a.shape[0]>=h else Image.BILINEAR))
    t=np.dstack([z(n[...,0],h,w),z(n[...,1],h,w),z(R[...,0],h,w)]);H=min(512,h);W=H*w//h
    o=z(ao[...,0],H,W) if ao is not None else np.full((H,W),255,'u1')
    return dict(c=P.poe(wb(c,80)),t=P.poe(wb(t,84)),m=P.poe(wb(np.dstack([o,z(R[...,1],H,W),np.zeros((H,W),'u1')]),80)))
def glb(k):return next(f for f in glob.glob('/root/w/glb2/*.glb') if re.sub(r'^weapon_(rif|snip|smg|pist|shot|mach)_|^weapon_','',os.path.basename(f)[:-4])==k)
def cab(k):
    x=gzip.decompress(open(ARM+k+'.bin','rb').read());n=struct.unpack_from('<I',x)[0];return json.loads(x[4:4+n])
def pega(k,leg):
    g=Glb(glb(k));R=[]
    for me in g.j['meshes']:
        nm=me['name'].split('.')[-1]
        if nm!=('body_legacy' if leg else 'body_hd'):continue
        for p in me['primitives']:
            i=g.a(p['indices']).ravel().astype('u4');b=[b for n,b in ms[k] if n==len(i)//3];R.append((b[0] if b else None,p['attributes'],i))
    return g,R
def faz(k):
    H0=cab(k);faca=k.startswith('knife');out=[]
    vs=[False,True] if not faca and k!='taser' else [False]
    for leg in vs:
        P=Pac();g,R=pega(k,leg or faca);H=dict(k=k,ent={});pint=[]
        for b,a,i in R:
            m=mat(b) if b and 'sticker_gaps' not in b else None
            if m and m[1]:pint.append((b,m))
        assert pint,(k,leg)
        nomes={}
        for j,(b,m) in enumerate(pint):
            if b in nomes:continue
            s='ab'[len(nomes)];nomes[b]=s;H['ent'][s]=ent(P,m[0],m[1],not leg)
            if leg:H.setdefault('tex',{})[s]=base(P,m[0],m[1],2048)
        if leg:
            o={q:[] for q in 'PNUJW'};L=[];n=0
            for b,a,i in R:
                if not b or re.search('sticker_gaps|digits|flame|chargemeter|eholster',b):continue
                if b in nomes:tx=nomes[b]
                elif re.search('lens|glass',b):tx='lente'
                elif 'shared_scope' in b:tx='preto'
                elif 'bullet' in b:tx='bala'
                else:
                    tx='c'
                    if 'c' not in H['tex']:H['tex']['c']=base(P,mat(b)[0],None,1024)
                U=g.a(a['TEXCOORD_0']).astype('f4');V=g.a(a['POSITION']);N=g.a(a['NORMAL']);J=g.a(a['JOINTS_0']).astype(int);W=g.a(a['WEIGHTS_0']).astype('f8')
                if np.ptp(U)>8:
                    # desenho repetido muitas vezes: cada triângulo volta para perto do zero, senão a coordenada perde precisão
                    T=U[i].reshape(-1,3,2);T=T-np.floor(T.min(1,keepdims=True));V,N,J,W,U=V[i],N[i],J[i],W[i],T.reshape(-1,2)
                    _,u,iv=np.unique(np.c_[np.round(V*1e5),np.round(N*100),np.round(U*8192),J],axis=0,return_index=True,return_inverse=True);V,N,J,W,U=V[u],N[u],J[u],W[u],U[u];i=iv.ravel().astype('u4')
                for q,x in zip('PNUJW',(V,N,U,J,W)):o[q].append(x)
                L.append((tx,i+n));n+=len(V)
            o={q:np.concatenate(v) for q,v in o.items()}
            jd=[]
            for tx in dict.fromkeys(t for t,_ in L):jd.append((tx,np.concatenate([i for t,i in L if t==tx])))
            s=g.j['skins'][0];jn=[g.j['nodes'][i]['name'] for i in s['joints']];ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);ra=ib[jn.index('weapon')]
            JN=H0['juntas'];w0=JN.index('weapon') if 'weapon' in JN else 0;us=set(o['J'][o['W']>0].tolist());pai={c:i for i,nn in enumerate(g.j['nodes']) for c in nn.get('children',[])}
            def acha(u):
                q=s['joints'][u]
                while True:
                    nn=g.j['nodes'][q]['name']
                    if nn in JN:return JN.index(nn)
                    if q not in pai:return w0
                    q=pai[q]
            mp={u:acha(u) for u in us};fora=sorted(jn[u] for u in us if jn[u] not in JN);J=np.where(o['W']>0,np.vectorize(lambda v:mp.get(v,0))(o['J']),0)
            Pw=(o['P']@ra[:3,:3].T+ra[:3,3])*E;Nw=o['N']@ra[:3,:3].T;esc=min(800,32000/np.abs(Pw).max());H['malha']=h=malha(P,Pw,Nw,o['U'],J,o['W'],jd,[22000,2200],esc);H['cx']=[np.round(Pw.min(0),1).tolist(),np.round(Pw.max(0),1).tolist()]
            info=(fora,h['n'],[sum(q[2] for q in z)//3 for z in h['niv']])
        else:info=()
        t=P.grava(H,OUT+k+('.l' if leg else '.n')+'.bin');out.append((k,'antigo' if leg else 'novo',t//1000,list(H['ent']),info))
    return out
if __name__=='__main__':
    for k in sys.argv[1:]:
        for z in faz(k):print(*z,flush=True)
