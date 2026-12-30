# manchas das paredes (.man), passo 1: a segunda coordenada de textura de cada ponto. Rodado para a Inferno em 30/12/2026
# pasta de trabalho (fixa nos caminhos abaixo): /root/inf com wn/ (worldnodes do mapa em gltf, pelo Source2Viewer-CLI), vm/ (vmat descompilados),
# V.npy e I.npy (pontos e índices do .vis publicado), mats.py (cabeçalho do .vis e lista dos vmat). Os paks do jogo com as texturas de altura e de sujeira ficam em /mnt/user-data/uploads/csgo
# segunda coordenada por canto de triângulo: acha o triângulo original e vê se os pontos do mapa bastam
IX={};NVX={};EXV=[];EXU=[];TT=[]
import sys,json,re,numpy as np
sys.path[:0]=['/root/inf'];import mats
from scipy.spatial import cKDTree
W='/root/inf/wn/maps/de_inferno/worldnodes/';J=json.load(open(W+'n0.gltf'));A=J['accessors'];BV=J['bufferViews'];BUF=np.memmap(W+'n0.bin','u1','r')
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
  a=A[i];b=BV[a['bufferView']];t=np.dtype(CT[a['componentType']]);n=NC[a['type']];o=b.get('byteOffset',0)+a.get('byteOffset',0);s=b.get('byteStride',t.itemsize*n);c=a['count']
  x=np.lib.stride_tricks.as_strided(BUF[o:o+s*(c-1)+t.itemsize*n],(c,t.itemsize*n),(s,1)).copy();return x.view(t).reshape(c,n)
NM=['inferno_stone_wall04_plaster03_blend','stone_wall_church_inferno_01_blend','inferno_plaster_facade_01_dirty','inferno_plaster_facade_01_basic','inferno_plaster_facade_01_dirty_notint','inferno_plaster_facade_01_basic_notint','inferno_old_plaster_blend_01_overlay','inferno_brick_03_paint_blend','inferno_plaster_facade_01_shiny','inferno_background_stone_wall_grass_blend_01','inferno_brick_03_paint_dirty_blend']
H=mats.H;V=np.load('/root/inf/V.npy',mmap_mode='r');mt=np.asarray(V['m'])&511;mn=np.array(H['mn']);ex=H['ex']
def nome(s):
  m=re.match(r'n0_lr\d_agg_(?:no)?merge_(.*)_\d+_fragment\d+$',s) or re.match(r'n0_lr\d_agg_(?:no)?merge_(.*?)_\d+(?:\.|$)',s)
  if m:return m[1]
  m=re.search(r'nomerge\d+_(.*?)\.meshset',s) or re.search(r's_cb_(.*?)\.meshset',s);return m[1] if m else s
P={n:[] for n in NM};vis=set();outros={}
for m in J['meshes']:
  n=nome(m['name']);c=[x for x in NM if x==n or (len(n)>14 and x.startswith(n))]
  for p in m['primitives']:
    a=p['attributes']
    if 'TEXCOORD_1' not in a or 'TEXCOORD_2' not in a:continue
    for x in c:
      IX.setdefault((x,a['POSITION']),[]).append(acc(p['indices'])[:,0])
      if (x,a['POSITION']) in vis:continue
      vis.add((x,a['POSITION']));P[x].append(tuple(acc(a[k]) for k in('POSITION','TEXCOORD_0','TEXCOORD_1','TEXCOORD_2','NORMAL'))+(a['POSITION'],))

