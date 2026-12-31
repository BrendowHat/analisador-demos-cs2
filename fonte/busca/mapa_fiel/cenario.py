# cenário ao longe do CS2 (o "skybox 3D": prédios, morros e árvores fora do mapa) -> busca/<mapa>.fun
# cada mapa do jogo aponta para um mapa pequeno em maps/prefabs/ (skybox_reference.targetMapName); ele aparece aumentado: posição = (p - origem do sky_camera) x escala
# uso: python3 cenario.py <mapa> <gltf do worldnodes, com materiais> <pasta dos lightmaps extraídos> <vpk do cenário, relativo a maps/> <escala da luz> <escala> <ox,oy,oz> <saída.fun>
import sys,os,io,json,struct,re,gzip,collections,numpy as np,cv2,OpenEXR,meshoptimizer as mo
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import abre
import vt
Image.MAX_IMAGE_PIXELS=None
M,GL,LM,VP,ESC,SC,OR,SAI=sys.argv[1:9];PEC=None
if len(sys.argv)>10:PEC={(a,b):c for a,b,c in json.load(open(sys.argv[9]))};VIS=sys.argv[10] # modo peças: ver pecas.py
ESC=float(ESC);SC=float(SC);OR=np.array([float(x) for x in OR.split(',')]);vt.mapa(VP);J,acc=abre(GL);D=os.path.dirname(GL)+'/'
gm=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# contas de cor do material, as mesmas de ajuste.py
LW=np.array([.2125,.7154,.0721]);LN=LW/np.linalg.norm(LW);c_=np.cross(LN,[0,0,1]);a_=np.arctan2(np.linalg.norm(c_),LN[2]);x,y,z=c_/np.linalg.norm(c_);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);Ro=(np.eye(3)+np.sin(a_)*K+(1-np.cos(a_))*K@K).T
def m4(A=np.eye(3),t=(0,0,0)):m=np.eye(4);m[:3,:3]=A;m[3,:3]=t;return m
di=lambda *v:m4(np.diag(np.broadcast_to(np.array(v,float),3)))
def csb(C,Sa,B,o):return m4(t=-o)@di(C)@m4(t=o)@di(B)@di(*LN)@m4(Ro)@di(Sa,Sa,1)@m4(Ro.T)@di(*(1/LN))
def tinta(r):r=np.array(r,float);s=0 if r.max()==0 else (r.max()-r.min())/r.max();g=(r*LN)@Ro;d=1-s;f=1-s*s;return di(*LN)@m4(Ro)@m4(t=(-g[0],-g[1],0))@di(d,d,f)@m4(t=(g[0],g[1],(1-f)*g[2]))@m4(Ro.T)@di(*(1/LN))
def xf(F,V,L_):
    s=V.get('g_vTexCoordScale'+L_,[1,1]);c=V.get('g_vTexCoordCenter'+L_,[.5,.5]);o=V.get('g_vTexCoordOffset'+L_,[0,0]);r=np.radians(F.get('g_flTexCoordRotation'+L_,0));C,S=np.cos(r),np.sin(r)
    return np.array([[C*s[0],-S*s[1],c[0]+o[0]+S*c[1]-C*c[0]],[S*s[0],C*s[1],c[1]+o[1]-S*c[0]-C*c[1]],[0,0,1]])
def png(mt):
    b=mt.get('pbrMetallicRoughness',{}).get('baseColorTexture')
    if not b:return None
    p=D+J['images'][J['textures'][b['index']]['source']]['uri'];return np.array(Image.open(p).convert('RGBA')) if os.path.exists(p) else None
def tam(a,s,l=None):
    l=l or s
    if a.shape[:2]==(s,l):return a
    return np.dstack([cv2.resize(a[...,k],(l,s),interpolation=cv2.INTER_AREA if min(a.shape[:2])>=s else cv2.INTER_CUBIC) for k in range(a.shape[2])])
TX={};LT=collections.defaultdict(list) # tamanho -> imagens
def poe(k,im,s,q=84):
    if (k,s) in TX:return TX[k,s]
    b=io.BytesIO();im=tam(im,s);Image.fromarray(im).save(b,'WEBP',quality=q,alpha_quality=85,method=5,exact=True);LT[s].append(b.getvalue());TX[k,s]=[s,len(LT[s])-1];return TX[k,s]
