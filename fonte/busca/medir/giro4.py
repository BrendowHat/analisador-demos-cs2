import numpy as np,json
src=open('giro3.py').read();exec(src[:src.index("# taxa no corpo")])
X=[];Y=[];G=[]
for m,t,q in res:
    R=[M(x[1]) for x in q];n=len(q)
    for i in range(4,n-5):
        if q[i][2]==q[i-1][2]:continue
        if any(q[j][2]!=q[j-1][2] for j in range(i-3,i+5) if j!=i) or any(q[j+1][0]-q[j][0]!=1 for j in range(i-4,i+4)):continue
        f=lambda j:(lambda a,v:np.radians(a)*64*v)(*ax(R[j+1]@R[j].T));V=lambda j:(np.array(q[j+1][4])-np.array(q[j][4]))*64
        vi=V(i-3);vo=V(i+2);vi[2]-=10;vo[2]+=5*2.5;nn=vi-vo/.45;L=np.linalg.norm(nn)
        if L<60:continue
        nn=-nn/L;wi=f(i-3);wo=f(i+1);
        if nn[2]>.98:nn=np.array([0,0,1.])
        X.append((np.cross(nn,vi),np.cross(nn,vo),wi,nn*(wi@nn)));Y.append(wo);G.append((t,L,nn))
X=np.array(X);Y=np.array(Y);print(len(Y))
A=X.transpose(0,2,1).reshape(-1,4);y=Y.reshape(-1)
from itertools import combinations
for c in([0],[1],[0,2],[0,2,3],[0,1,2,3]):
    s,*_=np.linalg.lstsq(A[:,c],y,rcond=None);w=np.ones(len(y))
    for _ in range(20):
        r=np.abs(A[:,c]@s-y);w=1/np.sqrt(1+r);s,*_=np.linalg.lstsq(A[:,c]*w[:,None],y*w,rcond=None)
    r=np.linalg.norm((A[:,c]@s-y).reshape(-1,3),axis=1);print(c,s.round(4),'erro mediano',np.median(r).round(2),'de',np.median(np.linalg.norm(Y,axis=1)).round(1))
# rotação inicial x vista
F=json.load(open('/tmp/med/f.json'));idx={}
for a in F:idx.setdefault((a['mp'][3:],int(a['tj'][0][0])),[]).append(a)
E=[];ps=[]
for m,t,q in res:
    for a in idx.get((m,q[0][0]),[])+idx.get((m,q[0][0]+1),[])+idx.get((m,q[0][0]-1),[]):
        if np.linalg.norm(np.array(a['tj'][0][1:4])-q[0][4])<60:
            p,y=a['q'][4],a['q'][5];pp=p-(90-abs(p))*10/90
            E.append(M([pp,y,0]).T@M(q[0][1]));ps.append((p,pp,q[0][1][0],q[0][1][2],q[0][1][1]-y));break
E=np.array(E);print(len(E));
if len(E):print(np.median(E,0).round(3),'dp',np.abs(E-np.median(E,0)).max((1,2)).__class__,np.percentile(np.abs(E-np.median(E,0)).max((1,2)),[50,90]).round(4));print(np.round(ps[:8],2))
print('=====');X=np.array(X);T=np.array([g[0][1:8] for g in G]);N=np.array([g[2] for g in G])
c=X[:,0];w=Y;cw=(c*w).sum(1)/(np.linalg.norm(c,axis=1)*np.linalg.norm(w,axis=1)+1e-9);k=(c*w).sum(1)/(c*c).sum(1)
for t in np.unique(T):
    for nm,s in(('chao',N[:,2]>.98),('parede',np.abs(N[:,2])<.1)):
        q=(T==t)&s
        if q.sum()<3:continue
        print(t,nm,q.sum(),'cos',np.percentile(cw[q],[10,25,50,75]).round(2),'k',np.percentile(k[q],[5,25,50,75,95]).round(3))
# razão wo/wi nos quiques de chão, com velocidade relativa no contato
q=(N[:,2]>.98)&(T=='Flashba');I=np.where(q)[0][:14]
for i in I:print('n x v_in',c[i].round(),'n x v_out',X[i,1].round(),'w_in',X[i,2].round(1),'w_out',w[i].round(1),'L',round(G[i][1]))
print('#####')
VI=[];
# velocidade de entrada: n x v_in dá a parte tangente; a normal vem de L
vt=np.linalg.norm(c,axis=1);L=np.array([g[1] for g in G]);vn=L/2;W=np.linalg.norm(w,axis=1);sp=np.hypot(vt,vn)
q=cw>.99;print(q.sum())
for nome,z in(('W/sp',W/sp),('k',k),('W/vn',W/vn),('W/(vt*vn/sp)',W*sp/(vt*vn+1e-9)),('W/(vt*sp)*400',W/(vt*sp+1)*400),('W sp/vt^2',W*sp/vt**2)):
    print(nome,np.percentile(z[q],[5,25,50,75,95]).round(3),'cv',round(float(np.std(z[q])/np.mean(z[q])),3))
o=np.argsort(vt[q]/sp[q]);
for i in np.where(q)[0][o][::60]:print('sen',round(vt[i]/sp[i],2),'cos',round(vn[i]/sp[i],2),'sp',round(sp[i]),'vt',round(vt[i]),'vn',round(vn[i]),'W',round(W[i],1),'k',round(k[i],3),T[i],N[i].round(1))
