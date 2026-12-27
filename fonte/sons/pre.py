import json,re,collections;from pak import *;from sel import *
H=open('/home/user/analisador-demos-cs2/lineups.html',encoding='utf8').read();D=json.load(open('chao_bruto.json'));i=H.index('"lug":');k=H.rfind('{"de_',0,i);LUG=json.JSONDecoder().raw_decode(H[k:])[0]
VM={}
for q in F:
    if q.endswith('.vmat_c'):VM.setdefault(q.split('/')[-1][:-7].lower(),q)
from chao import NAO
al=collections.Counter()
for m,d in D.items():
    L=[l[1:7] for l in LUG['de_'+m]['lug']]+[[*n[:3],*n[:3]] for n in LUG['de_'+m]['nasc']];x0,y0=min(b[0] for b in L)-64,min(b[1] for b in L)-64;x1,y1=max(b[3] for b in L)+64,max(b[4] for b in L)+64
    for q,v in d['cel']:
        x,y=map(int,q.split(','));X,Y=x*32+16,y*32+16
        if x0<X<x1 and y0<Y<y1:
            for z,mt in v:al[d['mat'][mt]]+=1
al={n:q for n,q in al.items() if not re.search(NAO,n.lower())};tot=sum(al.values())
sp=paks(set(a+'_c' for n in fecha(AV+list(usados(ARMA)))for a in arqs(n))|{q for q in F if q.startswith('sounds/player/footsteps/') or q.startswith('sounds/player/land')});S=set(sp)
pk=collections.Counter();ok=0
for n,q in al.items():
    a=F[VM[n.lower()]][0]
    if tem(VM[n.lower()]) or a in S:ok+=q
    else:pk[a]+=q
print(len(S),sorted(S),tot,ok);c=ok
for a,q in pk.most_common(40):c+=q;print(a,round(c/tot,3),end=' | ')
