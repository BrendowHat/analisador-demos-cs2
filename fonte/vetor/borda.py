import numpy as np,cv2
def aneis(al):
    """contorno exato em arestas de pixel, sentido fixo"""
    A=np.pad(al,1);nx={}
    def add(a,b):nx.setdefault(a,[]).append(b)
    H,W=A.shape
    for y,x in zip(*np.nonzero(A)):
        if not A[y-1,x]:add((x,y),(x+1,y))
        if not A[y,x+1]:add((x+1,y),(x+1,y+1))
        if not A[y+1,x]:add((x+1,y+1),(x,y+1))
        if not A[y,x-1]:add((x,y+1),(x,y))
    R=[]
    while nx:
        s=next(iter(nx));p=s;L=[s];d=None
        while True:
            v=nx[p]
            if len(v)>1 and d is not None:
                v.sort(key=lambda q:-((d[0]*(q[1]-p[1])-d[1]*(q[0]-p[0]))))
            q=v.pop(0)
            if not v:del nx[p]
            d=(q[0]-p[0],q[1]-p[1]);p=q
            if p==s:break
            L.append(p)
        P=np.array(L);a=np.roll(P,1,0);b=np.roll(P,-1,0);c=(P-a)[:,0]*(b-P)[:,1]-(P-a)[:,1]*(b-P)[:,0];R.append(P[c!=0]-1)
    return R
def alisa(C,eps=.6):
    """parede reta continua reta e com quina; escadinha de pixel vira diagonal"""
    n=len(C)
    if n<4:return C.astype(float)
    k=0
    while k<len(C) and len(C)>10:
        # calombo de 1 px de altura e até 4 de largura some
        m=len(C);w=C[[(k+j)%m for j in range(4)]];v=np.diff(w,axis=0);t=np.abs(v).sum(1)
        if t[0]==1 and t[2]==1 and t[1]<=4 and (v[0]==-v[2]).all():C=np.delete(C,[(k+j)%m for j in range(4)],0);k=max(0,k-4)
        else:k+=1
    n=len(C);V=np.roll(C,-1,0)-C;l=np.abs(V).sum(1);s=np.sign(V).sum(1);J=2
    # degrau: os dois vizinhos são curtos e andam para o mesmo lado, e o trecho seguinte segue a mesma direção
    dup=np.array([l[i]<=14 and l[i-1]<=J and l[(i+1)%n]<=J and s[i-1]==s[(i+1)%n] and (s[i-2]==s[i] or s[(i+2)%n]==s[i]) for i in range(n)])
    mole=(l<=J)|dup
    for i in range(n):
        if mole[i]:continue
        for a in(-1,1):
            j=(i+a)%n;k=(i+2*a)%n
            if l[j]<=J and s[k]==s[i] and (dup[k] and l[i]<=1.7*max(l[k],2)):mole[i]=True
    # degrau solto entre duas paredes longas fica como está
    for i in range(n):
        if l[i]<=J and not mole[i-1] and not mole[(i+1)%n]:mole[i]=False
    if mole.all():
        M=C+V/2;return cv2.approxPolyDP(M.astype(np.float32).reshape(-1,1,2),eps,True).reshape(-1,2).astype(float)
    i0=int(np.nonzero(~mole)[0][0]);out=[];i=0
    while i<n:
        k=(i0+i)%n
        if not mole[k]:
            out+=[C[k].astype(float),C[(k+1)%n].astype(float)];i+=1;continue
        S=[C[k].astype(float)]
        while i<n and mole[(i0+i)%n]:k=(i0+i)%n;S.append(C[k]+V[k]/2.);i+=1
        S.append(C[(i0+i)%n].astype(float))
        if len(S)>4:S=[S[0]]+S[1:-1]+[S[-1]]
        Q=cv2.approxPolyDP(np.array(S,np.float32).reshape(-1,1,2),eps,False).reshape(-1,2);out+=[q.astype(float) for q in Q]
    r=[out[0]]
    for p in out[1:]:
        if np.abs(p-r[-1]).max()>.01:r.append(p)
    if np.abs(r[0]-r[-1]).max()<.01:r.pop()
    return np.array(r)
def silhueta(al,amin=8):
    d=''
    for C in aneis(al):
        x,y=C.T;A=abs(np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y))/2
        if A<amin:continue
        p=np.round(alisa(C),2)
        if len(p)>2:d+='M'+'L'.join(f'{a:g} {b:g}' for a,b in p)+'Z'
    return d
