# reflexos do mapa -> busca/<mapa>.ref : imagens de reflexo por nível, volumes, e rugosidade/metal de cada material que reflete no jogo
# (cópias com o prefixo ref_: para rodar, ponha estes arquivos juntos como base.py, cubos.py, kv.py e vm.py; vt.py é o leitor de texturas do mapa)
import sys,io,gzip,pickle
sys.path.insert(0,'/root/ref')
from vm import *
import kv,vt,cubos as cb,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
m=sys.argv[1];SAI=sys.argv[2] if len(sys.argv)>2 else '/root/ref/sai/';os.makedirs(SAI,exist_ok=True);vt.mapa(m);T=mats(m);H=parte(f'/tmp/mapas/{m}.vis')
R=pickle.load(open(f'/root/ref/{m}.vm','rb'));POR=collections.defaultdict(list)
for p,x in R.items():POR[p.rsplit('/',1)[-1][:-5]].append(x)
falta=[];C_={}
def cru(t,s=512):
    if t not in C_:
        b=vt.bruto(t);x=None
        if b is None:falta.append(t)
        else:
            try:x=vt.rapido(b,s,False)
            except Exception as e:x=None
            if x is None:
                x=lento(t)
        C_[t]=x
    return C_[t]
def lento(t): # formato raro: usa o Source 2 Viewer
    try:
        q='/tmp/lt/'+t+'_c';os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(vt.bruto(t));subprocess.run(['/tmp/s2v/Source2Viewer-CLI','-i',q,'-o','/tmp/lt/out/','-d','--texture_decode_flags','none'],capture_output=True);import glob
        f=glob.glob('/tmp/lt/**/'+t.rsplit('/',1)[-1][:-5]+'*.png',recursive=True);return np.array(Image.open(f[0]).convert('RGBA'))
    except Exception as e:print('nao li',t[-50:],repr(e)[:60]);return None
IBL1={'csgo_complex','csgo_simple','csgo_environment','csgo_environment_blend','csgo_static_overlay','csgo_foliage','csgo_glass','csgo_simple_2way_blend','csgo_simple_3layer_parallax'}
def camadas(x): # [(rugosidade: textura, brilho, contraste), (metal: textura, canal) ou número]
    s=x['sh'][:-4];I,F,V,t=x['I'],x['F'],x['V'],x['T']
    if 'environment' in s:
        r=[]
        for l in'123':
            if t.get('g_tNormal'+l):r.append((t['g_tNormal'+l],(F.get('g_fTextureRoughnessBrightness'+l,1.),),F.get('g_fTextureRoughnessContrast'+l,1.),(t['g_tHeight'+l],3) if I.get('g_bMetalness'+l,1) and t.get('g_tHeight'+l) else 0.))
        return r
    if 'lightmapped' in s:
        r=[]
        for l in'12':
            n=t.get(f'g_tLayer{l}NormalRoughness');b=V.get(f'g_vLayer{l}RoughnessBrightnessContrast',[0,1])
            if n:r.append((n,b[0],b[1],F.get('g_flMetalness',0.)))
        return r
    if '2way' in s:return [(t['g_tNormal'+l],0,1,F.get('g_flMetalness'+l,0.)) for l in'AB' if t.get('g_tNormal'+l)]
    n=t.get('g_tNormal') or t.get('g_tNormal1') or t.get('g_tNormalRoughness')
    b=V.get('g_vRoughnessAdjustBrightnessContrast',[0,1])
    if 'foliage' in s or 'overlay' in s: # nestes, como nos environment, o brilho multiplica: ((v-.5)*contraste+.5)*brilho
        l='1' if t.get('g_tNormal1') and not t.get('g_tNormal') else ''
        b=[(F.get('g_fTextureRoughnessBrightness'+l,1.),),F.get('g_fTextureRoughnessContrast'+l,1.)]
        if l:return [(n,b[0],b[1],(t['g_tHeight1'],3) if I.get('g_bMetalness1',1) and t.get('g_tHeight1') else 0.)]
    if s=='csgo_glass':mt=(t['g_tGlassDust'],3,*V.get('g_flTranslucencyRemap',[0.,1.])[:2])
    elif t.get('g_tMetalness'):mt=(t['g_tMetalness'],1)
    elif I.get('F_METALNESS_TEXTURE') and t.get('g_tColor'):mt=(t['g_tColor'],3)
    else:mt=F.get('g_flMetalness',0.)
    return [(n,b[0],b[1],mt)] if n else []
