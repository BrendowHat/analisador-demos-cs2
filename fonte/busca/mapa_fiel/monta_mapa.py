# mapa do jogo -> <mapa>.vis (malha) + <mapa>.tex (cores até 1024, relevo, altura e oclusão) + lista de materiais no .luz
import sys,io,os,re,json,gzip,struct,runpy,numpy as np,meshoptimizer as mo
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import vt
M=sys.argv[1];ORIG='/root/v18site/busca/';SAI=sys.argv[2] if len(sys.argv)>2 else '/root/vis/novo/';os.makedirs(SAI,exist_ok=True);vt.mapa(M)
def parte(b):
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);o=8+n;r=[]
    for k in h.get('tam',[]):r.append(b[o:o+k]);o+=k
    return h,r,b[8+n:],b[:4]
def junta(mg,h,b):j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);return mg+struct.pack('<I',len(j))+j+b
R=subprocess=None;GIT='/home/claude/analisador-demos-cs2'
import subprocess
velho=lambda f:subprocess.run(['git','-C',GIT,'show',f'42373e1:busca/{f}'],capture_output=True).stdout # sempre a versão anterior, para poder rodar de novo
Hv,Bv,_,_=parte(velho(M+'.vis'));Ht,Bt,_,_=parte(velho(M+'.tex'));Hl,_,Rl,ml=parte(open(ORIG+M+'.luz','rb').read());_,_,_,_=0,0,0,0
Hl0=parte(velho(M+'.luz'))[0];MT=[dict(t) for t in Hl0['mat']]
g=runpy.run_path('/root/vis/pack.py',run_name='pacote');mats,G,D=g['mats'],g['G'],g['D'];V_=list(mats.values());NM=list(mats);NV=len(MT);import pickle;pickle.dump(mats,open(SAI+M+'.mats','wb'))
for nm in NM[NV:]:
    mt,v=mats[nm][1:];MT.append(dict(n=nm.rsplit('/',1)[-1][:-5],a=None,b=None,m=None,al=2 if mt.get('alphaMode')=='BLEND' else 1 if mt.get('alphaMode')=='MASK' or v.get('IntParams',{}).get('F_ALPHA_TEST') else 0,s=.1,fb=0,t1=[1,1,1],t2=[1,1,1],c=[122,116,106],d=None))
for _,_,v in V_:
    for k in('TextureParams','IntParams','FloatParams','VectorParams'):v.setdefault(k,{})
    v.setdefault('ShaderName','')
esc=json.load(open(f'/root/vis/{M}.esc')) if os.path.exists(f'/root/vis/{M}.esc') else 1.14284
cel=np.fromfile(f'/root/vis/{M}.cels','<f4').reshape(-1,3)
# tipo de mistura dos decalques: 3 multiplica o que está embaixo
for t,(i,mt,v) in zip(MT,V_):
    if 'overlay' in v['ShaderName'] and v['IntParams'].get('F_BLEND_MODE')==3:t['al']=3
    for k in('e','rl','bl','uv','ue','j3'):t.pop(k,None)
