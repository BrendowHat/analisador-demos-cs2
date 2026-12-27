import pickle,numpy as np,json
from collections import Counter
O=pickle.load(open('/root/gr/o.pk','rb'));P=lambda a:(len(a),np.percentile(a,[5,25,50,75,95]).round(3).tolist()) if len(a) else None
V={}
for m,o in O.items():
    g=o['voo']
    for (t,e,s),v in g.groupby(['grenade_type','grenade_entity_id','steamid']):
        # separa reuso do id
        tk=v.tick.values;c=np.where(np.diff(tk)>8)[0];ini=[0,*(c+1)];fim=[*c,len(tk)-1]
        for a,b in zip(ini,fim):V.setdefault(t,[]).append((m,e,tk[a],tk[b],*v.iloc[b][['x','y','z']],*v.iloc[a][['x','y','z']]))
for t,ev in(('CHEGrenadeProjectile','hegrenade_detonate'),('CFlashbangProjectile','flashbang_detonate')):
    r=[]
    for x in V[t]:
        d=O[x[0]][ev];q=d[(d.entityid==x[1])&(d.tick>x[2])&(d.tick<x[2]+300)]
        if len(q):r.append((q.tick.iloc[0]-x[2]))
    print(t,'ticks do 1o quadro ao estouro',Counter(r).most_common(6))
r=[]
for m,o in O.items():
    a,b=o['smokegrenade_detonate'],o['smokegrenade_expired']
    for _,e in a.iterrows():
        q=b[(b.entityid==e.entityid)&(b.tick>e.tick)]
        if len(q):r.append((q.tick.iloc[0]-e.tick)/64)
print('smoke dura',P([v for v in r if v<30]))
r=[]
for m,o in O.items():
    a,b=o['decoy_started'],o['decoy_detonate']
    if a is None:continue
    for _,e in a.iterrows():
        q=b[(b.entityid==e.entityid)&(b.tick>e.tick)]
        if len(q):r.append((q.tick.iloc[0]-e.tick)/64)
print('decoy dura',P([v for v in r if v<30]))
# fogo por tipo
F={m:[json.loads(l) for l in open(f'/root/fogo/{m}.jsonl')] for m in O}
dur={0:[],1:[]};H={0:[],1:[]};par={0:[],1:[]};prim={0:[],1:[]};arm=Counter()
for m,o in O.items():
    tp={}
    for l in F[m]:tp.setdefault(l['e'],[]).append((l['t'],l['tipo']))
    a,b=o['inferno_startburn'],o['inferno_expire'];h=o['hurt'];h=h[h.weapon.isin(['inferno'])]
    for _,e in a.iterrows():
        k=[y for t,y in tp.get(e.entityid,[]) if abs(t-e.tick)<8]
        q=b[(b.entityid==e.entityid)&(b.tick>e.tick)]
        if not k or not len(q):continue
        k=k[0];te=q.tick.iloc[0];dur[k].append((te-e.tick)/64)
        outros=a[(a.tick<te)&(a.tick>e.tick-460)&(a.entityid!=e.entityid)]
        x=h[(h.tick>=e.tick)&(h.tick<=te)&((h.user_X-e.x)**2+(h.user_Y-e.y)**2<230**2)]
        if any((outros.x-e.x)**2+(outros.y-e.y)**2<500**2):continue
        for s,y in x.groupby('user_steamid'):
            y=y.sort_values('tick');L=list(zip((y.tick-e.tick).tolist(),y.dmg_health.tolist(),y.dmg_armor.tolist(),y.health.tolist()));H[k].append(L);par[k]+=np.diff([l[0] for l in L]).tolist()
for k in(0,1):
    print('fogo',k,'dura',P(dur[k]),'intervalo ticks',Counter(par[k]).most_common(6),'seqs',len(H[k]));
    for L in sorted(H[k],key=len)[-9:]:print('   ',[(a,b,c) for a,b,c,d in L][:18])
pickle.dump((V,H),open('/root/gr/v.pk','wb'))