def modo(x):
    s=x['sh'][:-4]
    if s=='csgo_static_overlay':return 3 if x['I'].get('F_LIT') and x['I'].get('F_BLEND_MODE',0)!=3 else 0
    if s in IBL1:return 3
    if 'water' in s or 'liquid' in s:return 3
    return int(x['I'].get('F_SPECULAR_INDIRECT',0)==1)+2*int(x['I'].get('F_SPECULAR_DIRECT',0)==1)
def red(a,s=512):
    if a.shape[0]==s and a.shape[1]==s:return a
    return np.asarray(Image.fromarray(a).resize((s,s),Image.BOX if min(a.shape[:2])>=s else Image.BICUBIC))
TX={};IM=[]
def camada(c):
    n,b,k,mt=c
    if c in TX:return TX[c]
    x=cru(n);r=np.full((8,8),128,'u1') if x is None else x[...,2];r=np.clip(((r/255.-.5)*k+.5)*b[0] if isinstance(b,tuple) else ((r/255.-.5)+b)*k+.5,0,1);r=np.round(r*255).astype('u1')
    if isinstance(mt,tuple):
        y=cru(mt[0]);g=np.zeros((8,8),'u1') if y is None else y[...,mt[1]]
        if len(mt)>2:g=np.round(np.clip(mt[2]+(mt[3]-mt[2])*(g/255.),0,1)*255).astype('u1')
    else:g=np.full((8,8),int(round(mt*255)),'u1')
    if r.std()<3 and g.std()<3:q=[-1,round(float(r.mean()/255),3),round(float(g.mean()/255),3)]
    else:
        IM.append((np.ascontiguousarray(r),np.ascontiguousarray(g)));q=[len(IM)-1,round(float(r.mean()/255),3),round(float(g.mean()/255),3)]
    TX[c]=q;return q
MT=[];cnt=collections.Counter()
for t in T:
    X=POR.get(t['n'],[])
    if len(X)>1:X=[x for x in X if (t['al']==2)==bool('glass' in x['sh'] or x['I'].get('F_TRANSLUCENT') or 'overlay' in x['sh'])] or X
    if not X:MT.append(0);continue
    x=X[0];M=modo(x);s=x['sh'][:-4]
    if not M:MT.append(0);cnt['sem']+=1;continue
    L=[camada(c) for c in camadas(x)][:3];o=dict(m=M,c=L or [[-1,.5,0]])
    if s=='csgo_glass':
        p=cru(x['T']['g_tGlassDust'],256);v=cru(x['T']['g_tGlassTintColor'],256);q=x['V'].get('g_flTranslucencyRemap',[0,1])
        a=q[0]+(q[1]-q[0])*p[...,3:]/255.;lin=lambda z:(z/255.)**2.2
        dc=[round(float(z),3) for z in (lin(p[...,:3])*(a+1e-4)).sum((0,1))/(a+1e-4).sum()];tc=[round(float(z),3) for z in lin(v[...,:3]).mean((0,1))]
        o['v']=[*dc,0,*tc,0];print('vidro',t['n'],t['a'],o)
    elif 'water' in s or 'liquid' in s:o['v']=[0,0,0,0,1,1,1,1];o['c']=[[-1,.1,0]];print('agua',t['n'],t['al'],t['c'])
    cnt[s,M]+=1;MT.append(o)