CO={}
def cor(mt,v,L):# cor de uma camada, já com o ajuste do material. O alfa leva a máscara da tinta do modelo (peça opaca) ou o recorte
    T,F,V,I=(v.get(k,{}) for k in('TextureParams','FloatParams','VectorParams','IntParams'));sh=v.get('ShaderName','');env='csgo_environment' in sh;bl='blend' in sh;rec=mt.get('alphaMode') in('MASK','BLEND')
    if env:nome=T.get('g_tColor'+L)
    else:nome=T.get('g_tLayer2Color') if L=='2' else next((T[k] for k in('g_tColor','g_tColorA','g_tLayer1Color') if T.get(k)),None)
    if not nome:return None
    f=lambda k,d=1:F.get(k+L if env else k,d);ch=(nome,T.get('g_tHeight'+L) if env else T.get('g_tTintMask'),env,rec,tuple(sorted((k,str(x)) for q in(F,V,I) for k,x in q.items() if re.search('Color|Tint|Correction',k) and k!='g_vColorTint' and k!='g_flModelTintAmount')),L)
    if ch in CO:return ch
    a=png(mt) if L=='1' and (rec or not env) else None
    if a is None or max(a.shape[:2])<2:a=vt.ler(nome)
    if a is None:print('sem textura',nome);return None
    a=a.copy();c=lin(a[...,:3]/255.);o=c[::7,::7].reshape(-1,3).mean(0);mk=None
    if ch[1]:
        s=min(1024,a.shape[0]);h=vt.ler(ch[1],s)
        if h is not None:mk=tam(np.clip(((h[...,1 if env else 0]/255.-.5)*(f('g_fTintMaskContrast') if env else F.get('g_fTintMaskContrast1',1))+.5)*(f('g_fTintMaskBrightness') if env else F.get('g_fTintMaskBrightness1',1)),0,1)[...,None],*a.shape[:2])
        if mk is not None and mk.ndim==2:mk=mk[...,None]
    if env:
        k=csb(f('g_fTextureColorContrast'),f('g_fTextureColorSaturation'),f('g_fTextureColorBrightness'),o);A=k if I.get('g_nColorCorrectionMode'+L)==1 else np.eye(4);B=k@tinta(V.get('g_vTextureColorTint'+L,[1,1,1])[:3]) if bl or I.get('F_MATERIAL_REFERENCE') else np.eye(4)
    elif 'foliage' in sh:A=B=csb(f('g_fTextureColorContrast'),f('g_fTextureColorSaturation'),f('g_fTextureColorBrightness'),o)@tinta(V.get('g_vTextureColorCorrectionTint',V.get('g_vTextureColorTint',[1,1,1]))[:3])
    else:A=B=np.eye(4)
    if max(abs(A-np.eye(4)).max(),abs(B-np.eye(4)).max())>.004:
        ap=lambda A:c@A[:3,:3]+A[3,:3];c=ap(A) if np.allclose(A,B) else (ap(A)*(1-(1. if mk is None else mk))+ap(B)*(1. if mk is None else mk));a[...,:3]=np.round(gm(np.clip(c,0,1))*255)
    if not rec:a[...,3]=255 if mk is None else np.round(mk[...,0]*255)
    CO[ch]=a;return ch
