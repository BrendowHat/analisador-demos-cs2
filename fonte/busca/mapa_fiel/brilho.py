# o que brilha sozinho (lâmpada acesa, tela, placa, janela iluminada) e os letreiros e a sujeira da segunda coordenada (F_DECAL_TEXTURE) -> somados ao busca/<mapa>.pec
# brilho = 2^g_flSelfIllumBrightness x g_flSelfIllumScale x tinta x máscara x (1 ou a cor do material, por g_flSelfIllumAlbedoFactor); vai como efeito que soma luz, por cima da malha do mapa
# letreiro = a cor de baixo vezes a textura; vai num quinto grupo de triângulos (fx[4]), que multiplica
# uso: python3 brilho.py <mapa> <.vis publicado> <pasta com os .vmat descompilados> <.pec de entrada> <.pec de saída> [gltf do worldnodes, com materiais, e o log da extração]
import sys,os,io,functools,json,struct,gzip,re,collections,numpy as np,cv2,meshoptimizer as mo
from PIL import Image
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import abre
import vt
M,VIS,MD,ENT,SAI=sys.argv[1:6];GL=sys.argv[6:8]
if os.path.exists(vt.U+f'maps/{M}.vpk'):vt.mapa(M)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);gm=lambda c:np.clip(c,0,1)**(1/2.2)
DT=np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)])
VM=collections.defaultdict(list)
for d,_,f in os.walk(MD):
    for x in f:
        if x.endswith('.vmat'):VM[x[:-5].lower()].append(d+'/'+x)
MP=None
@functools.lru_cache(None)
def mat(n,k):# dois materiais do jogo podem ter o mesmo nome: vale o que o arquivo do mapa cita
    global MP;r=[];c=VM.get(n.lower(),[])
    if len(c)>1:
        if MP is None:import mmap;f=vt.U+f'maps/{M}.vpk';MP=mmap.mmap(os.open(f if os.path.exists(f) else os.environ['MAPA'],os.O_RDONLY),0,prot=mmap.PROT_READ)
        c=[p for p in c if MP.find(os.path.relpath(p,MD).encode())>=0] or c
    for p in c:
        q=dict(re.findall(r'^\t"([^"]+)"\t"([^"]*)"',open(p,errors='ignore').read(),re.M))
        if q.get(k)=='1':r.append(q)
    r.sort(key=lambda q:'g_flSelfIllumBrightness' not in q);return r[0] if r else None
num=lambda q,k,d:float(q.get(k,d));vec=lambda q,k,d:[float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?',q.get(k,d))]
def tex(q,k,s=512):
    t=q.get(k)
    if not t:return None
    if t[0]=='[':return np.tile(np.array(vec(q,k,'')[:3],'f4'),(s,s,1))
    a=vt.ler(re.sub(r'_[A-Za-z]+\.png$','.vtex',t),s)
    if a is None:print(M,'SEM TEXTURA',t);return None
    a=a[...,:3] if a.shape[2]>2 else np.repeat(a[...,:1],3,2);return cv2.resize(a,(s,s),interpolation=cv2.INTER_AREA).astype('f4')/255
def xf(q,u):
    s,c,o=[vec(q,k,d)[:2] for k,d in(('g_vTexCoordScale','1 1'),('g_vTexCoordCenter','.5 .5'),('g_vTexCoordOffset','0 0'))];r=np.radians(num(q,'g_flTexCoordRotation',0));u=(u-c)*s;return np.c_[u[:,0]*np.cos(r)-u[:,1]*np.sin(r),u[:,0]*np.sin(r)+u[:,1]*np.cos(r)]+c+o
# ---------- o .pec que já existe
b=open(ENT,'rb').read();n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);o=8+n;L=[]
for t in H['tam']:L.append(b[o:o+t]);o+=t
V0=np.frombuffer(np.asarray(mo.decode_vertex_buffer(H['nv'],24,L[0])).tobytes(),DT).copy();I0=np.frombuffer(np.asarray(mo.decode_index_buffer(H['ni'],4,L[1])).tobytes(),'u4').copy()
if len(H['fx'])<5:H['fx'].append(0)
assert not H['fx'][4] and not any(e.get('br') for e in H['ef']),'este .pec já tem o brilho'
# poeira e raios de luz somem perto do que está atrás (F_DEPTH_FEATHER): z é a distância. fe: quantos índices do grupo 3 são desses efeitos (vêm primeiro; o brilho vem depois)
for e in H['ef']:q=mat(e['n'],'F_DEPTH_FEATHER');e['z']=round(num(q,'g_flFeatherDistance',0),1) if q else 0
H['fe']=H['fx'][3]
P0=V0['p']/65535*H['ex']+H['mn'];N=[];ef=[];T5=[] # N: (grupo, efeito, P, N, U, t, índices)
def poe(im,q=88,al=None):f=io.BytesIO();Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,'u1') if al is None else al])).save(f,'WEBP',quality=q,method=5,exact=True);T5.append(f.getvalue());return H['n'][1]+len(T5)-1
base=lambda n,a,bo,ad:dict(n=n,a=a,m=[-1]*3,s=[1]*6,p=[0]*6,r=[0,0],b=bo,o=1,ad=ad,nb=1,t=[1,1,1],fr=[1,1,1,1],fd=[1,1,0,1],br=1)
# só ficam os triângulos onde a figura muda alguma coisa (d: quanto cada ponto da textura muda)
def poda(d,u,i,lim):
    d=cv2.dilate(np.pad(d.astype('f4'),12,mode='wrap'),np.ones((13,13),'u1'))[12:-12,12:-12];s=d.shape[0];x=u[i.reshape(-1,3)];c=np.zeros(len(x),bool)
    for a in((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.34,.33,.33),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):q=np.einsum('ijk,j->ik',x,np.array(a));q=(np.floor(q%1*s).astype(int))%s;c|=d[q[:,1],q[:,0]]>lim
    j=i.reshape(-1,3)[c];w,j=np.unique(j,return_inverse=True);return w,j.astype('u4').ravel()
