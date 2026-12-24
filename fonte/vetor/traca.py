import numpy as np,cv2,sys,json,time,base64,io
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import find_contours
import vetor as V
from zonas import zonas
import borda
U=4;LIM=1.3
def limpa(rgb,al):
    if LIM<2:
        # a linha de borda recebe a cor de dentro que tem o mesmo tom (chão com chão, caixa com caixa)
        d=cv2.distanceTransform(np.pad(al,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];rim=al&(d<1.3);bom=al&~rim;h,w=al.shape;ys,xs=np.nonzero(rim);c=rgb[ys,xs];best=np.full(len(ys),1e9);o=c.copy()
        cr=lambda q:q/(q.sum(1,keepdims=True)+12)
        for dy in range(-2,3):
            for dx in range(-2,3):
                if not(dy or dx):continue
                Y=np.clip(ys+dy,0,h-1);X=np.clip(xs+dx,0,w-1);q=rgb[Y,X];e=np.abs(cr(q)-cr(c)).sum(1)*300+np.abs(q.sum(1)-c.sum(1))*.12+np.hypot(dx,dy)*1.5+(~bom[Y,X])*1e6;m=e<best;best[m]=e[m];o[m]=q[m]
        r=rgb.copy();k=best<1e5;r[ys[k],xs[k]]=o[k];return r
    # a textura do jogo tem uma moldura própria na borda (1 a 4 px): mede a largura e troca pela cor de dentro
    d=cv2.distanceTransform(np.pad(al,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];ref=nd.distance_transform_edt(d<6,return_distances=False,return_indices=True);dif=np.abs(rgb-rgb[ref[0],ref[1]]).max(2);larg=nd.maximum_filter(d,15);w=1.3
    for a in(1,2,3):
        q=(d>a-.5)&(d<=a+.5)&(larg>7)
        if (dif[q]>6).mean()>.62:w=a+1.3
    bom=d>w;
    if w>2:cz=np.median(rgb[(d>.5)&(d<2.2)],0);bom|=al&(rgb.max(2)>cz.max()+26);
    l2=nd.maximum_filter(d,2*int(w)+3);bom|=al&(l2<w+1.2)
    i=nd.distance_transform_edt(~bom,return_distances=False,return_indices=True);w=min(w,LIM);return rgb[i[0],i[1]]
def silhueta(al):
    A=cv2.GaussianBlur(cv2.resize(al.astype(np.float32),None,fx=U,fy=U,interpolation=cv2.INTER_NEAREST),(0,0),2.4);return A
def afina(L,rgb,al):
    """fronteira com precisão de fração de pixel, usando a mistura de cor que o antisserrilhado deixou"""
    h,w=L.shape;c=rgb
    # cor de cada região estendida para fora: só pixels de miolo contam
    miolo=np.ones_like(al);
    for ax in(0,1):
        for s in(1,-1):miolo&=np.roll(L,s,ax)==L
    n=L.max()+1;tem=np.zeros(n,bool);tem[np.unique(L[miolo&al])]=True;fonte=(miolo|~tem[L])&al
    Cu=cv2.resize(rgb,None,fx=U,fy=U,interpolation=cv2.INTER_LINEAR);best=np.full((h*U,w*U),1e9,np.float32);out=np.zeros((h*U,w*U),np.int32)
    ob=nd.find_objects(L)
    for q,s in enumerate(ob,1):
        if s is None:continue
        y0,y1=max(0,s[0].start-2),min(h,s[0].stop+2);x0,x1=max(0,s[1].start-2),min(w,s[1].stop+2);M=L[y0:y1,x0:x1]==q;f=M&fonte[y0:y1,x0:x1]
        i=nd.distance_transform_edt(~f,return_distances=False,return_indices=True);C=rgb[y0:y1,x0:x1][i[0],i[1]]
        C=cv2.resize(C,None,fx=U,fy=U,interpolation=cv2.INTER_LINEAR);zona=cv2.resize(cv2.dilate(M.astype(np.uint8),np.ones((3,3),np.uint8)),None,fx=U,fy=U,interpolation=cv2.INTER_NEAREST)>0
        S=(slice(y0*U,y1*U),slice(x0*U,x1*U));e=((Cu[S]-C)**2).sum(2);dm=cv2.distanceTransform(1-cv2.resize(M.astype(np.uint8),None,fx=U,fy=U,interpolation=cv2.INTER_NEAREST),cv2.DIST_L2,5);e=e+dm*3
        m=zona&(e<best[S]);best[S][m]=e[m];out[S][m]=q
    return out
def simpl(P,eps):
    fech=np.allclose(P[0],P[-1]);Q=P[:-1] if fech else P
    r=cv2.approxPolyDP(Q.astype(np.float32).reshape(-1,1,2),eps,True).reshape(-1,2);return r
def cantos(r):
    # refaz a quina que o filtro arredondou: aresta curtinha entre duas longas vira o encontro delas
    k=len(r)
    if k<5:return r
    r=[np.array(p,float) for p in r];i=0;n=0
    while i<len(r) and len(r)>4 and n<4000:
        n+=1;a,b,c,d=r[i-1],r[i],r[(i+1)%len(r)],r[(i+2)%len(r)];l=np.hypot(*(c-b));u,v=b-a,d-c;lu,lv=np.hypot(*u),np.hypot(*v)
        if l<2.2 and lu>2.2*l and lv>2.2*l:
            cr=u[0]*v[1]-u[1]*v[0]
            if abs(cr)>.35*lu*lv:
                t=((c-a)[0]*v[1]-(c-a)[1]*v[0])/cr;p=a+t*u
                if np.hypot(*(p-(b+c)/2))<2.2:
                    j=(i+1)%len(r);r[i]=p;r.pop(j)
                    if j<i:i-=1
                    continue
        i+=1
    return np.array(r)
def reto(r,tol=.05):
    # aresta quase na horizontal ou vertical fica reta de vez
    r=r.copy();k=len(r)
    for i in range(k):
        a,b=r[i],r[(i+1)%k];dx,dy=abs(a-b)
        if dx<.7 and dy>4 and dx<dy*tol*1.6:m=(a[0]+b[0])/2;r[i][0]=m;r[(i+1)%k][0]=m
        elif dy<.7 and dx>4 and dy<dx*tol*1.6:m=(a[1]+b[1])/2;r[i][1]=m;r[(i+1)%k][1]=m
    return r
def anel(M,nivel=.5,eps=.42,amin=3.):
    """contornos (em px da fonte) de uma máscara suave na escala U"""
    R=[]
    for P in find_contours(np.pad(M,2),nivel):
        P=(P[:,::-1]-2+.5)/U
        if len(P)<6:continue
        A=abs(np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1]))/2
        if A<amin:continue
        # círculo ou elipse?
        if 6<A<900 and np.allclose(P[0],P[-1]):
            (cx,cy),(d1,d2),an=cv2.fitEllipse(P.astype(np.float32));t=np.deg2rad(an);q=P-[cx,cy];u=q@[np.cos(t),np.sin(t)];v=q@[-np.sin(t),np.cos(t)];e=np.sqrt((u/(d1/2))**2+(v/(d2/2))**2)
            if d2<d1*1.35 and np.abs(e-1).max()*min(d1,d2)/2<.6:
                box=cv2.minAreaRect(P.astype(np.float32));
                if A/(box[1][0]*box[1][1])<.85:R.append(('e',cx,cy,(d1+0)/2,d2/2,t));continue
            box=cv2.minAreaRect(P.astype(np.float32))
            k=A/max(1e-6,box[1][0]*box[1][1])
            if k>.89 and min(box[1])>1.5:
                f=min(box[1]);g=max(box[1]);z=((f+g)-np.sqrt(max(0,(f+g)**2-4*(f*g-A))))/2;an=box[2]
                R.append(('p',cv2.boxPoints((box[0],(box[1][0]-z,box[1][1]-z),an))));continue
        r=reto(cantos(simpl(P,eps)));
        if len(r)>2:R.append(('p',r))
    return R