I=np.load('/root/inf/I.npy',mmap_mode='r');T=np.asarray(I).reshape(-1,3);tm=mt[T[:,0]];U2=np.zeros((H['nv'],2),'f4');UE=np.array([t['ue'] for t in H['mat']])
def feat(p,u,l,n):
  f=2*np.pi*(u%1);return np.concatenate([p/.6,np.cos(f)*3,np.sin(f)*3,l/20.,n*4],1)
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
for n in NM:
  if not P[n]:continue
  of=np.cumsum([0]+[len(q[0]) for q in P[n]]);p=np.concatenate([q[0] for q in P[n]])/.0254;p=(p[:,[2,0,1]]-mn)/ex*65535
  u,u2,l,N=[np.concatenate([q[k] for q in P[n]]).astype('f8') for k in(1,2,3,4)];N=N[:,[2,0,1]];L=np.clip(l*1.14284,0,1)*65534
  TR=np.concatenate([np.concatenate(IX[n,q[5]]).astype('i8').reshape(-1,3)+o for q,o in zip(P[n],of)])
  ids=[i for i,t in enumerate(H['mat']) if t['n']==n];st=np.flatnonzero(np.isin(tm,ids));t=T[st];s,inv=np.unique(t,return_inverse=True);t=inv.reshape(-1,3)
  v=V[s];q=feat(v['p'].astype('f8'),v['u']/UE[mt[s]][:,None],v['l'].astype('f8'),v['n'][:,:3]/127.)
  kd=cKDTree(q);d,cl=kd.query(feat(p,u,L,N),workers=-1);cl=np.where(d<4,cl,-1) # classe: ponto do mapa de cada ponto original
  # originais por classe (vários por ponto)
  d0,k0=cKDTree(feat(p,u,L,N)).query(q,workers=-1)
  o=np.argsort(cl,kind='stable');cs=cl[o];lo=np.searchsorted(cs,np.arange(len(s)));hi=np.searchsorted(cs,np.arange(len(s)),'right')
  pc=connected_components(coo_matrix((np.ones(len(TR)*2,'u1'),(np.r_[TR[:,0],TR[:,1]],np.r_[TR[:,1],TR[:,2]])),shape=(len(p),)*2),directed=False)[1]
  C=np.zeros((len(t),3,2));pp=v['p'][t]*(ex/65535);ar=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)
  base=u2[k0];C[:]=base[t];ne=0
  for z in np.flatnonzero((hi-lo>1)[t].any(1)):
    cs_=[o[lo[x]:hi[x]] if hi[x]>lo[x] else k0[x:x+1] for x in t[z]];co=set(pc[cs_[0]])&set(pc[cs_[1]])&set(pc[cs_[2]])
    if co:k=min(co);C[z]=[u2[[y for y in c if pc[y]==k][0]] for c in cs_]
    else:ne+=1
  # melhor valor por ponto: o que cobre mais área
  fl=t.ravel();cu=C.reshape(-1,2);w=np.repeat(ar,3);kk=np.round(cu*200).astype('i8');g,gi=np.unique(np.c_[fl,kk],axis=0,return_inverse=True);gi=gi.ravel();sw=np.bincount(gi,w);od=np.lexsort((-sw,g[:,0]));pr=od[np.r_[True,np.diff(g[od,0])!=0]];r=np.zeros((len(s),2))
  r[fl]=cu;pt=np.full(len(g),-1);pt[gi]=np.arange(len(gi));r[g[pr,0]]=cu[pt[pr]]
  U2[s]=r;err=np.abs(r[t]-C).max((1,2))>.02
  for z in np.flatnonzero(err):
    q3=[]
    for j in range(3):
      x=int(s[t[z,j]])
      if np.abs(r[t[z,j]]-C[z,j]).max()>.004:
        kx=(x,*np.round(C[z,j]*200).astype(int).tolist())
        if kx not in NVX:NVX[kx]=H['nv']+len(EXV);EXV.append(x);EXU.append(C[z,j])
        x=NVX[kx]
      q3.append(x)
    TT.append([int(y) for y in s[t[z]]]+q3)
  print(n,'tri',len(t),'sem peca',ne,'ainda errados',int(err.sum()),'area %.4f'%(ar[err].sum()/ar.sum()),'pontos a dividir',len(np.unique(g[:,0]))and len(g)-len(s),flush=True)
np.save('/root/inf/man/U2.npy',U2)
np.savez('/root/inf/man/ex.npz',v=np.array(EXV),u=np.array(EXU,'f4'),t=np.array(TT,'u4'));print(len(EXV),len(TT))
