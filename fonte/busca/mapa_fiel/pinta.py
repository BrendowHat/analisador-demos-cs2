# pinta <mapa>: vista de cima (real/<mapa>.webp, .h.png) e grade 3D de cor (<mapa>.vox.webp) a partir do mapa do jogo
import sys,json,pickle,os,io,struct,ctypes,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
M=sys.argv[1];O='/root/vis/real/';os.makedirs(O,exist_ok=True);RD=json.load(open('/root/v18/radares.json'))[M];D='d2m/maps/de_dust2/worldnodes/' if M=='de_dust2' else f'{M}x/maps/{M}/worldnodes/'
mats,G=pickle.load(open(f'{M}.pk','rb'))
_F=json.load(open(f'{M}.masc')) if os.path.exists(f'{M}.masc') else {};_k=list(mats);G=[(*g[:6],1+(np.array(g[6])-1)*_F.get(_k[g[0]],1),*g[7:]) for g in G]
b=open(f'{M}.vis','rb').read();nh=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+nh]);MT=H['mat'];o=8+nh+H['tam'][0]+H['tam'][1]
lz=cv2.cvtColor(cv2.imdecode(np.frombuffer(b[o:o+H['tam'][2]],'u1'),1),cv2.COLOR_BGR2RGB);sz=cv2.imdecode(np.frombuffer(b[o+H['tam'][2]:o+H['tam'][2]+H['tam'][3]],'u1'),0)
b=open(f'{M}.tex','rb').read();nh=struct.unpack('<I',b[4:8])[0];T=json.loads(b[8:8+nh]);TX=[];o=8+nh
for k in T['tam']:TX.append(b[o:o+k]);o+=k
cache={}
def tex(r):
    q=(r[0],r[1])
    if q not in cache:cache[q]=np.array(Image.open(io.BytesIO(TX[r[1]+(0 if r[0]==512 else T['n512'])])).convert('RGBA'))
    return cache[q]
