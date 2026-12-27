import json,struct,re,numpy as np,glob,sys,os
T={5126:('<f4',4),5123:('<u2',2),5125:('<u4',4),5121:('u1',1),5122:('<i2',2),5120:('i1',1)};C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack_from('<I',b,12)[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:]
    def a(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t,w=T[a['componentType']];c=C[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or w*c
        r=np.ndarray((a['count'],c),t,s.b,o,(st,w)).copy()
        return r/{5121:255,5123:65535}[a['componentType']] if a.get('normalized') else r
F={os.path.basename(f)[:-4]:f for f in glob.glob('/root/arm/glb/**/*.glb',recursive=True)}
