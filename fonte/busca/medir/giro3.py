import numpy as np
src=open('giro2.py').read();exec(src[:src.index("for t in S:")])
res=pickle.load(open('giro.pk','rb'))
# taxa no corpo por tick
B=[];Q0=[]
for m,t,q in res:
    if any(q[i+1][0]-q[i][0]!=1 for i in range(min(100,len(q)-1))):continue
    n=next((i for i,x in enumerate(q) if x[2]>0),len(q));R=[M(x[1]) for x in q]
    w=np.full((200,3),np.nan)
    for i in range(min(n-2,200)):
        a,v=ax(R[i].T@R[i+1]);w[i]=a*64*v
    B.append(w);Q0.append((q[0][1],q[0][3],t))
B=np.array(B);md=np.nanmedian(B,0);sd=np.nanpercentile(np.abs(B-md),90,axis=0)
for i in(0,1,2,3,5,8,12,16,24,32,48,64,90,120):print(i,md[i].round(1),'desvio p90',sd[i].round(1),'n',np.isfinite(B[:,i,0]).sum())
print('ângulos iniciais (pitch,yaw,roll) x direção da velocidade');
for a,v,t in Q0[:14]:
    y=np.degrees(np.arctan2(v[1],v[0]));e=np.degrees(np.arctan2(v[2],np.hypot(v[0],v[1])));print(t[1:8],np.round(a,1),'yaw vel',round(y,1),'elev vel',round(e,1))
# depois dos quiques
print('quiques');k=0
for m,t,q in res:
    R=[M(x[1]) for x in q];n=len(q)
    b=[i for i in range(1,n) if q[i][2]!=q[i-1][2]]
    if len(b)<2 or b[0]<10:continue
    o=[]
    for i in b[:5]:
        f=lambda j:(lambda a,v:(a*64*v).round())(*ax(R[j+1]@R[j].T)) if 0<=j<n-1 else None
        V=lambda j:((np.array(q[j+1][4])-np.array(q[j][4]))*64).round() if 0<=j<n-1 else None
        o.append((i,'w',f(i-2),'->',f(i+2),'v',V(i-3),'->',V(i+2)))
    print(t[1:9],'fim ang',np.round(q[-1][1]).tolist(),n);[print('    ',*x) for x in o];k+=1
    if k>9:break
