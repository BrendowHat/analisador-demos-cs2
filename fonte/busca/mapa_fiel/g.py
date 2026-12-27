import json,numpy as np,collections,sys
def abre(p):
    q=p+'n0.gltf' if p.endswith('/') else p;p=q.rsplit('/',1)[0]+'/';J=json.load(open(q));B=np.memmap(p+J['buffers'][0]['uri'],dtype='u1',mode='r')
    T={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5120:'i1',5122:'<i2'};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);d=np.dtype(T[a['componentType']]);n=N[a['type']];st=v.get('byteStride') or d.itemsize*n
        if st==d.itemsize*n:r=np.frombuffer(B[o:o+a['count']*st].tobytes(),d).reshape(-1,n)
        else:
            q=np.lib.stride_tricks.as_strided(B[o:],(a['count'],st),(st,1));r=np.frombuffer(np.ascontiguousarray(q[:,:d.itemsize*n]).tobytes(),d).reshape(-1,n)
        if a.get('normalized'):r=r.astype('f4')/np.iinfo(d).max
        return r
    return J,acc
if __name__=='__main__':
    J,acc=abre('d2m/maps/de_dust2/worldnodes/')
    use=collections.Counter(n.get('mesh') for n in J['nodes']);D=collections.defaultdict(lambda:[0,0,collections.Counter(),None,None])
    for i,m in enumerate(J['meshes']):
        for p in m['primitives']:
            if 'material' not in p:continue
            mt=J['materials'][p['material']];v=mt.get('extras',{}).get('vmat',{});q=D[v.get('ShaderName')];q[0]+=J['accessors'][p['indices']]['count']//3*use[i];q[1]+=1;q[2][tuple(k for k in sorted(p['attributes']) if k not in('NORMAL','POSITION','TANGENT'))]+=1;q[3]=p;q[4]=v
    for k,v in sorted(D.items(),key=lambda x:-x[1][0]):
        print('##',k,v[0],v[1],dict(v[2]));print('  ',sorted(v[4].get('TextureParams',{}).items())[:14]);print('  ',{a:b for a,b in v[4].get('IntParams',{}).items()})
        for a in v[3]['attributes']:
            if a not in('NORMAL','POSITION','TANGENT'):x=acc(v[3]['attributes'][a]);print('    ',a,x.shape,x.min(0).round(2),x.max(0).round(2))