# área de cada material perto de onde se anda
from scipy.spatial import cKDTree
kd=cKDTree(cel);ar=np.zeros(len(MT));um=np.zeros(len(MT))
for x in G:
    T=x[1][x[7]].reshape(-1,3,3);a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1).sum()/2;d=kd.query(x[1][::max(1,len(x[1])//6)])[0].min();ar[x[0]]+=a/(1+(d/400)**2);um[x[0]]=max(um[x[0]],np.abs(x[3]).max())
# ---------- texturas
Tx={};L={1024:[],512:[],256:[]};velhas={}
def grande(k,im,s,op):
    if k in Tx:return Tx[k]
    f=Image.BOX if min(im.size)>=s else Image.BICUBIC
    if op:a=np.array(im.convert('RGB').resize((s,s),f))
    else:im=im.convert('RGBA');r=np.array(im.convert('RGB').resize((s,s),f));al=np.array(im.getchannel('A').resize((s,s),f));p=np.array(im.resize((s,s),f));r=np.where(al[...,None]>7,p[...,:3],r);a=np.dstack([r,al]).astype('u1')
    L[s].append((a,op));Tx[k]=[s,len(L[s])-1];return Tx[k]
def copia(r,op): # textura que já estava boa no arquivo antigo
    k=('v',*r)
    if k not in Tx:b=Bt[r[1]+(0 if r[0]==512 else Ht['n512'])];L[r[0]].append((b,None));Tx[k]=[r[0],len(L[r[0]])-1]
    return Tx[k]
CORN=('g_tColor','g_tColor1','g_tColorA','g_tLayer1Color')
import glob;OBJ={f.rsplit('/',1)[-1][:-4]:f for f in glob.glob('/root/vis/obj/**/*.png',recursive=True)}
def arquivo(t):
    b=t.rsplit('/',1)[-1].rsplit('.',1)[0]
    if b in OBJ or b.lower() in OBJ:return OBJ.get(b) or OBJ[b.lower()]
    for q in(b,b.lower()):
        if os.path.exists('/root/vis/'+D+q+'.png'):return '/root/vis/'+D+q+'.png'
ped=[]
for i,(t,(_i,mt,v)) in enumerate(zip(MT,V_)):
    T=v['TextureParams'];sh=v['ShaderName'];bl='environment_blend' in sh
    for q in 'abe':
        nome={'a':next((T[c] for c in CORN if T.get(c)),None),'b':T.get('g_tColor2') if bl else T.get('g_tLayer2Color') if v['IntParams'].get('F_LAYERS') else T.get('g_tColorB'),'e':T.get('g_tColor3') if bl and v['IntParams'].get('F_ENABLE_LAYER_3') else None}[q]
        if q!='e' and not t.get(q) and not(q=='b' and nome) and not(i>=NV and nome):continue
        if q=='e' and not nome:continue
        ped.append((ar[i],i,q,nome,arquivo(nome) if nome else None))
ped.sort(key=lambda x:-x[0]);n10=0;vis=set()
for a,i,q,nome,f in ped:
    t=MT[i];op=t['al']==0
    if not f and nome and q!='a':f=nome
    if not f:
        if q!='e' and t.get(q):t[q]=copia(t[q],op)
        continue
    k=(f,op)
    if k in Tx:t[q]=Tx[k];(q=='b' and not t.get('d') and t.update(d=next((y['d'] if y.get('b')==Tx[k] else y['c'] for y in MT if y is not t and (y.get('b')==Tx[k] and y.get('d') or y.get('a')==Tx[k])),[150,140,130])));(i>=NV and t['c']==[122,116,106] and t.update(c=next((y['c'] for y in MT if y.get('a')==Tx[k] and y is not t),t['c'])));continue
    im=Image.open(f) if f.endswith('.png') else (lambda x:None if x is None else Image.fromarray(x))(vt.ler(f))
    if im is None:continue
    m=min(im.size);v0=(t.get(q) or [512 if a>2e5 else 256])[0]
    if m<=4 and t.get(q):t[q]=copia(t[q],op);continue
    s=1024 if m>=1024 and n10<(110 if op else 124) else 512 if m>=512 and (v0==512 or a>3e4) else v0
    n10+=s==1024;t[q]=grande(k,im,s,op)
    if i>=NV and q in 'ab' or q=='b' and not t.get('d'):x=np.asarray(im.convert('RGBA').resize((64,64)))/255.;w=x[...,3:] if not op and x[...,3].sum()>1 else np.ones((64,64,1));t['c' if q=='a' else 'd']=[int(z) for z in ((x[...,:3]**2.2*w).sum((0,1))/w.sum())**(1/2.2)*255]
for t,(_i,mt,v) in zip(MT,V_):
    n=v['TextureParams'].get('g_tBlendModulation')
    if not n or not t.get('b') or not v['IntParams'].get('F_FANCY_BLENDING'):t['m']=None;continue
    k=('m',n)
    if k not in Tx:
        x=vt.ler(n,512)
        if x is None:t['m']=None;continue
        if v['IntParams']['F_FANCY_BLENDING']==3:x[...,1]=x[...,3]
        L[512].append((x[...,:3],True));Tx[k]=[512,len(L[512])-1]
    t['m']=Tx[k];t['s']=-1 if v['IntParams']['F_FANCY_BLENDING']==1 else round(float(v['FloatParams'].get('g_flBlendSoftness',.5)),4)
# ---------- relevo (x,y), altura e oclusão, em quatro quadros cinza
TN={};LN=[];pn=[]
for i,(t,(_i,mt,v)) in enumerate(zip(MT,V_)):
    if t['al']>=2:continue
    T=v['TextureParams'];env='csgo_environment' in v['ShaderName']
    cam=[('1','g_tNormal1','g_tHeight1','g_tColor1')]+([('2','g_tNormal2','g_tHeight2','g_tColor2')] if t.get('b') else [])+([('3','g_tNormal3','g_tHeight3','g_tColor3')] if t.get('e') else []) if env else [('1',next((T[k] for k in('g_tNormal','g_tLayer1NormalRoughness','g_tNormalA') if T.get(k)),None),None,None)]+([('2',T.get('g_tLayer2NormalRoughness'),None,None)] if t.get('b') else [])
    for j,(L_,n,h,c) in enumerate(cam):
        if env:tr=(T.get(n),T.get(h),T.get(c),'a')
        else:tr=(n,None,T.get('g_tAmbientOcclusion') or T.get('g_tLayer1AmbientOcclusion'),'r')
        if not tr[0] or ('default_normal' in tr[0] and not env):continue
        pn.append((ar[i]*(6 if t.get('b') and env else 1),i,j,tr))
pn.sort(key=lambda x:-x[0]);uso=[]
for a,i,j,tr in pn:
    if tr not in TN:
        if len(TN)>=190 or a<4e3:continue
        TN[tr]=len(TN)
    MT[i].setdefault('rl',[-1,-1,-1])[j]=TN[tr]
def rel(tr):
    n=vt.ler(tr[0],512);h=vt.ler(tr[1],512) if tr[1] else None;c=vt.ler(tr[2],512) if tr[2] else None;o=np.full((1024,1024),255,'u1')
    if n is None:n=np.full((512,512,4),(128,128,255,255),'u1')
    o[:512,:512]=n[...,0];o[:512,512:]=n[...,1];o[512:,:512]=h[...,0] if h is not None else 128
    if c is not None:o[512:,512:]=c[...,3 if tr[3]=='a' else 0]
    b=io.BytesIO();Image.fromarray(o).save(b,'WEBP',quality=72,method=4);return b.getvalue()
def web(x):
    if x[1] is None:return x[0]
    b=io.BytesIO();Image.fromarray(x[0]).save(b,'WEBP',quality=80,alpha_quality=80,method=4,exact=True);return b.getvalue()
with ThreadPoolExecutor(2) as ex:NB=list(ex.map(rel,TN));CB=[list(ex.map(web,L[s])) for s in(1024,512,256)]
b=sum(CB,[])+NB;open(SAI+M+'.tex','wb').write(junta(b'VIS1',dict(m=M,v=2,n1024=len(CB[0]),n512=len(CB[1]),n256=len(CB[2]),nn=len(NB),tam=[len(x) for x in b]),b''.join(b)))
# ---------- parâmetros de mistura e escala
def xf(F,V,L_):
    s=V.get('g_vTexCoordScale'+L_,[1,1]);c=V.get('g_vTexCoordCenter'+L_,[.5,.5]);o=V.get('g_vTexCoordOffset'+L_,[0,0]);r=np.radians(F.get('g_flTexCoordRotation'+L_,0));C,S=np.cos(r),np.sin(r)
    return [round(float(x),5) for x in(C*s[0],-S*s[1],S*s[0],C*s[1],c[0]+o[0]+S*c[1]-C*c[0],c[1]+o[1]-S*c[0]-C*c[1])]
ID=[1,0,0,1,0,0]
for i,(t,(_i,mt,v)) in enumerate(zip(MT,V_)):
    F,V,I=v['FloatParams'],v['VectorParams'],v['IntParams'];sh=v['ShaderName'];bl='environment_blend' in sh
    if 'csgo_environment' in sh:
        u=[xf(F,V,x) for x in('123' if t.get('e') else '12' if t.get('b') else '1')]
        if any(x!=ID for x in u):t['uv']=u
    if bl and t.get('b'):
        f=lambda k,d:float(F.get(k,d))
        t['bl']=[2 if I.get('F_USE_NEW_BLENDING') else 1]+[round(x,4) for x in(f('g_flBlendSoftness2',.01),f('g_flBlendSoftness3',.01),f('g_flHeightMapScale1',1),f('g_flHeightMapZeroPoint1',.5),f('g_flHeightMapScale2',1),f('g_flHeightMapZeroPoint2',.5),f('g_flHeightMapScale3',1),f('g_flHeightMapZeroPoint3',.5),f('g_flUnderlyingHeightMapInfluence2',1),f('g_flUnderlyingHeightMapInfluence3',1),f('g_flMaskWithHeight2',0),f('g_flMaskWithHeight3',0))]
        for L_ in '23':
            if I.get('F_BLEND_BY_FACING_DIRECTION_'+L_) and (L_=='2' or t.get('e')):t['fd'+L_]=[round(float(x),4) for x in(*V.get('g_vFacingDirection'+L_,[0,0,1])[:3],F.get('g_vFacingDirectionMaskNormalMapStrength'+L_,1),F.get('g_flFacingDirectionMaskSpread'+L_,.5),F.get('g_vFacingDirectionMaskSoftness'+L_,.1))]
    t['ue']=int(min(8192,32000/max(um[i],1e-3)))
if os.environ.get('SO_TEX'):
    Hl['mat']=MT;open(SAI+M+'.luz','wb').write(gzip.compress(junta(ml,Hl,Rl),9,mtime=0));print(M,'só texturas',len(NB),[len(x) for x in CB],'%.1f MB'%(os.path.getsize(SAI+M+'.tex')/1e6));sys.exit()
# ---------- malha
MP=json.load(open(f'/root/vis/{M}.mapa')) if os.path.exists(f'/root/vis/{M}.mapa') else {};MK={}
_r=np.random.default_rng(1).random((16,2));_r=np.where(_r.sum(1,keepdims=True)>1,1-_r,_r);BC=np.c_[1-_r.sum(1),_r].astype('f4')
def mascara(x):
    k=NM[x[0]];n=len(x[1]);v=V_[x[0]][2];env='csgo_environment' in v['ShaderName'];T,F=v['TextureParams'],v['FloatParams']
    if np.abs(np.asarray(x[6])-1).max()<.02 or not(k in MP or env):return np.ones(n)
    if k not in MK:
        nome=T.get('g_tHeight1') if env else T.get('g_tTintMask');im=vt.ler(nome,256) if nome else None
        MK[k]=None if im is None else np.clip(((im[...,1 if env else 0]/255.-.5)*F.get('g_fTintMaskContrast1',1)+.5)*F.get('g_fTintMaskBrightness1',1),0,1).astype('f4')
    m=MK[k]
    if m is None:return np.ones(n)
    I=x[7].reshape(-1,3);U=np.asarray(x[3],'f4')[I];P=x[1][I];a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)+1e-6;q=np.einsum('sk,tkd->tsd',BC,U);q-=np.floor(q);z=m[np.minimum((q[...,1]*256).astype(int),255),np.minimum((q[...,0]*256).astype(int),255)].mean(1);w=np.zeros(n);s=np.zeros(n)
    for j in range(3):w+=np.bincount(I[:,j],a,n);s+=np.bincount(I[:,j],a*z,n)
    return np.round(s/np.maximum(w,1e-9)*32)/32
G.sort(key=lambda x:(MT[x[0]]['al'],x[0]));mn=np.min([x[1].min(0) for x in G],0);ex=float(np.max([x[1].max(0) for x in G],0).__sub__(mn).max());VV=[];I=[];c=0;fx=[0]*4
DT=np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)])
for x in G:
    n=len(x[1]);a=np.zeros(n,DT);t=MT[x[0]];a['p']=np.round((x[1]-mn)/ex*65535);B=np.asarray(x[5]);B=B if B.ndim==2 else np.c_[B,B*0];a['m']=x[0]|(np.round(np.clip(B[:,1],0,1)*127).astype('u2')<<9);a['u']=np.clip(np.round(x[3]*t['ue']),-32767,32767)
    a['l']=np.round(np.clip(x[4]*esc,0,1)*65534).astype('u2') if x[4] is not None else 65535
    a['t'][:,:3]=np.round(np.sqrt(np.clip(np.asarray(x[6]),0,1))*255);a['t'][:,3]=np.round(np.clip(B[:,0],0,1)*255);a['n'][:,:3]=np.round(x[2]*127);a['n'][:,3]=np.round(mascara(x)*126)+1
    if t['al']>=2:a['t'][:,3]=np.round(np.clip(x[8],0,1)*255) if len(x)>8 and x[8] is not None else 255
    VV.append(a);I.append(x[7]+c);c+=n;fx[t['al']]+=len(x[7])
