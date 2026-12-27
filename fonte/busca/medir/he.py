import json,numpy as np
L=[]
for m in('dust2','ancient','cache'):
    for h in json.load(open(f'/tmp/med/de_{m}.json'))['he']:
        a=next((q for q in h['P'] if q[7]==h['a']),None)
        for q in h['P']:
            if q[8]<=0 or q[8]>=q[5] or (a and q[7]!=h['a'] and q[6]==a[6]):continue
            L.append([*h['q'],*q[:5],q[8]])
L=np.array(L);print(len(L));d=L[:,:3];p=L[:,3:6];col=L[:,7]>0;y=L[:,8];best=[]
for z in range(20,76,2):
  for zc in(0,18):
    for zq in(0,):
      D=np.linalg.norm(d-p-np.c_[0*z+L[:,6]*0,0*L[:,6],z-zc*L[:,6]],axis=1)
      for s in np.arange(110,122,.5):
        for A in(98,98.5,99):
          v=A*np.exp(-D**2/(2*s*s))*np.where(col,.6,1);e=np.floor(v+1e-6)-y;best.append((np.mean(np.abs(np.clip(e,-6,6))),(np.abs(e)<=1).mean(),z,zc,s,A))
best.sort();print(*best[:8],sep='\n')
