# grade de luz do mapa (sondas do jogo) -> busca/de_X.luz : cor que chega em cada ponto, por 6 direções, e se o sol alcança
import re,sys,json,struct,gzip,subprocess,glob,os,numpy as np,imagecodecs,lz4.block
from scipy.ndimage import map_coordinates as MC
C='/root/g3d/cli/Source2Viewer-CLI';V='/mnt/user-data/uploads/csgo/maps/'
def tex(p,W,H,D,fmt):
    B=[]
    b=open(p,'rb').read();n=W*H*D
    # bloco DATA: acha a tabela de mip comprimido
    size=struct.unpack('<I',b[:4])[0];off,cnt=struct.unpack('<II',b[8:16]);p0=8+off;dado=None
    for i in range(cnt):
        q=p0+i*12;t=b[q:q+4];o,s=struct.unpack('<II',b[q+4:q+12])
        if t==b'DATA':dado=q+4+o
    d=b[size:]
    try:r=lz4.block.decompress(d,uncompressed_size=n)
    except Exception:r=d[-n:]
    assert len(r)==n,(len(r),n,len(d))
    A=np.frombuffer(r,np.uint8).reshape(D,-1);out=[]
    for z in range(D):
        out.append(imagecodecs.bcn_decode(A[z].tobytes(),fmt,shape=(H,W,3) if fmt==6 else (H,W,4)))
    R=np.empty((D,)+out[0].shape,out[0].dtype)
    for z in range(D):R[z]=out[z];out[z]=None
    return R
def dim(p):
    t=subprocess.run([C,'-i',p,'-b','DATA'],capture_output=True,text=True).stdout
    return [int(re.search(k+r'\s*= (\d+)',t)[1]) for k in('Width','Height','Depth')]
def rot(a):
    p,y,r=np.radians(a);cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
    return np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