def resgata(rgb,al,L):
    # caixa pequena que vazou para dentro do chão volta a ser peça própria
    c=np.sqrt(rgb/255)*255;i=nd.distance_transform_edt(~al,return_distances=False,return_indices=True);C=c[i[0],i[1]];med=np.dstack([cv2.medianBlur(C[...,j].round().astype(np.uint8),23) for j in range(3)]).astype(np.float32)
    ar=np.bincount(L.ravel());g=(C-med)@np.array([.3,.59,.11]);M=al&(np.abs(C-med).max(2)>13)&(g>3)&(ar[L]>400);q,n=nd.label(M);L=L.copy();k=L.max()
    for z,s in enumerate(nd.find_objects(q),1):
        m=q[s]==z;A=m.sum()
        if not 9<=A<=260:continue
        d=cv2.distanceTransform(np.pad(m,1).astype(np.uint8),cv2.DIST_L2,5).max()
        if d<1.9 or A/m.size<.45:continue
        k+=1;L[s][m]=k
    return L
def lascas(rgb,L):
    # lasca fina ou migalha some dentro do vizinho de cor mais próxima
    c=np.sqrt(rgb/255)*255
    for _ in range(4):
        n=L.max()+1;ar=np.bincount(L.ravel(),minlength=n);col=np.stack([np.bincount(L.ravel(),c[...,j].ravel(),n)/np.maximum(ar,1) for j in range(3)],1);mapa=np.arange(n);mud=0
        for q,s in enumerate(nd.find_objects(L),1):
            if s is None or ar[q]>90:continue
            s2=tuple(slice(max(0,z.start-1),z.stop+1) for z in s);m=L[s2]==q;gr=cv2.distanceTransform(np.pad(m,1).astype(np.uint8),cv2.DIST_L1,3).max()
            alo=max(m.shape)
            v=np.unique(L[s2][nd.binary_dilation(m)&~m]);v=v[v>0]
            if not len(v):continue
            dc=np.abs(col[v]-col[q]).max(1);k=dc.argmin()
            if gr<=1.01 and(ar[q]<14 or dc[k]<22) or ar[q]<8 or(ar[q]<30 and dc[k]<9):
                if ar[v[k]]>=ar[q] and mapa[v[k]]==v[k]:mapa[q]=v[k];mud+=1
        L=mapa[L]
        if not mud:break
    return np.unique(L,return_inverse=True)[1].reshape(L.shape)
