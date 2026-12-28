import re,ctypes,sys,os,io,struct,json,gzip,collections,numpy as np,meshoptimizer as mo,OpenEXR,cv2
from scipy.spatial import cKDTree
from PIL import Image
from g import abre
from meshoptimizer._loader import lib as _l
_c=ctypes;_l.meshopt_simplifyWithAttributes.argtypes=[_c.POINTER(_c.c_uint),_c.POINTER(_c.c_uint),_c.c_size_t,_c.POINTER(_c.c_float),_c.c_size_t,_c.c_size_t,_c.POINTER(_c.c_float),_c.c_size_t,_c.POINTER(_c.c_float),_c.c_size_t,_c.POINTER(_c.c_ubyte),_c.c_size_t,_c.c_float,_c.c_uint,_c.POINTER(_c.c_float)];_l.meshopt_simplifyWithAttributes.restype=_c.c_size_t
M=sys.argv[1];os.chdir('/root/vis');D=f'{M}x/maps/{M}/worldnodes/' if M!='de_dust2' else 'd2m/maps/de_dust2/worldnodes/';J,acc=abre(D)
PULA=('toolssolidblocklight','black_simple','csgo_effects','toolsnodraw','toolsskybox','materials/tools/')
cel=np.fromfile(f'/root/g3d/m/{M}.cel','<f4').reshape(-1,3) if os.path.exists(f'/root/g3d/m/{M}.cel') else None
b=np.fromfile(f'/root/g3d/m/{M}.bin','u1');b=b[:len(b)//40*40].reshape(-1,40);piso=cKDTree(np.frombuffer(b[:,:36].tobytes(),'<f4').reshape(-1,3,3).mean(1)[::3]) if cel is None else cKDTree(cel)
mats={};G=[];tri0=0;cache={}
def geo(p):
    k=(p['indices'],p['attributes']['POSITION'])
    if k not in cache:
        i=acc(p['indices'])[:,0].astype('u4');u,i=np.unique(i,return_inverse=True);cache[k]=(u,i.astype('u4'))
    return cache[k]
# a malha fixa e, depois, os objetos soltos do mapa, cada um com seu modelo, lugar e tinta
def nos(J):
    def loc(n):
        if 'matrix' in n:return np.array(n['matrix'],'f8').reshape(4,4).T
        T=np.eye(4)
        if 'rotation' in n:x,y,z,w=n['rotation'];T[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
        if 'scale' in n:T[:3,:3]=T[:3,:3]@np.diag(n['scale'])
        if 'translation' in n:T[:3,3]=n['translation']
        return T
    pai={c:i for i,n in enumerate(J['nodes']) for c in n.get('children',[])};R=[]
    for i,n in enumerate(J['nodes']):
        if 'mesh' not in n:continue
        T=loc(n);k=i
        while k in pai:k=pai[k];T=loc(J['nodes'][k])@T
        R.append((n,np.eye(4) if 'skin' in n else T))
    return R
import objetos
def fila():
    global J,acc,cache
    for n in J['nodes']:
        if 'mesh' in n:yield n,np.array(n['matrix'],'f8').reshape(4,4).T if 'matrix' in n else np.eye(4),None
    ab={};sem=0
    for o in objetos.lista(M)[0]:
        f=next((q for q in('obj/mapa/'+o['m'][:-5]+'.gltf','obj/pak/'+o['m'][:-5]+'.gltf') if os.path.exists(q)),None)
        if not f:sem+=1;continue
        if f not in ab:ab[f]=(*abre('/root/vis/'+f),{}) if json.load(open(f)).get('buffers') else None
        if ab[f] is None:continue
        J,acc,cache=ab[f]
        for n,T in nos(J):yield n,T,o
    print('objetos sem modelo',sem)
for n,R,OB in fila():
    for p in J['meshes'][n['mesh']]['primitives']:
        if 'material' not in p:continue
        mt=J['materials'][p['material']];v=mt.get('extras',{}).get('vmat',{});sh=v.get('ShaderName','')
        if any(x in v.get('Name',mt['name']) or x in sh for x in PULA):continue
        u,i=geo(p);A=p['attributes'];P=acc(A['POSITION'])[u].astype('f8');P=(P@R[:3,:3].T+R[:3,3])/.0254;P=P[:,[2,0,1]].astype('f4')
        N=acc(A['NORMAL'])[u].astype('f8')@R[:3,:3].T;N=N[:,[2,0,1]];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if OB is not None:P=(P@OB['A'].T+OB['o']).astype('f4');N=N@np.linalg.inv(OB['A']);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if np.linalg.det(R[:3,:3])<0:i=i.reshape(-1,3)[:,::-1].ravel()
        U=acc(A['TEXCOORD_0'])[u].astype('f8');U-=np.floor(U.mean(0)) if np.abs(U).max()>30 or not any('TexCoordScale' in k and x!=[1,1] and [round(c)==c for c in x[:2]]!=[True,True] for k,x in v.get('VectorParams',{}).items()) else 0;tri0+=len(i)//3
        L=None
        for k in(('TEXCOORD_2','TEXCOORD_1') if 'TEXCOORD_2' in A else ('TEXCOORD_1',)):
            if k in A:
                q=acc(A[k])[u]
                # luz do mapa: passo de 1/65535 e teto de 0,875. Fora disso é coordenada comum, e a peça usa as sondas
                if q.min()>=-1e-3 and q.max()<=.8752 and np.ptp(q,0).max()>1e-6 and np.abs(q.astype('f8')*65535-np.round(q.astype('f8')*65535)).max()<=.05:L=q;break
        B=acc(A['_TEXCOORD_4'])[u][:,:2] if '_TEXCOORD_4' in A else np.zeros((len(u),2));VA=acc(A['COLOR_0'])[u][:,3] if 'COLOR_0' in A and 'overlay' in sh else None
        c=mt.get('pbrMetallicRoughness',{});tint=np.array(c.get('baseColorFactor',[1,1,1,1]))[:3]*(1 if OB is None else np.where(OB['cor']<=.04045,OB['cor']/12.92,((OB['cor']+.055)/1.055)**2.4));L=L if OB is None else None;nome=v.get('Name',mt['name'])
        if nome not in mats:mats[nome]=(len(mats),mt,v)
        d=piso.query(P[::max(1,len(P)//12)])[0].min();FZ=dict(de_ancient=2.6,de_inferno=2,de_train=1.8,de_overpass=1.3).get(M,1)
        # erro máximo em unidades do jogo: peças finas (tábua, chapa) somem se passar da espessura delas
        e=0 if 'lightmapped' in sh and d<3000 or M=='de_mirage' and d<2200 else .12*FZ if d<160 else .22*FZ if d<700 else .8*FZ if d<2200 else 6*FZ
        if e and M in('de_ancient','de_inferno','de_train') and re.search('brick|stone|trunk|roof|rock|leaves|foliage|bush|cypress|fern|stair|trims?_|debris|cloth|trike',nome):e=max(e,1.1 if d<700 else 2.5)
        if e and len(i)>60:
            o=np.zeros(len(i),'u4');W=np.ascontiguousarray(P);At=np.ascontiguousarray(np.c_[N,U*2].astype('f4'));k=mo.simplify_with_attributes(o,np.ascontiguousarray(i,'u4'),W,At,np.array([1,1,1,1,1],'f4')*(e*.35),target_index_count=0,target_error=e,options=mo.SIMPLIFY_ERROR_ABSOLUTE);i=o[:k]
            if not len(i):continue
            u2,i=np.unique(i,return_inverse=True);P,N,U,B=P[u2],N[u2],U[u2],B[u2];VA=VA[u2] if VA is not None else None;L=L[u2] if L is not None else None
        if not len(i):continue
        G.append((mats[nome][0],P,N,U,L,B,tint,i.astype('u4'),VA))
print('tri',tri0,'->',sum(len(g[7]) for g in G)//3,'vert',sum(len(g[1]) for g in G),'mat',len(mats),flush=True)

