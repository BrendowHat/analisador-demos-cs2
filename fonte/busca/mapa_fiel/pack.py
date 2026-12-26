import sys,os,io,struct,json,gzip,collections,numpy as np,meshoptimizer as mo,OpenEXR,cv2
from scipy.spatial import cKDTree
from PIL import Image
from g import abre
M=sys.argv[1];D=f'{M}x/maps/{M}/worldnodes/' if M!='de_dust2' else 'd2m/maps/de_dust2/worldnodes/';J,acc=abre(D)
PULA=('toolssolidblocklight','black_simple','csgo_effects','toolsnodraw','toolsskybox')
cel=np.fromfile(f'/root/g3d/m/{M}.cel','<f4').reshape(-1,3) if os.path.exists(f'/root/g3d/m/{M}.cel') else None
b=np.fromfile(f'/root/g3d/m/{M}.bin','u1');b=b[:len(b)//40*40].reshape(-1,40);piso=cKDTree(np.frombuffer(b[:,:36].tobytes(),'<f4').reshape(-1,3,3).mean(1)[::3]) if cel is None else cKDTree(cel)
mats={};G=[];tri0=0;cache={}
def geo(p):
    k=(p['indices'],p['attributes']['POSITION'])
    if k not in cache:
        i=acc(p['indices'])[:,0].astype('u4');u,i=np.unique(i,return_inverse=True);cache[k]=(u,i.astype('u4'))
    return cache[k]
for n in J['nodes']:
    if 'mesh' not in n:continue
    R=np.array(n['matrix'],'f8').reshape(4,4).T if 'matrix' in n else np.eye(4)
    for p in J['meshes'][n['mesh']]['primitives']:
        if 'material' not in p:continue
        mt=J['materials'][p['material']];v=mt.get('extras',{}).get('vmat',{});sh=v.get('ShaderName','')
        if any(x in v.get('Name',mt['name']) or x in sh for x in PULA):continue
        u,i=geo(p);A=p['attributes'];P=acc(A['POSITION'])[u].astype('f8');P=(P@R[:3,:3].T+R[:3,3])/.0254;P=P[:,[2,0,1]].astype('f4')
        N=acc(A['NORMAL'])[u].astype('f8')@R[:3,:3].T;N=N[:,[2,0,1]];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if np.linalg.det(R[:3,:3])<0:i=i.reshape(-1,3)[:,::-1].ravel()
        U=acc(A['TEXCOORD_0'])[u].astype('f8');U-=np.floor(U.mean(0));tri0+=len(i)//3
        L=None
        for k in(('TEXCOORD_2','TEXCOORD_1') if 'TEXCOORD_2' in A else ('TEXCOORD_1',)):
            if k in A:
                q=acc(A[k])[u]
                if q.min()>=-1e-3 and q.max()<=1.001 and np.ptp(q,0).max()>1e-6:L=q;break
        B=acc(A['_TEXCOORD_4'])[u][:,0] if '_TEXCOORD_4' in A else np.zeros(len(u))
        c=mt.get('pbrMetallicRoughness',{});tint=np.array(c.get('baseColorFactor',[1,1,1,1]))[:3];nome=v.get('Name',mt['name'])
        if nome not in mats:mats[nome]=(len(mats),mt,v)
        d=piso.query(P[::max(1,len(P)//12)])[0].min();FZ=dict(de_ancient=2.6,de_train=2.,de_overpass=1.7,de_anubis=1.4).get(M,1);e=0 if 'lightmapped' in sh and d<3000 else .5*FZ if d<700 else 2*FZ*FZ if d<2200 else 9*FZ*FZ
        if e and len(i)>90:
            o=np.zeros(len(i),'u4');er=np.zeros(1,'f4');W=np.ascontiguousarray(P);k=mo.simplify(o,np.ascontiguousarray(i,'u4'),W,target_index_count=0,target_error=e,options=mo.SIMPLIFY_ERROR_ABSOLUTE if hasattr(mo,'SIMPLIFY_ERROR_ABSOLUTE') else 4);i=o[:k]
            if not len(i):continue
            u2,i=np.unique(i,return_inverse=True);P,N,U,B=P[u2],N[u2],U[u2],B[u2];L=L[u2] if L is not None else None
        G.append((mats[nome][0],P,N,U,L,B,tint,i.astype('u4')))
print('tri',tri0,'->',sum(len(g[7]) for g in G)//3,'vert',sum(len(g[1]) for g in G),'mat',len(mats),flush=True)
import pickle;pickle.dump((mats,G),open(f'{M}.pk','wb'))
