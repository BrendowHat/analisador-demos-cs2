import json,pickle,numpy as np
from demoparser2 import DemoParser
D='/mnt/user-data/uploads/Documentos/Demos CS2/natus-vincere-vs-furia-';O=pickle.load(open('/root/gr/o.pk','rb'));S=[]
for m,f in(('dust2','m1-dust2'),('ancient','m2-ancient'),('cache','m4-cache')):
    o=O[m];a,b=o['inferno_startburn'],o['inferno_expire'];h=o['hurt'];h=h[h.weapon=='inferno'];F={}
    for l in open(f'/root/fogo/{m}.jsonl'):l=json.loads(l);F.setdefault(l['e'],[]).append(l)
    J=[];tk=set()
    for _,e in a.iterrows():
        q=b[(b.entityid==e.entityid)&(b.tick>e.tick)]
        if not len(q):continue
        te=q.tick.iloc[0];L=[l for l in F.get(e.entityid,[]) if e.tick-6<=l['t']<=te+4]
        if not L:continue
        T=[e.tick+round((.2*k+.02)*64) for k in range(2,40) if e.tick+(.2*k+.02)*64<te];J.append((e,te,L,T));tk|=set(int(t) for t in T)
    C=DemoParser(D+f+'.dem').parse_ticks(['X','Y','Z','health','duck_amount'],ticks=sorted(tk));G={t:g for t,g in C.groupby('tick')}
    for e,te,L,T in J:
        ou=a[(a.tick>e.tick-460)&(a.tick<te)&(a.entityid!=e.entityid)]
        if len(ou) and (np.hypot(ou.x-e.x,ou.y-e.y)<450).any():continue
        for t in T:
            l=[l for l in L if l['t']<=t]
            if not l or t not in G:continue
            P=np.array([p[:3] for p in l[-1]['p'] if p[3]==1])
            if not len(P):continue
            hh=h[(h.tick>=t-1)&(h.tick<=t+1)];hs=set(hh.user_steamid.astype(str))
            for _,r in G[t].iterrows():
                if r.health<=0 and str(r.steamid) not in hs:continue
                d=np.hypot(P[:,0]-r.X,P[:,1]-r.Y);dz=r.Z-P[:,2];i=(d+np.abs(dz)*.3).argmin()
                if len(l[-1]["p"])==1 or d[i]<140 and abs(dz[i])<150:S.append((d[i],dz[i],str(r.steamid) in hs,l[-1]['tipo'],t-e.tick))
S=np.array(S,float);np.save('/root/gr/toca.npy',S);print(len(S),S[:,2].sum())
q=np.abs(S[:,1])<30
for lo in range(0,130,6):
    z=q&(S[:,0]>=lo)&(S[:,0]<lo+6);print(lo,int(z.sum()),round(S[z,2].mean(),2) if z.any() else '-',end=' | ')
print();z=S[:,2]==1;print('dz de quem queimou',np.percentile(S[z,1],[0,5,50,95,100]).round(),'d',np.percentile(S[z,0],[50,90,95,99,100]).round())
