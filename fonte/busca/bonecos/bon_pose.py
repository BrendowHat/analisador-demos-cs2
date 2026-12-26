# modelos do CS2 (glb do Source 2 Viewer) + poses do jogo -> triângulos posados com cor por vértice
import json,struct,re,numpy as np
from PIL import Image
B='/tmp/bon/';T={5126:('<f4',4),5123:('<u2',2),5125:('<u4',4),5121:('u1',1),5122:('<i2',2),5120:('i1',1)};C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack_from('<I',b,12)[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:];s.d=f.rsplit('/',1)[0]+'/'
    def a(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t,w=T[a['componentType']];c=C[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or w*c
        r=np.ndarray((a['count'],c),t,s.b,o,(st,w)).copy()
        return r/{5121:255,5123:65535}[a['componentType']] if a.get('normalized') else r
def quat(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mat(t,q,s=1):
    m=np.eye(4);m[:3,:3]=quat(q)*s;m[:3,3]=t;return m
sk=open(B+'skel.txt').read();NM=re.findall(r'"([^"]+)"',sk[sk.index('m_boneIDs'):sk.index('m_parentIndices')])
PA=[int(v) for v in re.findall(r'-?\d+',sk[sk.index('m_parentIndices')+15:sk.index('m_parentSpaceReferencePose')])]
def pose(n):
    t=open(B+n+'.txt').read();R=[]
    for b in t.split('m_translationRangeX')[1:]:
        s=[float(v) for v in re.findall(r'm_flRangeStart = (-?[\d.e-]+)',b)][:4];q=[float(v) for v in re.search(r'm_constantRotation = \[([^\]]+)',b)[1].split(',')];R.append((s,q))
    return R
def modelo(f):
    g=Glb(f);N=g.j['nodes'];sk=g.j['skins'][0];pai={c:i for i,n in enumerate(N) for c in n.get('children',[])};loc={}
    for i,n in enumerate(N):loc[i]=mat(n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1])) if 'matrix' not in n else np.array(n['matrix']).reshape(4,4).T
    return g,N,sk,pai,loc
def mundo(N,sk,pai,loc,L):
    J=set(sk['joints']);W={}
    def w(i):
        if i not in W:
            m=L.get(i,loc[i]);p=pai.get(i);W[i]=(w(p) if p in J else np.eye(4))@m
        return W[i]
    return [w(i) for i in sk['joints']]
if __name__=='__main__':
    print(len(NM),len(PA))
    for m in('ctm_sas','tm_phoenix'):
        g,N,s,pai,loc=modelo(f'{B}out/agents/models/{m}/{m}.glb');J=[N[i]['name'] for i in s['joints']]
        print(m,'raiz',N[0]);print('sem par',[n for n in J if n not in NM],'faltam',[n for n in NM if n not in J])
        ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);W=mundo(N,s,pai,loc,{})
        print('erro bind',max(np.abs(w@i-np.eye(4)).max() for w,i in zip(W,ib)))
    for m in('ak47/weapon_rif_ak47','m4a4/weapon_rif_m4a4'):
        g,N,s,pai,loc=modelo(f'{B}out/weapons/models/{m}.glb');print(m,[(n['name'],n.get('translation'),n.get('rotation')) for n in N]);p=g.a(g.j['meshes'][0]['primitives'][0]['attributes']['POSITION']);print(p.min(0),p.max(0))