# ---------- malha
MT=[];MI={};G=[];FX=[];sem=collections.Counter()
for n in J['nodes']:
    if 'mesh' not in n:continue
    R=np.array(n['matrix'],'f8').reshape(4,4).T if 'matrix' in n else np.eye(4)
    for ip,p in enumerate(J['meshes'][n['mesh']]['primitives']):
        if PEC is not None and (n['mesh'],ip) not in PEC:continue
        nm=n['name'] if PEC is None else PEC[n['mesh'],ip];cinza=re.search(r'(?:reflectivity|gray)_(\d+)b?_?',nm)
        if 'material' not in p:
            if not cinza:sem[re.sub(r'_fragment\d+$','',nm)]+=J['accessors'][p['indices']]['count']//3;continue
            mt={'name':'cinza','cz':int(cinza[1])/100};v={}
        else:mt=J['materials'][p['material']];v=mt.get('extras',{}).get('vmat',{})
        sh=v.get('ShaderName','')
        if re.search('toolsnodraw|toolsskybox|materials/tools/',v.get('Name','')):continue
        A=p['attributes'];i=acc(p['indices'])[:,0].astype('u4');u,i=np.unique(i,return_inverse=True);i=i.astype('u4')
        P=acc(A['POSITION'])[u].astype('f8');P=((P@R[:3,:3].T+R[:3,3])/.0254)[:,[2,0,1]];P=(P-OR)*SC
        N=(acc(A['NORMAL'])[u].astype('f8')@R[:3,:3].T)[:,[2,0,1]];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if np.linalg.det(R[:3,:3])<0:i=i.reshape(-1,3)[:,::-1].ravel()
        U=acc(A['TEXCOORD_0'])[u].astype('f8') if 'TEXCOORD_0' in A else np.zeros((len(u),2));L=None
        for k in(('TEXCOORD_2','TEXCOORD_1') if 'TEXCOORD_2' in A else ('TEXCOORD_1',)):
            if k in A:
                q=acc(A[k])[u]
                if q.min()>=-1e-3 and q.max()<=1/ESC+.001 and np.ptp(q,0).max()>1e-7 and np.abs(q.astype('f8')*65535-np.round(q.astype('f8')*65535)).max()<=.05:L=q;break
        B=acc(A['_TEXCOORD_4'])[u][:,0] if '_TEXCOORD_4' in A else np.zeros(len(u));C=acc(A['COLOR_0'])[u] if 'COLOR_0' in A else None
        t=np.array(mt.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1]))[:3]
        e=dict(P=P.astype('f4'),N=N,U=U,L=L,B=B,C=C,t=t,i=i)
        if sh=='csgo_effects.vfx' or sh=='csgo_unlitgeneric.vfx' and mt.get('alphaMode')=='BLEND':FX.append((mt,v,e));continue
        k=(v.get('Name',mt['name']),mt.get('cz'))
        if k not in MI:MI[k]=len(MT);MT.append((mt,v))
        G.append((MI[k],e))
if sem:print(M,'fora (só sombra):',dict(sem))
mats=[]
for j,(mt,v) in enumerate(MT):
    g=[e for k,e in G if k==j];F,V,I=(v.get(k,{}) for k in('FloatParams','VectorParams','IntParams'));sh=v.get('ShaderName','');env='csgo_environment' in sh;al={'MASK':1,'BLEND':2}.get(mt.get('alphaMode'),0);m=dict(n=mt['name'],al=al,a=None,b=None,c=None)
    if 'water' in sh:m.update(al=0,agua=1,c=[.10,.16,.16])
    elif 'glass' in sh and al==2:m.update(al=2,c=[.02,.03,.03,.35])
    elif 'black' in sh:m['c']=[0,0,0]
    elif 'cz' in mt:m['c']=[mt['cz']]*3
    else:
        a=cor(mt,v,'1');b=None
        if a is None:print(M,'SEM COR',mt['name'],sh);m['c']=[.3,.3,.3]
        elif 'blend' in sh or I.get('F_LAYERS'):
            if max(e['B'].max() for e in g)>.12:b=cor(mt,v,'2')
        X=xf(F,V,'1' if env else '');Y=xf(F,V,'2') if env else X
        for e in g:e['U']=(np.c_[e['U'],np.ones(len(e['U']))]@X.T)[:,:2]
        if b is not None:q=Y@np.linalg.inv(X);m['x']=[round(float(z),5) for z in(q[0,0],q[0,1],q[1,0],q[1,1],q[0,2],q[1,2])]
        # quantas unidades cada volta da textura cobre e de quão perto se vê: o tamanho dela sai daí (um ponto da textura por ponto da tela)
        W=[];S=[]
        for e in g:
            p,q=e['P'][e['i']].reshape(-1,3,3),e['U'][e['i']].reshape(-1,3,2);ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);y,z=q[:,1]-q[:,0],q[:,2]-q[:,0];au=np.abs(y[:,0]*z[:,1]-y[:,1]*z[:,0]);ok=(ar>1e-3)&(au>1e-9);d=np.maximum(np.linalg.norm(np.maximum(np.abs(p.mean(1))-[2600,2600,300],0),axis=1),500) if PEC is None else np.full(len(p),240.)
            S+=list(np.sqrt(ar[ok]/au[ok])/d[ok]/.00085);W+=list(ar[ok]/d[ok]**2)
        if S:o=np.argsort(S);S=np.array(S)[o];W=np.cumsum(np.array(W)[o]);nec=S[np.searchsorted(W,.9*W[-1]).clip(0,len(S)-1)]
        else:nec=256
        for q,ch in(('a',a),('b',b)):
            if ch is None:continue
            im=CO[ch];s=min(max(im.shape[:2]),nec*1.1);s=1024 if s>=700 else 512 if s>=330 else 256;m[q]=poe(ch,im,s)
        if I.get('g_bModelTint1' if env else 'x',1)==0:m['st']=1
        if env:m['lu']=1
    if I.get('F_SELF_ILLUM') and F.get('g_flSelfIllumScale',1)>0:
        k=vt.ler(v['TextureParams'].get('g_tSelfIllumMask',''),512)
        if k is not None and k[...,:3].max()>8:m['e']=[poe(('m',v['TextureParams']['g_tSelfIllumMask']),k[...,:3],512)[1],round(float(F.get('g_flSelfIllumScale',1)*2**F.get('g_flSelfIllumBrightness',0)),3)]
    if al==1:m['r']=round(float(np.clip(F.get('g_flAlphaTestReference',.5),.2,.6)),3)
    mats.append(m)
