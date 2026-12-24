import numpy as np,cv2
from scipy import ndimage as nd
from skimage.morphology import skeletonize
COR={'v':np.array([40,200,70.]),'l':np.array([255,110,30.])}
def zonas(rgb,al,semL=False):
    """acha as linhas das bases (verde) e dos bombs (laranja), devolve polilinhas e a imagem sem elas"""
    i=nd.distance_transform_edt(~al,return_distances=False,return_indices=True);C=rgb[i[0],i[1]].astype(np.float32);med=cv2.merge([cv2.medianBlur(C[...,j].round().clip(0,255).astype(np.uint8),25) for j in range(3)]).astype(np.float32)
    D=C-med;r,g,b=D[...,0],D[...,1],D[...,2];R,G,B=C[...,0],C[...,1],C[...,2];esc=max(1,np.percentile(rgb[al].max(1),80)/90)
    ver=np.minimum(g-r,g-b)*(G>R*1.12)*(G>B*1.12);lar=np.minimum(r-b,(r-g)*1.6)*(R>G*1.12)*(R>B*1.5)
    out=rgb.copy();Z=[]
    for nome,S in(('v',ver),('l',lar)):
        if nome=='l' and semL:continue
        T=9;M=(S>T)&al&(S>.52*cv2.dilate(S.astype(np.float32),np.ones((9,9),np.uint8)));q,n=nd.label(M,np.ones((3,3)));
        if not n:continue
        dt=cv2.distanceTransform(np.pad(M,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];ok=np.zeros(n+1,bool)
        for k,s in enumerate(nd.find_objects(q),1):
            m=q[s]==k;sk=skeletonize(m);c=sk.sum();w=m.sum()/max(1,c);h,l=m.shape
            if c>=(40 if nome=='l' else 18) and max(h,l)>=12 and w<7.5 and dt[s][m].max()<6.5 and S[s][m].max()>22:ok[k]=True
        # pedaços menores alinhados com uma linha boa também contam
        if not ok.any():continue
        M2=ok[q];perto=cv2.dilate(M2.astype(np.uint8),np.ones((41,41),np.uint8))>0
        for k,s in enumerate(nd.find_objects(q),1):
            if ok[k]:continue
            m=q[s]==k;sk=skeletonize(m).sum()
            if sk>=5 and m.sum()/sk<5 and perto[s][m].any() and S[s][m].max()>22:ok[k]=True
        M=ok[q];pico=np.where(M,S,0);d=nd.distance_transform_edt(~M);H=(d<9)&al&(S>1.2)|(d<2.1)&al
        out[H]=med[H]
        mx=cv2.dilate(pico.astype(np.float32),np.ones((7,7),np.uint8));core=M&(pico>mx*.6)
        up=cv2.GaussianBlur(cv2.resize(core.astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_LINEAR),(0,0),2.5)>.42
        for P in linhas(skeletonize(up)):
            P=(P+.5)/4
            if np.hypot(*np.diff(P,axis=0).T).sum()<4:continue
            Z.append((nome,ajeita(P)))
    return out,Z
def linhas(sk):
    pts={(int(y),int(x)) for y,x in zip(*np.nonzero(sk))};viz=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if(a or b)and(p[0]+a,p[1]+b)in pts];L=[]
    def segue(p):
        c=[p];pts.discard(p)
        while True:
            v=viz(c[-1])
            if not v:return c
            if len(c)>1:
                a=c[max(0,len(c)-6)];di=(c[-1][0]-a[0],c[-1][1]-a[1]);v.sort(key=lambda z:-((z[0]-c[-1][0])*di[0]+(z[1]-c[-1][1])*di[1]))
            c.append(v[0]);[pts.discard(z) for z in v]
    while pts:
        p=next((q for q in pts if len(viz(q))==1),None) or next(iter(pts));a=segue(p);b=segue(p) if viz(p) else [p];c=b[::-1][:-1]+a
        if len(c)>8:L.append(np.array([(x,y) for y,x in c],float))
    return L
def ajeita(P):
    fech=np.hypot(*(P[0]-P[-1]))<3
    r=cv2.approxPolyDP(P.astype(np.float32).reshape(-1,1,2),.9,False).reshape(-1,2).astype(float)
    for i in range(len(r)-1):
        a,b=r[i],r[i+1];d=np.abs(a-b)
        for j in(0,1):
            if d[j]<1.6 and d[1-j]>6:m=(a[j]+b[j])/2;r[i][j]=m;r[i+1][j]=m
    if fech:r=np.r_[r[:-1],r[:1]]
    return r
