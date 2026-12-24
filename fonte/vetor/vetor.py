import numpy as np,cv2,sys,json,time,heapq
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import find_contours
U=4
def carrega(m):
    a=np.array(Image.open(f'/root/an/png/{m}.png').convert('RGBA')).astype(np.float32);al=a[...,3]>127;return a[...,:3],al
def une(c,al,tau):
    h,w=al.shape;ix=np.arange(h*w).reshape(h,w)
    dx=np.abs(np.diff(c,axis=1)).max(2)<tau;dx&=al[:,1:]&al[:,:-1];dy=np.abs(np.diff(c,axis=0)).max(2)<tau;dy&=al[1:]&al[:-1]
    I=np.r_[ix[:,:-1][dx],ix[:-1][dy]];J=np.r_[ix[:,1:][dx],ix[1:][dy]]
    n,l=connected_components(coo_matrix((np.ones(len(I),np.uint8),(I,J)),(h*w,h*w)),directed=False);return l.reshape(h,w)
def segmenta(rgb,al,tau=1.7,amin=5):
    c=np.sqrt(rgb/255)*255;h,w=al.shape;l=une(c,al,tau)
    # semente: componente com ao menos um bloco 2x2 inteiro
    b=(l[:-1,:-1]==l[1:,:-1])&(l[:-1,:-1]==l[:-1,1:])&(l[:-1,:-1]==l[1:,1:])&al[:-1,:-1]
    n=l.max()+1;ar=np.bincount(l.ravel(),minlength=n);sem=np.zeros(n,bool);sem[np.unique(l[:-1,:-1][b])]=True;sem&=ar>=amin
    L=np.where(al&sem[l],l+1,0)
    # quem sobrou vai para o vizinho de cor mais parecida
    H=[];tick=0
    def viz(y,x):
        nonlocal tick
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
            Y,X=y+dy,x+dx
            if 0<=Y<h and 0<=X<w and al[Y,X] and L[Y,X]==0:tick+=1;heapq.heappush(H,(float(np.abs(c[Y,X]-c[y,x]).max()),tick,Y,X,L[y,x]))
    bd=nd.binary_dilation((L==0)&al)&(L>0)
    for y,x in zip(*np.nonzero(bd)):viz(y,x)
    while H:
        _,_,y,x,q=heapq.heappop(H)
        if L[y,x]:continue
        L[y,x]=q;viz(y,x)
    # ilhas sem semente
    s=(L==0)&al
    if s.any():q,_=nd.label(s);L[s]=q[s]+L.max()+1
    u,L=np.unique(L,return_inverse=True);L=L.reshape(h,w)
    if u[0]!=0:L+=1
    return funde(c,L)
def funde(c,L,lim=4.2):
    # junta regiões vizinhas cuja fronteira quase não tem degrau (sombra suave partida em faixas)
    for _ in range(6):
        P=[];D=[]
        for ax in(0,1):
            a=np.moveaxis(L,ax,0);k=np.moveaxis(c,ax,0);q=(a[1:-2]!=a[2:-1])&(a[1:-2]>0)&(a[2:-1]>0)
            # degrau além da tendência local, medido 1 px para dentro de cada lado
            d=np.abs(k[3:]-k[:-3]).max(2)[q];p=np.c_[a[1:-2][q],a[2:-1][q]];p.sort(1);P.append(p);D.append(d)
        P=np.concatenate(P);D=np.concatenate(D);n=L.max()+1;key=P[:,0]*n+P[:,1];u,inv=np.unique(key,return_inverse=True)
        cnt=np.bincount(inv);md=np.bincount(inv,D)/cnt;ok=md<lim
        if not ok.any():break
        a,b=u[ok]//n,u[ok]%n;_,g=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(n,n)),directed=False)
        g0=g[0];g=np.where(g==g0,-1,g);u2,L2=np.unique(g[L],return_inverse=True);L=L2.reshape(L.shape)
    return L
if __name__=='__main__':
    m=sys.argv[1];t=time.time();rgb,al=carrega(m);L=segmenta(rgb,al);print(m,L.max(),'regiões',round(time.time()-t,1))
    r=np.random.RandomState(3).randint(60,255,(L.max()+1,3));r[0]=0;o=r[L].astype(np.uint8);x,y,w,h=map(int,sys.argv[2:6]);Image.fromarray(o[y:y+h,x:x+w]).resize((w*4,h*4),0).save('/tmp/seg.png')