# ---------- efeitos sem luz (nuvens, brilho do sol, vapor): textura x três máscaras que andam
fx=[];ix=[]
def alfa(nome,s=512):
    if not nome or 'default_mask' in nome:return -1
    im=vt.ler(nome,s)
    if im is None:print('sem máscara',nome);return -1
    return poe(('m',nome),np.dstack([im[...,0]]*3),s)[1]
for mt,v,e in FX:
    T,F,V,I=(v.get(k,{}) for k in('TextureParams','FloatParams','VectorParams','IntParams'));q=png(mt);c=None if q is None or max(q.shape[:2])<=4 else poe(('f',T['g_tColor']),q,512)[1];un='unlit' in v['ShaderName'];f=lambda k,d:round(float(F.get(k,d)),4);w=lambda k,d:[round(float(x),5) for x in V.get(k,d)[:2]]
    fx.append(dict(n=mt['name'],a=-1 if c is None else c,m=[-1]*3 if un else [alfa(T.get('g_tMask%d'%k)) for k in(1,2,3)],s=sum((w('g_vMask%dScale'%k,[1,1]) for k in(1,2,3)),[]),p=sum((w('g_vMask%dPanSpeed'%k,[0,0]) for k in(1,2,3)),[]),r=w('g_vTexCoordScrollSpeed',[0,0]),b=f('g_flColorBoost',1),o=f('g_flOpacityScale',1),ad=int(I.get('F_ADDITIVE_BLEND',0) or un and I.get('F_BLEND_MODE')==4),nb=int(I.get('g_bFogEnabled',1)),fr=[f('g_flFresnelMin',0),f('g_flFresnelMax',1),f('g_flFresnelExponent',.001),f('g_flFresnelFalloff',1)],fd=[f('g_flFadeMin',0),f('g_flFadeMax',1),f('g_flFadeDistance',1),f('g_flFadeFalloff',1)],t=[round(float(x),4) for x in e['t']]))
    if I.get('F_TWOTEXTURE') and T.get('g_tColor2'):x=vt.ler(T['g_tColor2'],512);fx[-1]['m'][0]=poe(('m',T['g_tColor2']),np.dstack([x[...,3]]*3),512)[1] if x is not None else -1
    q=fx.pop();ix.append(fx.index(q) if q in fx else len(fx));fx.extend([q] if ix[-1]==len(fx) else [])
