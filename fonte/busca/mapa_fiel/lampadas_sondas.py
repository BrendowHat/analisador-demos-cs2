# a mesma luz das lâmpadas de lampadas.py, agora na grade do busca/<mapa>.luz: é ela que ilumina bonecos, granadas e objetos sem luz gravada (corrimão, luminária, galho no chão)
# a sombra de cada lâmpada vem gravada nas sondas do jogo (env_light_probe_volume_atlas_dlshd), um canal por lâmpada
# uso: python3 lampadas_sondas.py <mapa> <default_ents.vents> <pasta das cookies em png> <pasta com env_light_probe_volume_atlas_dlshd.vtex_c> <luz de entrada> <luz de saída>
import sys,os,re,gzip,json,struct,ctypes,numpy as np
from scipy.ndimage import map_coordinates as MC
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lampadas as La,luz
M,ents,cook,AT,ENT,SAI=sys.argv[1:7];L,ck,K=La.ler(ents,cook)
b=gzip.decompress(open(ENT,'rb').read());n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);o=8+n+h['n']**3*3;a,B,z=h['d'];N=a*B*z;P=np.frombuffer(b[o:o+19*N],'u1').reshape(19,z,B,a);P=np.cumsum(P,3,dtype='u1');G=P[:6].copy();R=(P[6:12]+G).astype('u1');Bl=(P[12:18]+G).astype('u1');q=np.stack([R,G,Bl],1).astype('f4') # [face, cor, z, y, x]
E=np.where(q>0,2**(q/255*12-8),0);k,j,i=np.meshgrid(*[np.arange(v) for v in(z,B,a)],indexing='ij');X=(np.stack([i,j,k],-1).reshape(-1,3)*h['P']+h['P']/2+h['mn']).astype('f4')
tem=(G>0).any(0).ravel();mn=np.min([list(l.mn) for l in L],0);mx=np.max([list(l.mx) for l in L],0);W=np.nonzero(tem&(X>mn).all(1)&(X<mx).all(1))[0];Y=np.ascontiguousarray(X[W]);nl=len(L);C=np.zeros((len(W),nl,3),'f4');D=np.zeros_like(C);La.lib().pontos(L,nl,La.pt(Y),len(Y),La.pt(ck),La.pt(C),La.pt(D))
# sombra: volume que contém o ponto, de maior nível e centro mais perto, como em luz.py
f=f'{AT}/env_light_probe_volume_atlas_dlshd.vtex_c';d=open(f,'rb').read();o,c=struct.unpack('<II',d[8:16]);p=8+o
for t in range(c):
    if d[p:p+4]==b'DATA':w=p+4+struct.unpack('<I',d[p+4:p+8])[0]
    p+=12
w_,h_,d_=struct.unpack('<HHH',d[w+20:w+26]);S=luz.tex(f,w_,h_,d_,7).astype('f4')/255;print(M,'sombras',S.shape,'lâmpadas',nl,'pontos',len(W),flush=True)
vs=[]
for x in re.split(r'^====\d+====$',open(ents,errors='ignore').read(),flags=re.M):
    e={u.lower():v.strip() for u,v in re.findall(r'^(\S+)\s+(.*)$',x,re.M)}
    if 'light_probe_volume' not in e.get('classname',''):continue
    v=lambda k:np.array([float(t) for t in re.findall(r'-?[\d.]+(?:e-?\d+)?',e[k])])
    vs.append((v('origin'),La.rot(v('angles')),v('box_mins'),v('box_maxs'),np.array([v('light_probe_size_'+c)[0] for c in 'xyz']),np.array([v('light_probe_atlas_'+c)[0] for c in 'xyz']),v('indoor_outdoor_level')[0]))
best=np.full(len(W),-1);nv=np.full(len(W),-99.);ds=np.full(len(W),1e9)
for t,(O,Q,A,Z,s,at,lv) in enumerate(vs):
    q=(Y-O)@Q;r=np.linalg.norm(np.maximum(A-q,0)+np.maximum(q-Z,0),axis=1);c=np.where(r==0,np.linalg.norm(q,axis=1),1e5+r*10);l=np.where(r==0,lv,-50);u=(l>nv)|((l==nv)&(c<ds));best[u]=t;nv[u]=l[u];ds[u]=c[u]
V=np.ones((len(W),4),'f4')
for t,(O,Q,A,Z,s,at,lv) in enumerate(vs):
    w=np.nonzero(best==t)[0]
    if len(w):
        q=np.clip(((Y[w]-O)@Q-A)/(Z-A)*s-.5,0,s-1.001)+at
        for c in range(4):V[w,c]=1-MC(S[...,c],[q[:,2],q[:,1],q[:,0]],order=1,mode='nearest')
so=0
for t in range(nl):
    vis=V[:,int(L[t].canal)] if L[t].canal>=0 else 1;c=C[:,t]*np.reshape(vis,(-1,1));so+=int((c.sum(1)>.01).sum())
    for f in range(6):s=1 if f<3 else -1;E[f].reshape(3,-1)[:,W]+=(c*np.maximum(0,s*D[:,t,f%3])[:,None]).T
q=np.where(E>0,np.clip(np.round((np.log2(np.maximum(E,1e-4))+8)/12*255),0,255),0).astype('u1');m=np.zeros(N,bool);m[W]=1;m=m.reshape(z,B,a);G2=np.where(m,q[:,1],G);R2=np.where(m,q[:,0],R);B2=np.where(m,q[:,2],Bl)
P2=np.concatenate([G2,(R2-G2).astype('u1'),(B2-G2).astype('u1'),P[18:]]);P2=np.diff(P2,axis=3,prepend=np.zeros((19,z,B,1),'u1')).astype('u1');x=b[:8+n+h['n']**3*3]+P2.tobytes()+b[8+n+h['n']**3*3+19*N:];assert len(x)==len(b);open(SAI,'wb').write(gzip.compress(x,9,mtime=0));print(M,'pontos com lâmpada',so,'mudaram',int((G2!=G).any(0).sum()),'de',int(tem.sum()),os.path.getsize(ENT)//1024,'->',os.path.getsize(SAI)//1024,'kB')
