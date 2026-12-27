import json,pickle,numpy as np
O=pickle.load(open('/root/gr/o.pk','rb'));K='CBodyComponentBaseAnimGraph.m_angRotation'
def M(a):
    p,y,r=np.radians(a);cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
    return np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
def ax(R):
    c=np.clip((np.trace(R)-1)/2,-1,1);a=np.degrees(np.arccos(c));v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);n=np.linalg.norm(v);return a,v/n if n>1e-9 else v
res=[]
for m,f in(('dust2','m1-dust2'),('cache','m4-cache')):
    A={}
    for l in open(f'/root/gr/giro_{f}.jsonl'):
        j=json.loads(l)
        if K in j:A[(j['e'],j['t'])]=(j[K],j.get('m_nBounces',0),j.get('m_vInitialVelocity'))
    g=O[m]['voo']
    for (t,e,s),v in g.groupby(['grenade_type','grenade_entity_id','steamid']):
        tk=v.tick.values;P=v[['x','y','z']].values;c=np.where(np.diff(tk)>8)[0];ini=[0,*(c+1)];fim=[*c,len(tk)-1]
        for a,b in zip(ini,fim):
            q=[(int(tk[i]),*A[(e,int(tk[i]))],P[i].tolist()) for i in range(a,b+1) if (e,int(tk[i])) in A]
            if len(q)>10:res.append((m,t,q))
pickle.dump(res,open('/root/gr/giro.pk','wb'));print(len(res))
from collections import defaultdict
S=defaultdict(list)
for m,t,q in res:
    # antes do 1o quique
    n=next((i for i,x in enumerate(q) if x[1]>0),len(q))
    R=[M(x[0]) for x in q]
    if n<14:continue
    w=[];wb=[]
    for i in range(2,min(n-1,40)):
        if q[i+1][0]-q[i][0]!=1:continue
        a,v=ax(R[i+1]@R[i].T);w.append(a*64*v);a,v=ax(R[i].T@R[i+1]);wb.append(a*64*v)
    w=np.array(w);wb=np.array(wb);vv=np.array(q[1][3])-np.array(q[0][3]);S[t].append((q[0][0],q[0][1],w.mean(0),w.std(0),wb.mean(0),wb.std(0),q[0][3-0] if 0 else q[0][2],np.linalg.norm(w,axis=1).mean(),R))
for t in S:
    print('##',t,len(S[t]));
    for s in S[t][:7]:
        y=np.degrees(np.arctan2(s[6][1],s[6][0])) if s[6] else 0;c,k=np.cos(np.radians(y)),np.sin(np.radians(y));w=s[2];wl=[w[0]*c+w[1]*k,-w[0]*k+w[1]*c,w[2]]
        print(' vel',np.round(s[7]),'mundo(frente,esq,cima)',np.round(wl),'dp',np.round(s[3]),'corpo',np.round(s[4]),'dp',np.round(s[5]),'R0 rel',np.round((np.array([[c,k,0],[-k,c,0],[0,0,1]])@s[8][0]).ravel(),1).tolist())
