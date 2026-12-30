# receitas de todas as pinturas, com o nome curto das imagens -> /root/w/sk/lista.json
import json,hashlib,os
R=json.load(open('/root/w/rec.json'));O='/root/w/sk/';nome=lambda t:hashlib.md5(t.encode()).hexdigest()[:9]
A=json.load(open(O+'lista.json'));print({k:(v if not isinstance(v,dict) else len(v)) for k,v in A.items()},list(R)[:3] if isinstance(R,dict) else '')
k={}
for i,r in R.items():
    q=dict(r)
    if 't' in r:q['t']={a:nome(t)+('~' if a in('pat','ov') and os.path.exists(O+'t/'+nome(t)+'_a.webp') else '') for a,t in r['t'].items()}
    k[i]=q
d=[i for i in k if json.dumps(k[i],sort_keys=True).replace('~','')!=json.dumps(A['k'].get(i),sort_keys=True).replace('~','')];print('diferentes',len(d),d[:3],d and (k[d[0]],A['k'].get(d[0])))
if not d:
    A['k']=k;open(O+'lista.json','w').write(json.dumps(A,separators=(',',':')));print('ok',sum('~' in json.dumps(x) for x in k.values()))
