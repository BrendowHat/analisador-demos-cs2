import json,numpy as np,collections
A=json.load(open('/tmp/med/f.json'));E={m:json.load(open(f'/tmp/med/{m}.json')) for m in('de_dust2','de_ancient','de_cache')}
for k,q in(('flash','fl'),('he','he')):
    R=collections.Counter();S=[]
    for a in A:
        if a['k']!=k:continue
        T=np.array(a['tj'],float);C=np.array(a['c'],float).reshape(-1,3);ev=np.array([e['q'] for e in E[a['mp']][q]]);d=np.linalg.norm(ev-T[-1,1:4],axis=1);i=d.argmin()
        if d[i]>60:R['sem']+=1;continue
        v=np.linalg.norm(C[-1]-C[-2])
        if v<3:R['parada']+=1;continue
        dd=np.linalg.norm(C-ev[i],axis=1);j=dd.argmin()
        R[(len(C)-1-j)]+=1;S.append(dd[j]);
    print(k,R,'dist',np.percentile(S,[50,75]).round(2))
