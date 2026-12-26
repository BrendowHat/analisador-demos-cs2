import json,numpy as np,collections
A=json.load(open('/tmp/med/f.json'));R=collections.Counter();L=[]
for a in A:
    T=np.array(a['tj'],float);C=np.array(a['c'],float).reshape(-1,3);t0=T[0,0]
    # alinhamento fino: desloca de -2..2 passos nos 8 primeiros
    best=min(range(-1,4),key=lambda s:np.abs(np.array([C[min(len(C)-1,int(T[i,0]-t0)+s)]-T[i,1:4] for i in range(1,8)])).sum())
    D=[];
    for i in range(len(T)):
        k=int(T[i,0]-t0)+best
        if k<0 or k>=len(C):continue
        D.append((k,np.linalg.norm(C[k]-T[i,1:4]),i))
    fim=np.linalg.norm(C[-1]-T[-1,1:4]);d0=D[min(6,len(D)-1)][1]
    f=next((x for x in D if x[1]>4),None)
    a['s']=best;a['fim']=fim;a['d0']=d0;a['f']=f
    R[best]+=1
    if f and fim>30:
        i=f[2];v=lambda M,i:(M[min(i+1,len(M)-1)]-M[max(0,min(i,len(M)-2))])
        L.append((a['mp'],a['k'],a['t'],a['ts'],round(fim),'tick',f[0],'de',len(C),'d0',round(d0,1),'pos',T[i,1:4].round().tolist(),'sim',C[f[0]].round().tolist(),'vreal',(v(T[:,1:4],i)*64).round().tolist(),'vantes',(v(T[:,1:4],max(0,i-4))*64).round().tolist(),'vsim',(v(C,f[0])*64).round().tolist()))
print(R)
for s in(0,1,2):
    e=[x['fim'] for x in A if x['s']==s]
sem=[a for a in A if not a['f']];print('nunca separa mais de 4u:',len(sem),'de',len(A));print('fim desses',np.percentile([a['fim'] for a in sem],[50,90,99]).round(1), 'dt fim', collections.Counter(len(a['c'])//3-1-a['s']-int(a['tj'][-1][0]-a['tj'][0][0]) for a in sem).most_common(6))
print('erro inicial',np.percentile([a['d0'] for a in A],[50,75,90,95]).round(2));print(len(L))
for l in sorted(L,key=lambda x:(x[0],x[6])):print(*l)
