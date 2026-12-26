# tinta do modelo por vértice: 1 + (tinta-1) * máscara do material, medida em 16 pontos de cada triângulo vizinho
import json,os,numpy as np,cv2
_r=np.random.default_rng(1).random((16,2));_r=np.where(_r.sum(1,keepdims=True)>1,1-_r,_r);BC=np.c_[1-_r.sum(1),_r].astype('f4')
def aplica(M,mats,G):
    R=json.load(open(f'{M}.mapa'));ks=list(mats);C={};O=[]
    for g in G:
        k=ks[g[0]];t=np.array(g[6],'f4');b=g[5]
        if M=='de_ancient' and 'moss' in k:b=b*.5 # no jogo o musgo sai em manchas; aqui a cor é média
        if k not in R or np.abs(t-1).max()<.02:O.append((*g[:5],b,t,*g[7:]));continue
        f,ch,c,br=R[k]
        if k not in C:
            x=cv2.imread(f,cv2.IMREAD_UNCHANGED);x=x if x.ndim==3 else np.repeat(x[...,None],3,2);x=(x[...,2-ch]/(65535. if x.dtype==np.uint16 else 255.)).astype('f4');x=np.clip(((x-.5)*c+.5)*br,0,1);C[k]=cv2.resize(x,(min(512,x.shape[1]),min(512,x.shape[0])),interpolation=cv2.INTER_AREA)
        x=C[k];I=g[7].reshape(-1,3);U=np.asarray(g[3],'f4')[I];P=g[1][I];a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)+1e-6
        q=np.einsum('sk,tkd->tsd',BC,U);q-=np.floor(q);m=x[np.minimum((q[...,1]*x.shape[0]).astype(int),x.shape[0]-1),np.minimum((q[...,0]*x.shape[1]).astype(int),x.shape[1]-1)].mean(1)
        n=len(g[1]);w=np.zeros(n);s=np.zeros(n)
        for j in range(3):w+=np.bincount(I[:,j],a,n);s+=np.bincount(I[:,j],a*m,n)
        m=np.round(s/np.maximum(w,1e-9)*32)/32;O.append((*g[:5],b,(1+(t-1)*m[:,None]).astype('f4'),*g[7:]))
    return O