esc=json.load(open(f'{M}.esc')) if os.path.exists(f'{M}.esc') else 1.14284
G=[g for g in G if MT[g[0]]['al']!=2 and 'water_black' not in MT[g[0]]['n']]
P=np.concatenate([g[1] for g in G]).astype('f4');N=np.concatenate([g[2] for g in G]).astype('f4');U=np.concatenate([g[3] for g in G]).astype('f4');L=np.concatenate([g[4]*esc if g[4] is not None else np.full((len(g[1]),2),-1.) for g in G]).astype('f4');B=np.concatenate([g[5] for g in G]).astype('f4')
c=0;I=[];mt=[];ti=[]
for g in G:I.append(g[7]+c);c+=len(g[1]);mt.append(np.full(len(g[7])//3,g[0]));ti.append(np.repeat(np.array(g[6],'f4')[None],len(g[7])//3,0))
I=np.concatenate(I).astype('u4').reshape(-1,3);mt=np.concatenate(mt);CH=np.flatnonzero(np.array([m['al'] for m in MT])[mt]==0);IC=np.ascontiguousarray(I[CH]);ti=np.concatenate(ti)
sol=H.get('sol') or dict(ang=[50,43],cor=[255,222,189],f=2.5);p,y=np.radians(sol['ang']);S=np.array([-np.cos(p)*np.cos(y),-np.cos(p)*np.sin(y),np.sin(p)],'f4');Sc=(np.array(sol['cor'])/255.)**2.2*sol['f']
def am(im,uv,wrap):
    h,w=im.shape[:2]
    if wrap:x=(uv[:,0]%1*w).astype(int)%w;y=(uv[:,1]%1*h).astype(int)%h
    else:x=np.clip(uv[:,0]*w,0,w-1).astype(int);y=np.clip(uv[:,1]*h,0,h-1).astype(int)
    return im[y,x]
EXP=1.;LUZ=None;ALVO_=.36
COR=lambda d:d['c'] if max(d['c'])>2 else [122,116,106]
VAZ={i for i,d in enumerate(MT) if max(d['c'])<=2}
def cor(t,bc,det):
    """cor final (0..1) dos pontos: triângulo t, baricêntricas bc; det: usa a textura ou só a média"""
    i=I[t];f=lambda A:np.einsum('ij,ijk->ik',bc,A[i]) if A.ndim==2 else (bc*A[i]).sum(1)
    uv=f(U);l=f(L);n=f(N);n/=np.linalg.norm(n,axis=1)[:,None]+1e-6;v=f(B);m=mt[t];K=np.zeros((len(t),3),'f4');al=np.ones(len(t),bool);od=np.argsort(m,kind='stable');ms=m[od];ini=np.r_[0,np.flatnonzero(np.diff(ms))+1,len(ms)]
    for a,z in zip(ini[:-1],ini[1:]):
        q=od[a:z];d=MT[ms[a]];C=(np.array(COR(d))/255.)**2.2*np.array(d['t1'])
        if det and d['a'] and ms[a] not in VAZ:
            x=am(tex(d['a']),uv[q],1);C=(x[:,:3]/255.)**2.2*np.array(d['t1'])
            if d['al']==1:al[q]=x[:,3]>107
        C=np.broadcast_to(C,(len(q),3)).copy()
        if d['d']:
            E=(np.array(d['d'])/255.)**2.2;w=v[q]
            if det:
                E=(am(tex(d['b']),uv[q],1)[:,:3]/255.)**2.2
                if d['m']:g=am(tex(d['m']),uv[q],1)[:,1]/255.;s=max(d['s'],.02);w=np.clip((w-np.maximum(0,g-s))/(np.minimum(1,g+s)-np.maximum(0,g-s)+1e-6),0,1);w=w*w*(3-2*w)
            C=C*(1-w[:,None])+E*np.array(d['t2'])*w[:,None]
        K[q]=C
    K*=ti[t]**2 if False else ti[t];lm=l[:,0]>=0;Il=np.where(lm[:,None],(am(lz,l,0)/255.)**2*4,.34+(n[:,2:]*.5+.5)*np.array([.26,.34,.44]));s=np.where(lm,am(sz,l,0)/255.,.75)
    h=K*(Il*1.05+Sc*np.maximum(0,n@S)[:,None]*s[:,None]);
    if LUZ is not None:LUZ.append(h@np.array([.21,.72,.07]))
    return h*1.05*EXP,al
def curva(h):
    h=np.clip(h*(1+h*.12)/(1+h*.62),0,1)**(1/2.2);l=(h@np.array([.3,.59,.11],'f4'))[...,None];h=l+(h-l)*1.16;return np.clip((h-.45)*1.1+.45,0,1)
lum=lambda h:h@np.array([.21,.72,.07],'f4')
# exposição: o chão médio fica com a mesma claridade em todos os mapas
_c=np.fromfile(f'{M}.cels','<f4').reshape(-1,3)
from scipy.spatial import cKDTree
_k=np.flatnonzero((N[I[:,0]][:,2]>.8)&(np.array([m['al'] for m in MT])[mt]==0));_m=P[I[_k]].mean(1);_d=cKDTree(_c).query(_m,distance_upper_bound=60)[0]<60;_k=_k[_d];_a=np.linalg.norm(np.cross(P[I[_k,1]]-P[I[_k,0]],P[I[_k,2]]-P[I[_k,0]]),axis=1);_q=np.random.default_rng(3).choice(_k,60000,p=_a/_a.sum());LUZ=[];cor(_q,np.full((60000,3),1/3,'f4'),True);med=float(np.median(LUZ[0]));LUZ=None;EXP=float(np.clip(ALVO_/med,.35,6));print(M,'claridade',round(med,3),'exposição',round(EXP,2))
def grava_exp():
    b=open(f'{M}.vis','rb').read();n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);h['exp']=round(EXP,3);j=json.dumps(h,separators=(',',':')).encode();j+=b' '*((4-len(j)%4)%4);open(f'{M}.vis','wb').write(b[:4]+struct.pack('<I',len(j))+j+b[8+n:])
grava_exp()
W=3072;s=1024*RD['s']/W;x0,y0=RD['x'],RD['y'];cel=np.fromfile(f'{M}.cels','<f4').reshape(-1,3);lib=ctypes.CDLL('./cima.so');fp=np.ctypeslib.ndpointer
def camada(cel,nome,zmin,zmax):
    n=int(1024*RD['s']/16)+1;g=np.full((n,n),-1e9,'f4');i=np.round((cel[:,0]-x0)/16).astype(int);j=np.round((y0-cel[:,1])/16).astype(int);k=(i>=0)&(j>=0)&(i<n)&(j<n);i,j,z=i[k],j[k],cel[k,2]
    # piso grande vale mais que topo de caixa: tira ilhas pequenas da altura
    np.maximum.at(g,(j,i),z);tem=g>-1e8;dm=nd.median_filter(np.where(tem,g,np.nan_to_num(g[nd.distance_transform_edt(~tem,return_distances=False,return_indices=True)[0],nd.distance_transform_edt(~tem,return_distances=False,return_indices=True)[1]])),5)
    viz=nd.distance_transform_edt(~tem);up=lambda a,o:cv2.warpAffine(a.astype('f4'),np.float32([[16/s,0,-.5],[0,16/s,-.5]]),(W,W),flags=o,borderMode=cv2.BORDER_REPLICATE)
    mx=nd.maximum_filter(np.where(viz<=1.5,dm,-1e9),3);mx=np.where(mx<-1e8,dm,mx);lab,nl=nd.label(~tem);tam=np.bincount(lab.ravel());ilha=(tam[lab]<330)&(lab>0);teto=np.minimum(up(mx,cv2.INTER_NEAREST)+92+110*(up(nd.binary_dilation(ilha).astype('f4'),cv2.INTER_NEAREST)>.5),zmax);piso=np.maximum(up(nd.minimum_filter(dm,5),cv2.INTER_NEAREST)-170,zmin);longe=up(viz*16,cv2.INTER_LINEAR);teto[longe>130]=-1e9
    Z=np.full((W,W),-1e9,'f4');ID=np.full((W,W),-1,'i4');BC=np.zeros((W,W,2),'f4');lib.cima(P.ctypes.data_as(ctypes.c_void_p),IC.ctypes.data_as(ctypes.c_void_p),ctypes.c_long(len(IC)),W,ctypes.c_float(x0),ctypes.c_float(y0),ctypes.c_float(s),np.ascontiguousarray(teto,'f4').ctypes.data_as(ctypes.c_void_p),np.ascontiguousarray(piso,'f4').ctypes.data_as(ctypes.c_void_p),Z.ctypes.data_as(ctypes.c_void_p),ID.ctypes.data_as(ctypes.c_void_p),BC.ctypes.data_as(ctypes.c_void_p))
    im=np.zeros((W,W,3),'f4');q=np.flatnonzero(ID.ravel()>=0)
    for a in range(0,len(q),1<<20):
        r=q[a:a+(1<<20)];bb=BC.reshape(-1,2)[r];C,al=cor(CH[ID.ravel()[r]],np.c_[bb,1-bb.sum(1)].astype('f4'),True);im.reshape(-1,3)[r]=C
    ok=ID>=0;an=ok&(longe<=20)
    # olho do jogo: cada região puxa a claridade para o meio
    y=lum(im);k=(y>1e-4)&(longe<60);c_=lambda a:cv2.GaussianBlur(a.astype('f4'),(0,0),90/s);yl=np.exp(c_(np.where(k,np.log(np.maximum(y,.03)),0))/np.maximum(c_(k),1e-3));im=curva(im*np.clip((ALVO_/np.maximum(yl,.02))**.62,.25,3)[...,None])
    # sombra de contato: perto de coisa mais alta escurece; e o que está fora de onde se pisa some aos poucos
    Zc=np.where(ok,Z,teto);al=cv2.GaussianBlur(np.maximum(0,np.minimum(120,cv2.dilate(Zc,np.ones((9,9)))-Zc)),(0,0),7);im*=(1-np.clip(al/170,0,.45))[...,None];im*=np.clip(1-(longe-24)/70,.0,1)[...,None]*np.where(longe>14,.62,1)[...,None]
    im=np.clip(im,0,1);Image.fromarray((im*255).astype('u1')).save(O+nome+'.webp','WEBP',quality=80,method=5);hz=cv2.resize(np.where(ok,Z,-1e9),(512,512),interpolation=cv2.INTER_NEAREST);zz=(cel[:,2].min()-100,cel[:,2].max()+200);Image.fromarray(np.clip((hz-zz[0])/(zz[1]-zz[0])*254+1,0,255).astype('u1')*(hz>-1e8)).save(O+nome+'.h.webp','WEBP',lossless=True)
    print(M,nome,'cobre %.0f%% do chão'%(100*(ok&(longe<4)).sum()/(longe<4).sum()),os.path.getsize(O+nome+'.webp')//1024,'KB',flush=True);return [float(v) for v in zz]
zc=RD.get('z');J={}
if zc is None:J['h']=[camada(cel,M,-1e9,1e9)]
else:J['h']=[camada(cel,M,-1e9,1e9),camada(cel[cel[:,2]<zc],M+'_lower',-1e9,zc+40)]
# grade 3D de cor
V=24.;mn=np.floor((cel.min(0)-[200,200,80])/V)*V;dim=np.ceil((cel.max(0)+[200,200,420]-mn)/V).astype(int);tri=P[I];nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);ar=np.linalg.norm(nn,axis=1)/2;nn/=2*ar[:,None]+1e-9;den=np.maximum(1,np.ceil(ar/110)).astype(int);den=np.minimum(den,4000);cen=tri.mean(1);k=((tri.max(1)>=mn)&(tri.min(1)<=mn+dim*V)).all(1);t=np.repeat(np.flatnonzero(k),den[k]);rg=np.random.default_rng(1);r=np.sqrt(rg.random(len(t)));q=rg.random(len(t));bc=np.c_[1-r,r*(1-q),r*q].astype('f4');som=np.zeros((dim.prod(),3));pes=np.zeros(dim.prod())
for a in range(0,len(t),1<<21):
    T_,b_=t[a:a+(1<<21)],bc[a:a+(1<<21)];pt=np.einsum('ij,ijk->ik',b_,tri[T_]);C,al=cor(T_,b_,False);w=ar[T_]/den[T_]*al;v=np.floor((pt+nn[T_]*10-mn)/V).astype(int);d=((v>=0)&(v<dim)).all(1);h=np.ravel_multi_index(v[d].T,dim);np.add.at(pes,h,w[d]);[np.add.at(som[:,c],h,w[d]*C[d,c]) for c in range(3)]
# pesos limitados e um borrão leve: a cor do vizinho completa a amostra
lim=np.minimum(1,250/np.maximum(pes,1e-6));som*=lim[:,None];pes*=lim
for c in range(3):som[:,c]=nd.gaussian_filter(som[:,c].reshape(dim),.75).ravel()
pes=nd.gaussian_filter(pes.reshape(dim),.75).ravel()
g=som/np.maximum(pes,1e-6)[:,None];yv=np.log(np.maximum(lum(g),.02)).reshape(dim);pv=np.minimum(pes.reshape(dim),400);
# grade de exposição (a cada 192 unidades), a mesma que o 3D usa
q8=8;d8=np.ceil(dim/q8).astype(int);idx=np.ravel_multi_index(np.indices(dim).reshape(3,-1)//q8,d8);nu=np.bincount(idx,(yv*pv).ravel(),d8.prod()).reshape(d8);de=np.bincount(idx,pv.ravel(),d8.prod()).reshape(d8);nu=nd.gaussian_filter(nu,.9);de=nd.gaussian_filter(de,.9);ga=np.clip((ALVO_*.8/np.exp(np.where(de>1,nu/np.maximum(de,1e-6),np.log(ALVO_*.8))))**.62,.25,3.5);GV=nd.zoom(ga,q8,order=1,grid_mode=True,mode='nearest')[:dim[0],:dim[1],:dim[2]];g=curva(g*GV.reshape(-1,1));J['g']=dict(d=[int(v) for v in d8],p=V*q8,v=[round(float(v),2) for v in ga.ravel()]);g=g.reshape(*dim,3);tem=(pes>2).reshape(dim)
ds,ix=nd.distance_transform_edt(~tem,return_indices=True);g=g[tuple(ix)];g[ds>4.5]=.4
co=int(np.ceil(np.sqrt(dim[2])));li=int(np.ceil(dim[2]/co));at=np.zeros((li*dim[1],co*dim[0],3),'u1')
for z in range(dim[2]):y,x=divmod(z,co);at[y*dim[1]:(y+1)*dim[1],x*dim[0]:(x+1)*dim[0]]=(np.clip(g[:,:,z].transpose(1,0,2),0,1)*255).astype('u1')
Image.fromarray(at).save(O+M+'.vox.webp','WEBP',quality=82,method=5);J.update(mn=[float(v) for v in mn],dim=[int(v) for v in dim],co=co,v=V);json.dump(J,open(O+M+'.json','w'));print(M,'vox',dim,os.path.getsize(O+M+'.vox.webp')//1024,'KB')