print(m,'reflete',sum(x!=0 for x in MT),'de',len(MT),dict(cnt),'imagens',len(IM),'faltam',len(set(falta)),pak.paks({f+'_c' for f in falta if f+'_c' in pak.F}))
if '-q' in sys.argv:sys.exit()
# ---- cubos
b,E,arq=cb.traz(m);w,D,f,N=cb.niveis(b);co=re.findall(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?',cb.sh(arq).split('coefficients:')[1].split(']')[0]);co=[float(x) for x in co];assert len(co)==27*D,(len(co),D)
vs=cb.volumes(E,b,co);us=sorted({v['k'] for v in vs});nv={k:i for i,k in enumerate(us)};NL=6;DR=[cb.dirs(256>>l) for l in range(NL)]
def um(k):return [cb.oct(cb.cubo(N,l,k),256>>l,DR[l]) for l in range(NL)]
with ThreadPoolExecutor(4) as ex:OC=list(ex.map(um,us))
A=np.concatenate([o[0].reshape(-1,3) for o in OC]);MX=[float(np.clip(np.quantile(o[0].max(2),.998),.05,64)) for o in OC];print('faixa',np.round(sorted(MX),2)[::8],'mediana',np.median(A.mean(1)),'max',A.max())
cols=int(np.ceil(len(us)/16));IMG=[]
def web(a,q):
    o=io.BytesIO();Image.fromarray(a).save(o,'WEBP',quality=q,method=4);return o.getvalue()
for l in range(NL):
    s=256>>l;ln=int(np.ceil(len(us)/cols));g=np.zeros((ln*s,cols*s,3),'u1')
    for i,o in enumerate(OC):g[(i//cols)*s:(i//cols+1)*s,(i%cols)*s:(i%cols+1)*s]=np.round(np.clip(o[l]/MX[i],0,1)**(1/3)*255)
    IMG.append(web(g,88 if l<2 else 95))
if '-v' in sys.argv:Image.fromarray(np.concatenate([np.round(np.clip(o[0]/MX[i],0,1)**(1/3)*255).astype('u1') for i,o in enumerate(OC[:6])],1)).save(f'/tmp/oct_{m}.png')
def bri(p):r,g=p;return web(np.concatenate([red(r),red(g)],1),70)
with ThreadPoolExecutor(4) as ex:BR=list(ex.map(bri,IM))
# ---- grade: até 8 volumes por célula de 128, na ordem do jogo
h=H;ex_=h['ex'];mn=np.array(h['mn']);cs=[]
for v in vs:c=np.array([[x,y,z] for x in(v['a'][0],v['b'][0]) for y in(v['a'][1],v['b'][1]) for z in(v['a'][2],v['b'][2])])@v['R'].T+v['o'];cs+=[c.min(0),c.max(0)]
P=128.;g0=np.maximum(np.min(cs,0),mn);g1=np.minimum(np.max(cs,0),mn+ex_);g0=np.floor(g0/P)*P;d=np.ceil((g1-g0)/P).astype(int)
while np.prod(d)>200000:P*=1.25;d=np.ceil((g1-g0)/P).astype(int)
z,y,x=np.meshgrid(*[np.arange(k) for k in d[::-1]],indexing='ij');X=np.stack([x,y,z],-1).reshape(-1,3)*P+P/2+g0;G=np.full((len(X),8),255,'u1');n=np.zeros(len(X),int);ok=np.zeros(len(X),bool);es=0
for i,v in enumerate(vs):
    q=(X-v['o'])@v['R'];e=np.abs(v['R']).sum(0)*P/2;toca=((q+e>v['a'])&(q-e<v['b'])).all(1)&~ok;es+=(toca&(n>=8)).sum();j=np.where(toca&(n<8))[0];G[j,n[j]]=i;n[j]+=1;ok|=((q-e>=v['a']+v['f'])&(q+e<=v['b']-v['f'])).all(1)
print('grade',d,P,'volumes',len(vs),'media',n[n>0].mean().round(2),'estouro',es,'KB imagens',[len(x)//1024 for x in IMG],'brilho',sum(map(len,BR))//1024)
rd=lambda a,k=3:[round(float(x),k) for x in a]
VL=[dict(c=nv[v['k']],o=rd(v['o']),r=rd(v['R'].T.ravel(),6),a=rd(v['a']),b=rd(v['b']),f=rd(1/v['f'],5),n=rd(v['n'],5)) for v in vs]
Bs=[*IMG,G.tobytes(),*BR];hd=dict(m=m,v=1,nc=len(us),cols=cols,nl=NL,mx=[round(x,3) for x in MX],g=[rd(g0),[int(x) for x in d],P],vol=VL,mat=MT,nb=len(BR),tam=[len(x) for x in Bs]);j=json.dumps(hd,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
o=b'REF1'+struct.pack('<I',len(j))+j+b''.join(Bs);open(SAI+m+'.ref','wb').write(o);print(m,'.ref %.1f MB'%(len(o)/1e6),flush=True)