def faz(m,P=40.):
    os.makedirs('/tmp/lpv',exist_ok=True)
    subprocess.run([C,'-i',V+m+'.vpk','-f',f'maps/{m}/lightmaps/env_light_probe_volume_atlas','-o','/tmp/lpv/'],capture_output=True)
    b=f'/tmp/lpv/maps/{m}/lightmaps/env_light_probe_volume_atlas';p1,p2=b+'.vtex_c',b+'_dlshd.vtex_c'
    if not os.path.exists(p1):p1,p2=[glob.glob(f'/tmp/lpv/**/{m}/**/*atlas{s}.vtex_c',recursive=True)[0] for s in('','_dlshd')]
    W,H,D=dim(p1);I=tex(p1,W,H,D,6);assert I.dtype==np.float16;S=tex(p2,W,H,D//6,7)[...,:1].astype(np.float16)/255;np.maximum(I,0,out=I);I=I.reshape(6,D//6,H,W,3)
    E=open(f'/root/g3d/m/{m}.ents').read();vs=[]
    for e in re.split(r'\n\t*values = ',E)[1:]:
        if not re.search(r'classname = "env_(combined_)?light_probe_volume"',e):continue
        g=lambda k:[float(x) for x in re.search(r'(?i)\n\s*'+k+r' = \[(.*?)\]',e)[1].split(',')];n=lambda k:int(float(re.search(r'(?i)\n\s*'+k+r' = "?(-?[\d.]+)',e)[1]))
        try:vs.append(dict(o=np.array(g('origin')),R=rot(g('angles')),a=np.array(g('box_mins')),b=np.array(g('box_maxs')),s=np.array([n('light_probe_size_'+c) for c in'xyz']),t=np.array([n('light_probe_atlas_'+c) for c in'xyz']),i=n('indoor_outdoor_level')))
        except TypeError as x:print('pulei',x)
    J=json.load(open(f'/root/g3d/m/{m}.json')) if 0 else None
    c=open(f'/root/v18site/busca/{m}.c3d','rb').read()
    return I,S,vs

def pos(m):
    E=open(f'/root/g3d/m/{m}.ents').read();b=[x for x in re.split(r'\n\t*values = ',E)[1:] if 'classname = "post_processing_volume"' in x][0]
    p=re.search(r'postprocessing = resource_name:"(.*?)"',b)[1]+'_c';f='/tmp/vp/'+p
    subprocess.run([C,'-i','/mnt/user-data/uploads/csgo/pak01_dir.vpk','-f',p,'-o','/tmp/vp/'],capture_output=True)
    t=subprocess.run([C,'-i',f,'-b','DATA'],capture_output=True,text=True).stdout
    g=lambda k:float(re.search(k+r' = (-?[\d.]+)',t)[1]);n=int(g('m_nColorCorrectionVolumeDim'))
    h=re.search(r'm_colorCorrectionVolumeData =\s*#\[(.*?)\]',t,re.S)[1];L=np.frombuffer(bytes.fromhex(re.sub(r'[^0-9A-Fa-f]','',h)),np.uint8).reshape(-1,4)[:,:3];assert len(L)==n**3,(len(L),n)
    e=lambda k:float(re.search(k+r'exposure = "?([\d.]+)',b)[1]);mn,mx=sorted((e('min'),e('max')))
    return dict(t=[g('m_fl'+k) for k in('ExposureBias','ShoulderStrength','LinearStrength','LinearAngle','ToeStrength','ToeNum','ToeDenom','WhitePoint')],e=[mn,mx],n=n),L
def amostra(I,S,vs,X,sol):
    """X: pontos (n,3) no mundo. Escolhe o volume como o jogo: quem contém o ponto, maior nível, centro mais perto."""
    n=len(X);best=np.full(n,-1);nv=np.full(n,-99);ds=np.full(n,1e9);loc=[]
    for k,v in enumerate(vs):
        q=(X-v['o'])@v['R'];d=np.maximum(v['a']-q,0)+np.maximum(q-v['b'],0);d=np.linalg.norm(d,axis=1);den=d==0;c=np.where(den,np.linalg.norm(q,axis=1),1e5+d*10);i=np.where(den,v['i'],-50)
        t=(i>nv)|((i==nv)&(c<ds));best[t]=k;nv[t]=i[t];ds[t]=c[t]
    R=np.zeros((n,6,3),np.float32);V=np.zeros(n,np.float32)
    for k,v in enumerate(vs):
        w=np.where(best==k)[0]
        if not len(w):continue
        q=((X[w]-v['o'])@v['R']-v['a'])/(v['b']-v['a'])*v['s']-.5;q=np.clip(q,0,v['s']-1.001)+v['t'];c=[q[:,2],q[:,1],q[:,0]]
        for f in range(6):
            for h in range(3):R[w,f,h]=MC(I[f,...,h].astype(np.float32),c,order=1,mode='nearest')
        V[w]=1-MC(S[...,sol].astype(np.float32),c,order=1,mode='nearest')
    return R,V,nv>-50

def lim(m):
    b=gzip.decompress(open(f'/root/v18site/busca/{m}.c3d','rb').read());return b

if __name__=='__main__':
    m=sys.argv[1];P=float(sys.argv[2]) if len(sys.argv)>2 else 40.;I,S,vs=faz(m);h,L=pos(m)
    E=open(f'/root/g3d/m/{m}.ents').read();b=[x for x in re.split(r'\n\t*values = ',E)[1:] if 'classname = "light_environment"' in x][0];sol=int(re.search(r'bakedshadowindex = "?(-?\d+)',b)[1]);sol=max(sol,0)
    # só onde se joga: volumes de nível normal, sem os gigantes que cobrem o horizonte
    A=[];
    for v in vs:
        c=np.array([[x,y,z] for x in(v['a'][0],v['b'][0]) for y in(v['a'][1],v['b'][1]) for z in(v['a'][2],v['b'][2])])@v['R'].T+v['o'];p=np.max((v['b']-v['a'])/v['s']);v['g']=p>45
        if not v['g']:A+=[c.min(0),c.max(0)]
    mn=np.floor(np.min(A,0)/P)*P;d=np.ceil((np.max(A,0)-mn)/P).astype(int);z,y,x=np.meshgrid(*[np.arange(k) for k in d[::-1]],indexing='ij');X=np.stack([x,y,z],-1).reshape(-1,3)*P+P/2+mn
    ok=np.zeros(len(X),bool)
    for v in vs:
        if v['g']:continue
        q=(X-v['o'])@v['R'];ok|=((q>v['a']-P)&(q<v['b']+P)).all(1)
    R=np.zeros((len(X),6,3),np.float32);V=np.zeros(len(X),np.float32);R[ok],V[ok],_=amostra(I,S,vs,X[ok],sol)
    q=np.clip(np.round((np.log2(np.maximum(R,1e-4))+8)/12*255),0,255).astype(np.uint8);g=q[...,1].astype(int);C3=[q[...,1],((q[...,0]-g)&255).astype(np.uint8),((q[...,2]-g)&255).astype(np.uint8)]
    W=[]
    for c in C3:
        for f in range(6):a=c[:,f].reshape(d[::-1]).astype(int);W.append(np.diff(a,axis=2,prepend=0).astype(np.uint8).tobytes())
    W.append(np.diff((V*15).round().astype(int).reshape(d[::-1]),axis=2,prepend=0).astype(np.uint8).tobytes());h.update(mn=mn.tolist(),d=d.tolist(),P=P)
    j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);l=L.astype(int).reshape(-1,3);l=np.concatenate([np.diff(l[:,k],prepend=0).astype(np.uint8) for k in range(3)])
    b=gzip.compress(b'LUZ1'+struct.pack('<I',len(j))+j+l.tobytes()+b''.join(W),9,mtime=0);open(f'/root/v18site/busca/{m}.luz','wb').write(b);print(m,'sol',sol,'grade',d,'cheias',ok.mean().round(2),'kB',len(b)//1024,'sol medio',V[ok].mean().round(2),'exp',h['e'],flush=True)
