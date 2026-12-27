from clip import *;from quer import A,S;import time
R='/root/arm/raw/';t=time.time()
def f(p):
    try:return p,ler(R+p)
    except Exception as e:return p,repr(e)
with ThreadPoolExecutor(4) as e:C=dict(e.map(f,A))
E_={p.split('/')[-1][:-10]:esqueleto(R+p) for p in S if tem(p)} if 0 else {}
from pak import tem
for p in S:
    if tem(p):E_[p.split('/')[-1][:-10]]=esqueleto(R+p)
print(len(C),[(k,v) for k,v in C.items() if isinstance(v,str)][:5],time.time()-t);pickle.dump((C,E_),open('clipes.pk','wb'))