# ---------- peças do mapa: recorta da luz do jogo só o pedaço de cada uma; a que não tem lugar na luz herda a do ponto mais próximo do mapa virado para o mesmo lado
AT=None
if PEC is not None:
    import gzip;from scipy.spatial import cKDTree;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    ir=OpenEXR.File(LM+'irradiance.exr').channels();ir=np.minimum(np.maximum(np.nan_to_num((ir['RGBA'] if 'RGBA' in ir else ir['RGB']).pixels[...,:3].astype('f4')),0),24);so=cv2.imread(LM+'direct_light_shadows.png',-1);so=so[...,2] if so.ndim==3 else so;R=ir.shape[0];RS=so.shape[0]/R
    b=open(VIS,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;o=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+o]);o+=8;W=np.frombuffer(np.asarray(mo.decode_vertex_buffer(H['nv'],24,b[o:o+H['tam'][0]])).tobytes(),np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)]));W=W[W['l'][:,0]<65535]
    AR=cKDTree(np.c_[W['p']/65535*H['ex']+np.array(H['mn']),W['n'][:,:3]/127*48].astype('f4'));CH=[] # [largura, altura, x0, y0, quem recebe, índices] em pontos da luz
    pin=lambda q:(ir[np.clip((q[:,1]*R).astype(int),0,R-1),np.clip((q[:,0]*R).astype(int),0,R-1)],so[np.clip((q[:,1]*R*RS).astype(int),0,so.shape[0]-1),np.clip((q[:,0]*R*RS).astype(int),0,so.shape[1]-1)])
    for mj,e in G:
        if 'black' in MT[mj][1].get('ShaderName',''):e['L']=None;continue
        if e['L'] is not None:
            q=e['L']*ESC*R;_,w=np.unique(np.round(q*4).astype(int),axis=0,return_inverse=True);w=w.ravel();T=w[e['i']].reshape(-1,3);n=w.max()+1;_,c=cc(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(n,n)),False);c=c[w]
            for k in np.unique(c):z=np.nonzero(c==k)[0];a,d=np.floor(q[z].min(0)).astype(int)-1,np.ceil(q[z].max(0)).astype(int)+1;f=None if max(d-a)<1000 else (lambda x:(np.median(x[0],0),np.median(x[1])))(pin(e['L'][z]*ESC));CH.append([*((d-a) if f is None else (4,4)),*a,e,z,f])
        else:
            k=np.c_[np.round(e['P']/24),np.argmax(np.abs(e['N']),1)*2+(np.take_along_axis(e['N'],np.argmax(np.abs(e['N']),1)[:,None],1)[:,0]>0)].astype(int);_,w=np.unique(k,axis=0,return_inverse=True);w=w.ravel()
            for c in range(w.max()+1):
                z=np.nonzero(w==c)[0];_,j=AR.query(np.r_[e['P'][z].mean(0),e['N'][z].mean(0)*48],k=12);a,d=pin(W['l'][j]/65534.);CH.append([4,4,0,0,e,z,(np.median(a,0),np.median(d))])
        e['LO']=e['L'];e['L']=np.zeros((len(e['P']),2))
    CH.sort(key=lambda c:-c[1]);LG=2048 if sum(c[0]*c[1] for c in CH)>4e5 else 1024;x=y=h=0;PO=[]
    for c in CH:
        if x+c[0]>LG:x=0;y+=h;h=0
        PO.append((x,y));x+=c[0];h=max(h,c[1])
    AL=max(64,(y+h+63)//64*64);AT=(np.zeros((AL,LG,3),'f4'),np.zeros((AL,LG),'u1'))
    for c,(x,y) in zip(CH,PO):
        w,h,a,d,e,z,f=c;yy,xx=np.mgrid[d:d+h,a:a+w].clip(0,R-1)
        if f is None:AT[0][y:y+h,x:x+w]=ir[yy,xx];AT[1][y:y+h,x:x+w]=so[((yy+.5)*RS).astype(int),((xx+.5)*RS).astype(int)]
        else:AT[0][y:y+h,x:x+w]=f[0];AT[1][y:y+h,x:x+w]=f[1]
        e['L'][z]=[(x+2)/LG,(y+2)/AL] if f is not None else (e['LO'][z]*ESC*R-[a,d]+[x,y])/[LG,AL]
    print(M,'luz',LG,AL,'pedaços',len(CH))
# ---------- junta: ordem opaco, recorte, transparente, efeito
todos=[(mats[j]['al'],j,e) for j,e in G]+[(3,len(mats)+ix[k],x[2]) for k,x in enumerate(FX)];todos.sort(key=lambda x:(x[0],x[1]));mn=np.min([e['P'].min(0) for _,_,e in todos],0);mx=np.max([e['P'].max(0) for _,_,e in todos],0);ex=mx-mn
DT=np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)]);VV=[];II=[];c=0;fi=[0]*4;ue={}
for _,j,e in todos:e['U']=e['U']-np.floor(e['U'].mean(0));ue[j]=max(ue.get(j,1e-3),float(np.abs(e['U']).max()))
for al,j,e in todos:
    n=len(e['P']);a=np.zeros(n,DT);a['p']=np.round((e['P']-mn)/ex*65535);a['m']=j;a['u']=np.round(e['U']*min(8192,32000/ue[j]));a['l']=65535 if e['L'] is None else np.round(np.clip(e['L']*(1 if PEC is not None else ESC),0,1)*65534).astype('u2')
    if al==3:C=e['C'] if e['C'] is not None else np.ones((n,4));a['t']=np.round(np.clip(np.c_[np.sqrt(np.clip(C[:,:3],0,1)),C[:,3] if C.shape[1]>3 else np.ones(n)],0,1)*255)
    else:a['t'][:,:3]=np.round(np.sqrt(np.clip(e['t'],0,1))*255);a['t'][:,3]=np.round(np.clip(e['B'],0,1)*255)
    a['n'][:,:3]=np.round(e['N']*127);VV.append(a);II.append(e['i']+c);c+=n;fi[al]+=len(e['i'])