def cam(R):
    s=''
    for q in R:
        if q[0]=='p':
            p=np.round(q[1],2);s+='M'+'L'.join(f'{a:g} {b:g}' for a,b in p)+'Z'
        else:
            _,cx,cy,a,b,t=q;dx,dy=a*np.cos(t),a*np.sin(t);g=np.rad2deg(t);s+=f'M{cx-dx:.2f} {cy-dy:.2f}A{a:.2f} {b:.2f} {g:.0f} 1 0 {cx+dx:.2f} {cy+dy:.2f}A{a:.2f} {b:.2f} {g:.0f} 1 0 {cx-dx:.2f} {cy-dy:.2f}Z'
    return s
def listras(E,mask):
    # degraus e hachuras: faixas escuras estreitas viram formas; o campo fica liso por baixo
    el=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k));E=E.astype(np.float32);f=np.stack([cv2.morphologyEx(E[...,j],cv2.MORPH_CLOSE,el(9)) for j in range(3)],2);f=cv2.GaussianBlur(f,(0,0),1)
    g=f@np.array([.3,.59,.11],np.float32);T=np.clip(g-E@np.array([.3,.59,.11],np.float32),0,None)/np.maximum(g,8);T[:]=T
    up=lambda a:cv2.resize(a,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC)
    p=cv2.dilate(np.where(mask,T,0),el(9));p=cv2.GaussianBlur(p,(0,0),1.5);bom=up((p>.022).astype(np.float32))>.5;Tu=cv2.GaussianBlur(up(T),(0,0),1.2);pu=up(p);R=np.where(bom&(up(mask.astype(np.float32))>.4),Tu/np.maximum(pu,.015)-.52,-.5).astype(np.float32)
    q,n=nd.label(R>0);S=[];some=np.zeros(mask.shape,bool)
    for k,sl in enumerate(nd.find_objects(q),1):
        m=q[sl]==k;A=m.sum()/U/U
        if A<4:continue
        d=cv2.distanceTransform(np.pad(m,1).astype(np.uint8),cv2.DIST_L2,3).max()*2/U;comp=max(m.shape)/U
        if d>6 or comp<4 or A/max(d,.5)<3.2:continue
        y0,x0=max(0,sl[0].start-6),max(0,sl[1].start-6);r=R[y0:sl[0].stop+6,x0:sl[1].stop+6].copy();o=q[y0:sl[0].stop+6,x0:sl[1].stop+6];r[(o!=k)&(o>0)]=-.5
        c=anel(r,0,.4,2.)
        if not c:continue
        c=[('p',z[1]+[x0/U,y0/U]) if z[0]=='p' else('e',z[1]+x0/U,z[2]+y0/U,*z[3:]) for z in c]
        ys,xs=np.nonzero(m);_,_,vt=np.linalg.svd(np.c_[xs-xs.mean(),ys-ys.mean()][::max(1,len(xs)//400)],full_matrices=False);S.append([cam(c),round(float(np.median(pu[sl][m]))*.92,3),((xs.mean()+sl[1].start)/U,(ys.mean()+sl[0].start)/U),vt[0],A/max(d,.5),sl])
    G=[];
    for a in S:
        n=0
        for b in S:
            if a is b:continue
            v=np.subtract(b[2],a[2]);u=a[3]
            if abs(a[3]@b[3])>.95 and abs(v@np.array([-u[1],u[0]]))<17 and abs(v@u)<8 and .45<a[4]/b[4]<2.2:n+=1
        if n>=2:G.append(a)
    for a in G:
        sl=a[5];some[sl[0].start//U:sl[0].stop//U+1,sl[1].start//U:sl[1].stop//U+1]=True
    S=[a[:2] for a in G]
    # só alisa onde a listra virou forma
    return S,f,some,p
def vetoriza(m,lim=2.6):
    rgb,al=V.carrega(m);
    if al[0].all() or al[:,0].all():al[:1]=al[-1:]=0;al[:,:1]=al[:,-1:]=0
    q,n=nd.label(al);ar=np.bincount(q.ravel());al&=ar[q]>=30
    for _ in range(2):
        v=sum(np.roll(al,z,a).astype(int) for a in(0,1) for z in(1,-1));al=np.where(v<=1,False,np.where(v>=3,True,al))
    ff=nd.distance_transform_edt(~(V.carrega(m)[1]&al),return_distances=False,return_indices=True);rgb=np.where(al[...,None],rgb[ff[0],ff[1]],rgb);
    if m=='de_dust2':
        # base CT: linha tracejada por cima da hachura; tira o verde e redesenha a linha
        b=(slice(146,268),slice(617,686));p=rgb[b];teto=np.maximum(p[...,0],p[...,2]);ex=p[...,1]-teto*1.17;p[...,1]=np.where(ex>0,teto*1.17,p[...,1]);rgb[b]=p
    rgb,Z=zonas(rgb,al,'train' in m)
    if m=='de_dust2':
        Z=[z for z in Z if not(z[1][:,0].min()>616 and z[1][:,0].max()<688 and z[1][:,1].min()>144 and z[1][:,1].max()<270)];L0=np.array([[620,155.],[677,155],[677,259],[620,259]]);A=[]
        for a,q in zip(L0,L0[1:]):
            n=max(1,round(np.hypot(*(q-a))/14.5));A+=[('v',np.array([a+(q-a)*(i+.12)/n,a+(q-a)*(i+.7)/n])) for i in range(n)]
        Z+=A
    rgb=limpa(rgb,al)
    f0=V.funde;V.funde=lambda c,L:f0(c,L,lim);L=V.segmenta(rgb,al);V.funde=f0;L=lascas(rgb,L);L=resgata(rgb,al,L)
    S=silhueta(al);X=afina(L,rgb,al);n=L.max()+1;area=np.bincount(L.ravel(),minlength=n);ordem=np.argsort(-area);rk=np.zeros(n,int);rk[ordem]=np.arange(n);RK=rk[X]
    ob=nd.find_objects(X);yy,xx=np.mgrid[0:1024,0:1024];miolo=np.ones_like(al)
    for ax in(0,1):
        for s in(1,-1):miolo&=np.roll(L,s,ax)==L
    H,W=X.shape;formas=[];grandes=[]
    for q in ordem:
        if q==0 or q-1>=len(ob) or ob[q-1] is None:continue
        s=ob[q-1];p=12;y0,y1=max(0,s[0].start-p),min(H,s[0].stop+p);x0,x1=max(0,s[1].start-p),min(W,s[1].stop+p);Y=X[y0:y1,x0:x1]
        B=Y==q
        # por baixo das formas menores (desenhadas depois) e do vazio, a forma avança para não deixar fresta
        D=cv2.dilate(B.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))>0;Bx=B|(D&((RK[y0:y1,x0:x1]>rk[q])|(Y==0)))
        F=cv2.GaussianBlur(Bx.astype(np.float32),(0,0),1.5);R=anel(F)
        if not R:continue
        for z in R:
            if z[0]=='p':z[1][:]+=[x0/U,y0/U]
        R=[z if z[0]=='p' else('e',z[1]+x0/U,z[2]+y0/U,*z[3:]) for z in R]
        mk=(L==q);mi=mk&miolo;mi=mi if mi.sum()>=4 else mk;C=rgb[mi];G=np.c_[np.ones(mi.sum()),xx[mi]+.5,yy[mi]+.5];co=np.median(C,0)
        if len(C)>=12:
            k,*_=np.linalg.lstsq(G,C,rcond=None);res=np.sqrt(((C-G@k)**2).mean());
        else:k=None;res=C.std(0).max()
        if (area[q]>500 and res>1.2) or (area[q]>150 and res>4):grandes.append((q,len(formas)));formas.append(dict(d=cam(R),q=q,g=1));continue
        if k is not None:
            g=k[1:];j=np.abs(g).sum(0).argmax();
            _,_,vt=np.linalg.svd(g.T);u=vt[0];pr=G[:,1:]@u;a,b=pr.min(),pr.max();ce=G[:,1:].mean(0);c0=k[0]+(ce+u*(a-ce@u))@g;c1=k[0]+(ce+u*(b-ce@u))@g
            if np.abs(c0-c1).max()>3:
                p0=ce+u*(a-ce@u);p1=ce+u*(b-ce@u);formas.append(dict(d=cam(R),q=q,l=[*np.round([*p0,*p1],1).tolist()],c=[c0.clip(0,255).round().astype(int).tolist(),c1.clip(0,255).round().astype(int).tolist()]));continue
        formas.append(dict(d=cam(R),q=q,c=[co.round().astype(int).tolist()]))
    # regiões grandes com luz irregular: campo suave, guardado em camadas; vizinhas não dividem camada
    cam_=[];uso={}
    for q,i in grandes:
        M=cv2.dilate((L==q).astype(np.uint8),np.ones((13,13),np.uint8))>0
        for k,(img,oc) in enumerate(cam_):
            if not (oc&M).any():break
        else:cam_.append([np.zeros((1024,1024,3),np.float32),np.zeros((1024,1024),bool)]);k=len(cam_)-1
        mi=(L==q)&miolo;ii=nd.distance_transform_edt(~mi,return_distances=False,return_indices=True);E=rgb[ii[0],ii[1]];Li,f,som,p=listras(E,L==q);formas[i]['s']=Li;w=cv2.GaussianBlur(cv2.dilate((som&(p>.022)).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1)[...,None];E=E*(1-w)+f*w;cam_[k][0][M]=E[M];cam_[k][1]|=M;formas[i]['g']=k
    camadas=[]
    for img,oc in cam_:
        ii=nd.distance_transform_edt(~oc,return_distances=False,return_indices=True);camadas.append(cv2.bilateralFilter(img[ii[0],ii[1]].astype(np.float32),7,4,2.5).clip(0,255).round().astype(np.uint8))
    sil=borda.silhueta(al);ii=nd.distance_transform_edt(~al,return_distances=False,return_indices=True)
    return dict(sil=sil,base=cv2.bilateralFilter(rgb[ii[0],ii[1]].astype(np.float32),7,4,2.5).clip(0,255).round().astype(np.uint8),zonas=[(n,'M'+'L'.join(f'{a:g} {b:g}' for a,b in np.round(p,2))) for n,p in Z],formas=formas,camadas=camadas)
