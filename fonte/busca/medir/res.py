import json,numpy as np,collections
A=json.load(open('/tmp/med/f.json'))
def q1(M):
    v=np.diff(M,axis=0)*64
    for i in range(1,len(v)):
        d=v[i]-v[i-1];d[2]+=5
        if np.linalg.norm(d)>12:return i
    return len(v)
G=collections.defaultdict(list)
for a in A:
    T=np.array(a['tj'],float)
    if (np.diff(T[:,0])!=1).any():continue
    T=T[:,1:4];C=np.array(a['c'],float).reshape(-1,3)[1:];n=min(q1(T),q1(C),len(C),len(T))-1
    if n<12:continue
    f=a['q'];y=np.radians(f[5]);F=np.array([np.cos(y),np.sin(y)]);S=np.array([-np.sin(y),np.cos(y)]);d=C[:n]-T[:n];t=np.arange(n)/64
    # residuo: posicao inicial, velocidade
    p=[np.polyfit(t,x,1) for x in(d[:,:2]@F,d[:,:2]@S,d[:,2])]
    G[(a['t'],round(a['ts'],1) if a['ts'] in(0,.5,1) else 'meio')].append([p[0][1],p[0][0],p[1][1],p[1][0],p[2][1],p[2][0],f[4],n,d[n-1,2],np.polyfit(t,d[:,2],2)[0]])
print('jeito forca n | p0 frente vfrente p0lado vlado p0z vz | curv z')
for k in sorted(G,key=str):
    M=np.array(G[k]);print(k,len(M),np.median(M,0).round(3).tolist(),'iqr vz',np.percentile(M[:,5],[25,75]).round(2),'vf',np.percentile(M[:,1],[25,75]).round(2))
    if len(M)>25:
        for lo,hi in((-90,-45),(-45,-25),(-25,-10),(-10,10),(10,60)):
            m=(M[:,6]>lo)&(M[:,6]<=hi)
            if m.sum()>3:print('   pitch',lo,hi,m.sum(),np.median(M[m],0).round(3).tolist())