for j,m in enumerate(mats+fx):m['ue']=round(min(8192,32000/ue[j]),4) if j in ue else 1
V=np.concatenate(VV);I=np.concatenate(II).astype('u4');u,inv=np.unique(V.view('V24').ravel(),return_inverse=True);I=inv[I].astype('u4');V=u.view(DT);a=0
for k in fi[:3]:
    if k:s=np.ascontiguousarray(I[a:a+k]);o=np.zeros_like(s);mo.optimize_vertex_cache(o,s,len(s),len(V));I[a:a+k]=o
    a+=k
_,pr=np.unique(I,return_index=True);od=I[np.sort(pr)];nv=np.zeros(len(V),'u4');nv[od]=np.arange(len(od));I=nv[I];V=V[od]
EV=bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V).view('u1').reshape(len(V),24),len(V),24));EI=bytes(mo.encode_index_buffer(np.ascontiguousarray(I),len(I),len(V)))
# ---------- luz gravada do cenário: em cima a cor (raiz cúbica de luz/24), embaixo a sombra do sol
if PEC is None:
    ir=OpenEXR.File(LM+'irradiance.exr').channels();ir=np.maximum(np.nan_to_num((ir['RGBA'] if 'RGBA' in ir else ir['RGB']).pixels[...,:3].astype('f4')),0)
    so=cv2.imread(LM+'direct_light_shadows.png',-1);so=so[...,2] if so.ndim==3 else so;s=min(1024,ir.shape[0]);ir=tam(np.minimum(ir,24),s);so=tam(so[...,None],s).reshape(s,s)
else:ir,so=AT
b=io.BytesIO();Image.fromarray(np.vstack([np.round(np.cbrt(ir/24)*255).astype('u1'),np.dstack([so]*3).astype('u1')])).save(b,'WEBP',quality=92,method=5)
lu=(so<128)&(ir.sum(-1)>.05);am=[round(float(x),4) for x in(np.median(ir[lu],0) if lu.sum()>50 else ir.reshape(-1,3)[ir.sum(-1).ravel()>.02].mean(0))]
b=[EV,EI,b.getvalue()]+LT[1024]+LT[512]+LT[256];h=dict(v=1,m=M,nv=len(V),ni=len(I),fx=fi,mn=[round(float(x),3) for x in mn],ex=[round(float(x),3) for x in ex],am=am,mat=mats,ef=fx,n=[len(LT[1024]),len(LT[512]),len(LT[256])],tam=[len(x) for x in b])
j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(SAI,'wb').write(b'FUN1'+struct.pack('<I',len(j))+j+b''.join(b))
print(M,'tri',[x//3 for x in fi],'vert',len(V),'mat',len(mats),'ef',len(fx),'tex',h['n'],'ar',am,'%.2f MB'%(os.path.getsize(SAI)/1e6),'malha %.2f'%((len(EV)+len(EI))/1e6),'de',np.round(mn),'a',np.round(mx),flush=True)