del G;V=np.concatenate(VV);del VV;I=np.concatenate(I).astype('u4');u,inv=np.unique(V.view('V24').ravel(),return_inverse=True);I=inv[I].astype('u4');V=u.view(DT);a=0
for k in fx:
    if k:s=np.ascontiguousarray(I[a:a+k]);o=np.zeros_like(s);mo.optimize_vertex_cache(o,s,len(s),len(V));I[a:a+k]=o
    a+=k
_,pri=np.unique(I,return_index=True);od=I[np.sort(pri)];nv=np.full(len(V),0,'u4');nv[od]=np.arange(len(od));I=nv[I];V=V[od]
EV=bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V).view('u1').reshape(len(V),24),len(V),24));EI=bytes(mo.encode_index_buffer(np.ascontiguousarray(I),len(I),len(V)));b=[EV,EI,Bv[2],Bv[3]]
Hv.update(nv=len(V),ni=len(I),sz=24,fx=fx,mn=[float(x) for x in mn],ex=ex,mat=MT,v=2,tam=[len(x) for x in b]);z=gzip.compress(junta(b'VIS1',Hv,b''.join(b)),6,mtime=0);open(SAI+M+'.vis','wb').write(z)
Hl['mat']=MT;open(SAI+M+'.luz','wb').write(gzip.compress(junta(ml,Hl,Rl),9,mtime=0))
print(M,'tri',len(I)//3,'vert',len(V),'vis %.1f MB'%(len(z)/1e6),'tex %.1f MB'%(os.path.getsize(SAI+M+'.tex')/1e6),'cores',[len(x) for x in CB],'relevo',len(NB),'camada3',sum('e' in t for t in MT),'multiplica',sum(t['al']==3 for t in MT),flush=True)