# ---------- brilho: os triângulos saem da própria malha publicada
b=open(VIS,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);o=8+n
W=np.frombuffer(np.asarray(mo.decode_vertex_buffer(h['nv'],24,b[o:o+h['tam'][0]])).tobytes(),DT);o+=h['tam'][0];X=np.frombuffer(np.asarray(mo.decode_index_buffer(h['ni'],4,b[o:o+h['tam'][1]])).tobytes(),'u4').reshape(-1,3);del b
mi=(W['m']&511)[X[:,0]];cont=np.bincount(mi,minlength=len(h['mat']))
for j,t in enumerate(h['mat']):
    q=mat(t['n'],'F_SELF_ILLUM') if t and cont[j] else None
    if q is None or t.get('al')==2 and 'glass' in t['n']:continue
    F=2**num(q,'g_flSelfIllumBrightness',0)*num(q,'g_flSelfIllumScale',1)
    if F<=0:continue
    k=tex(q,'TextureSelfIllumMask')
    if k is None:continue
    c=tex(q,'TextureColor');c=np.ones_like(k) if c is None else c;a=num(q,'g_flSelfIllumAlbedoFactor',1);k=k if q['TextureSelfIllumMask'][0]=='[' else lin(k)
    e=k*(1-a+a*lin(c))*lin(np.array(vec(q,'g_vSelfIllumTint','1 1 1')[:3]))*F;mx=float(np.percentile(e,99.9))
    if mx<.02:print(M,'apagado',t['n'],round(mx,4));continue
    y=X[mi==j];u,i=np.unique(y,return_inverse=True);g_,i=poda(e.max(-1),W[u]['u']/t['ue'],i.ravel(),.02*min(1,mx));w=W[u[g_]];P=w['p']/65535*h['ex']+h['mn'];n=w['n'][:,:3]/127.
    if not len(i):continue
    N.append((3,len(ef),P+n*.12,n,w['u']/t['ue'],i));ef.append(base(t['n'],poe(np.round(gm(e/mx)*255).astype('u1')),round(mx,4),1));print(M,'aceso',t['n'],len(y),'->',len(i)//3,'tri, luz',round(mx,2),flush=True)
# ---------- letreiros: a segunda coordenada só existe no arquivo do mapa
if GL:
    J,acc=abre(GL[0]);t=open(GL[1],errors='ignore').read();ru=set(re.findall(r'^Failed to load "([^"]+)\.vmat_c"',t,re.M));fl=collections.deque(x for x in re.findall(r'^--- Loading material: (.+)\.vmat',t[t.index('--- Creating mesh'):],re.M) if x in ru);mm={}
    for i,m in enumerate(J['meshes']):
        for k,p in enumerate(m['primitives']):mm[i,k]=J['materials'][p['material']]['name'] if 'material' in p else fl.popleft()
    G=collections.defaultdict(list)
    for nd in J['nodes']:
        if 'mesh' not in nd:continue
        R=np.array(nd['matrix'],'f8').reshape(4,4).T if 'matrix' in nd else np.eye(4)
        for k,p in enumerate(J['meshes'][nd['mesh']]['primitives']):
            nm=mm[nd['mesh'],k];nm=nm[:-5] if nm.endswith('.vmat') else nm;q=mat(nm.rsplit('/',1)[-1],'F_DECAL_TEXTURE')
            if q is None:continue
            A=p['attributes'];uv='TEXCOORD_1' if q.get('g_bUseSecondaryUvForDecal')=='1' or q.get('F_FORCE_UV2')=='1' else 'TEXCOORD_0'
            if uv not in A:print(M,'sem segunda coordenada',nm);continue
            i=acc(p['indices'])[:,0].astype('u4');u,i=np.unique(i,return_inverse=True);P=acc(A['POSITION'])[u].astype('f8');P=((P@R[:3,:3].T+R[:3,3])/.0254)[:,[2,0,1]];n=(acc(A['NORMAL'])[u].astype('f8')@R[:3,:3].T)[:,[2,0,1]];n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
            if np.linalg.det(R[:3,:3])<0:i=i.reshape(-1,3)[:,::-1]
            G[nm].append((P+n*.08,n,acc(A[uv])[u].astype('f8'),i.astype('u4').ravel(),list(A)))
    for nm,g in G.items():
        q=mat(nm.rsplit('/',1)[-1],'F_DECAL_TEXTURE');k=tex(q,'TextureDecal')
        if k is None:continue
        al=None;cb=np.ones(3)
        if q.get('F_DECAL_BLEND_MODE','0')=='0':# por cima, com transparência: a placa de vídeo só multiplica, então o ponto leva a cor de baixo (textura x tinta da peça) e o desenho divide por ela
            al=vt.ler(re.sub(r'_[A-Za-z]+\.png$','.vtex',q['TextureDecal']),512)[...,3];cb=np.median(tex(q,'TextureColor').reshape(-1,3),0);j=[i for i,x in enumerate(h['mat']) if x and x['n']==nm.rsplit('/',1)[-1]];z=np.unique(X[np.isin(mi,j)]);KT=cKDTree(W['p'][z]/65535*h['ex']+h['mn']),W['t'][z][:,:3]
        dk=np.abs(k-1).max(-1) if al is None else al/255.
        g=[(P[w],n[w],u[w],i,A) for P,n,u,(w,i),A in((P,n,u,poda(dk,u,i,.035),A) for P,n,u,i,A in g)];g=[x for x in g if len(x[3])]
        print(M,'letreiro',nm.rsplit('/',1)[-1],sum(len(x[3]) for x in g)//3,'tri, uv',np.concatenate([x[2] for x in g]).min(0).round(2),np.concatenate([x[2] for x in g]).max(0).round(2),'média',k.mean((0,1)).round(2),g[0][4],'modo',q.get('F_DECAL_BLEND_MODE'),flush=True)
        for P,n,u,i,_ in g:N.append((4,len(ef),P,n,u,i)+(() if al is None else (np.round(np.clip(cb*KT[1][KT[0].query(P,workers=4)[1]],0,255)),)))
        ef.append(base(nm.rsplit('/',1)[-1],poe(np.round(k*255).astype('u1'),90,al),1,4))
if not N:print(M,'nada a somar');sys.exit()
# ---------- junta tudo de novo
mn=np.minimum(P0.min(0),np.min([x[2].min(0) for x in N],0));mx=np.maximum(P0.max(0),np.max([x[2].max(0) for x in N],0));ex=mx-mn;V0['p']=np.round((P0-mn)/ex*65535);VV=[V0];c=len(V0);II=[I0];k0=len(H['mat'])+len(H['ef']);N.sort(key=lambda x:x[0]);ue={}
N=[(a,j,P,n,u-np.floor(u.mean(0)),i,(c or [None])[0]) for a,j,P,n,u,i,*c in N]
for _,j,_,_,u,*_ in N:ue[j]=max(ue.get(j,1e-3),float(np.abs(u).max()))
for a,j,P,n,u,i,cb in N:
    v=np.zeros(len(P),DT);v['p']=np.round((P-mn)/ex*65535);v['m']=k0+j;v['u']=np.round(u*min(8192,32000/ue[j]));v['l']=65535;v['t']=255;
    if cb is not None:v['t'][:,:3]=cb
    v['n'][:,:3]=np.round(n*127);VV.append(v);II.append(i+c);c+=len(v);H['fx'][a]+=len(i)
for j,e in enumerate(ef):e['ue']=round(min(8192,32000/ue[j]),4)
V=np.concatenate(VV);I=np.concatenate(II).astype('u4');u,inv=np.unique(V.view('V24').ravel(),return_inverse=True);I=inv.ravel()[I].astype('u4');V=u.view(DT);_,pr=np.unique(I,return_index=True);od=I[np.sort(pr)];nv=np.zeros(len(V),'u4');nv[od]=np.arange(len(od));I=nv[I];V=V[od]
L[0]=bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V).view('u1').reshape(len(V),24),len(V),24));L[1]=bytes(mo.encode_index_buffer(np.ascontiguousarray(I),len(I),len(V)));q=3+H['n'][0]+H['n'][1];L[q:q]=T5;H['n'][1]+=len(T5);H['ef']+=ef
H.update(nv=len(V),ni=len(I),mn=[round(float(x),3) for x in mn],ex=[round(float(x),3) for x in ex],tam=[len(x) for x in L]);j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(SAI,'wb').write(b'FUN1'+struct.pack('<I',len(j))+j+b''.join(L));print(M,'fx',[x//3 for x in H['fx']],'%d -> %d kB'%(os.path.getsize(ENT)//1000,os.path.getsize(SAI)//1000))
