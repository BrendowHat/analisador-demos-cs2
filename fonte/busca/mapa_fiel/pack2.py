# geometria + luz -> <mapa>.vis ; texturas -> <mapa>.tex
import sys,io,struct,json,gzip,pickle,os,numpy as np,meshoptimizer as mo,OpenEXR,cv2
from PIL import Image
M=sys.argv[1];D='d2m/maps/de_dust2/worldnodes/' if M=='de_dust2' else f'{M}x/maps/{M}/worldnodes/';J=json.load(open(D+'n0.gltf'));mats,G=pickle.load(open(f'{M}.pk','rb'))
# a tinta do modelo só pega onde a máscara do material deixa (masc.py)
if os.path.exists(f'{M}.masc'):
    _F=json.load(open(f'{M}.masc'));_k=list(mats);G=[(*g[:6],1+(np.array(g[6])-1)*_F.get(_k[g[0]],1),*g[7:]) for g in G]
nomes={}
for im in J.get('images',[]):nomes[im['uri'].rsplit('.',1)[0].lower()]=im['uri']
arq=lambda t:(lambda b:nomes.get(b) or (b+'.png' if os.path.exists(D+b+'.png') else None))(t.rsplit('.',1)[0].lower()) if t else None
def cor(mt):
    t=mt.get('pbrMetallicRoughness',{}).get('baseColorTexture');return J['images'][J['textures'][t['index']]['source']]['uri'] if t else None
area=np.zeros(len(mats))
for g in G:
    T=g[1][g[7]].reshape(-1,3,3);area[g[0]]+=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1).sum()/2
Tx={};fal=set()
def tex(u,gr,cn=False):
    if not u or not os.path.exists(D+u):
        if u:fal.add(u)
        return None
    k=(u,cn)
    if k not in Tx:Tx[k]=[gr,None]
    Tx[k][0]=Tx[k][0] or gr;return k
R=[]
for nm,(i,mt,v) in mats.items():
    tp=v.get('TextureParams',{});fp=v.get('FloatParams',{});ip=v.get('IntParams',{});sh=v.get('ShaderName','');gr='lightmapped' in sh or area[i]>6e4
    a=cor(mt);b=arq(tp.get('g_tLayer2Color')) if ip.get('F_LAYERS') else arq(tp.get('g_tColor2','').rsplit('/',1)[-1] or None) if sh=='csgo_environment_blend.vfx' and os.path.exists(f'{M}.masc') else None;m=arq(tp.get('g_tBlendModulation')) if b else None
    al=2 if mt.get('alphaMode')=='BLEND' else 1 if mt.get('alphaMode')=='MASK' or ip.get('F_ALPHA_TEST') else 0
    t1=v.get('VectorParams',{}).get('g_vLayer1Tint',[1]*4)[:3] if 'lightmapped' in sh else [1]*3;t2=v.get('VectorParams',{}).get('g_vLayer2Tint',[1]*4)[:3]
    R.append(dict(n=nm,a=tex(a,gr),b=tex(b,gr),m=tex(m,False,True),al=al,s=fp.get('g_flBlendSoftness',.1),fb=ip.get('F_FANCY_BLENDING',0),t1=t1,t2=t2))
S={512:[],256:[]}
med={}
for (u,cn),q in Tx.items():
    im=Image.open(D+u).convert('RGBA');s=512 if q[0] else 256;a=np.array(im.resize((s,s),Image.BOX if min(im.size)>=s else Image.BICUBIC))
    lin=(a[...,:3]/255.)**2.2;w=a[...,3:]/255.;med[(u,cn)]=((lin*w).sum((0,1))/max(1e-3,w.sum()))**(1/2.2)*255
    q[1]=(s,len(S[s]));o=io.BytesIO();Image.fromarray(a).save(o,'WEBP',quality=82,alpha_quality=80,method=4,exact=False);S[s].append(o.getvalue())
ref=lambda k:list(Tx[k][1]) if k else None
vz=lambda k:k is not None and max(med[k])<=2 and Image.open(D+k[0]).size==(1,1)
for r in R:
    if vz(r['a']):r['a']=None
    if vz(r['b']):r['b']=None
    if vz(r['m']):r['m']=None
MT=[dict(n=r['n'].rsplit('/',1)[-1][:-5],a=ref(r['a']),b=ref(r['b']),m=ref(r['m']),al=r['al'],s=round(r['s'],3),fb=r['fb'],t1=[round(x,3) for x in r['t1']],t2=[round(x,3) for x in r['t2']],c=[int(x) for x in med[r['a']]] if r['a'] else ([12,12,13] if 'black' in r['n'] else [122,116,106]),d=[int(x) for x in med[r['b']]] if r['b'] else None) for r in R]
# vértices
import vpk,subprocess,re
_p=vpk.open(f'/mnt/user-data/uploads/csgo/maps/{M}.vpk');open('/tmp/w.vwrld_c','wb').write(_p[f'maps/{M}/world.vwrld_c'].read());_t=subprocess.run('/root/g3d/cli/Source2Viewer-CLI -i /tmp/w.vwrld_c -b DATA',shell=True,capture_output=True,text=True).stdout
esc=max(float(x) for x in re.findall(r'm_vLightmapUvScale = \[ ([\d.]+)',_t));print('escala da luz',esc);open(f'{M}.esc','w').write(str(esc))
G.sort(key=lambda g:(MT[g[0]]['al'],g[0]));P=np.concatenate([g[1] for g in G]);mn=P.min(0);ex=(P.max(0)-mn).max();n=len(P)
V=np.zeros(n,np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)]))
V['p']=np.round((P-mn)/ex*65535);V['m']=np.concatenate([np.full(len(g[1]),g[0]) for g in G]);U=np.concatenate([g[3] for g in G]);es=1024.;print('uv max',np.abs(U).max(),'corta',(np.abs(U)>31.9).mean());V['u']=np.clip(np.round(U*es),-32767,32767)
V['l']=np.concatenate([np.round(np.clip(g[4]*esc,0,1)*65534).astype('u2') if g[4] is not None else np.full((len(g[1]),2),65535,'u2') for g in G])
V['t'][:,:3]=np.concatenate([np.repeat(np.clip(np.round(np.sqrt(np.clip(g[6],0,1))*255),0,255)[None],len(g[1]),0) for g in G]);V['t'][:,3]=np.concatenate([np.round(np.clip(g[5],0,1)*255) for g in G])
V['n'][:,:3]=np.round(np.concatenate([g[2] for g in G])*127);V['n'][:,3]=[0]
off=0;I=[];lim=[]
for al in(0,1,2):
    for g in G:
        pass
c=0;fx=[0,0,0]
for g in G:I.append(g[7]+c);c+=len(g[1]);fx[MT[g[0]]['al']]+=len(g[7])
I=np.concatenate(I).astype('u4')
# junta vértices iguais e reordena para comprimir
vv=V.view('V24') if V.dtype.itemsize==24 else V.view(f'V{V.dtype.itemsize}');u,inv=np.unique(vv.ravel(),return_inverse=True);print('vert',n,'->',len(u));I=inv[I].astype('u4');V=u.view(V.dtype)
# otimiza cada faixa
a=0
for k in fx:
    if k:
        s=np.ascontiguousarray(I[a:a+k]);o=np.zeros_like(s);mo.optimize_vertex_cache(o,s,len(s),len(V));I[a:a+k]=o
    a+=k
_,pri=np.unique(I,return_index=True);ordem=I[np.sort(pri)];nv=np.full(len(V),0,'u4');nv[ordem]=np.arange(len(ordem));I=nv[I];V=V[ordem]
sz=V.dtype.itemsize;EV=bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V).view('u1').reshape(len(V),sz),len(V),sz));EI=bytes(mo.encode_index_buffer(np.ascontiguousarray(I),len(I),len(V)))
print('tri',len(I)//3,'vert',len(V),'bytes/v',sz,'EV',len(EV)/1e6,'EI',len(EI)/1e6,'gz',len(gzip.compress(EV,6))/1e6)
# luz do jogo: indireta (raiz quadrada, até 4) e sombra do sol
L='/tmp/lm/maps/'+M+'/lightmaps/';ir=OpenEXR.File(L+'irradiance.exr').channels()['RGBA'].pixels[...,:3].astype('f4');K=4096;f=ir.shape[0]//K
ir=cv2.resize(ir,(K,K),interpolation=cv2.INTER_AREA);q=np.clip(np.sqrt(np.clip(ir,0,4)/4)*255,0,255).astype('u1');so=cv2.resize(np.array(Image.open(L+'direct_light_shadows.png'))[...,0],(K,K),interpolation=cv2.INTER_AREA)
o1=io.BytesIO();Image.fromarray(q).save(o1,'WEBP',quality=80,method=4);o2=io.BytesIO();Image.fromarray(so).save(o2,'WEBP',quality=75,method=4)
def grava(nome,h,B):
    h['tam']=[len(x) for x in B];j=json.dumps(h,separators=(',',':')).encode();j+=b' '*((4-len(j)%4)%4);open(nome,'wb').write(struct.pack('<II',0x31534956,len(j))+j+b''.join(B));print(nome,round(os.path.getsize(nome)/1e6,1),'MB')
grava(f'{M}.vis',dict(nv=len(V),ni=len(I),sz=sz,fx=fx,mn=[float(x) for x in mn],ex=float(ex),mat=MT,sol=json.load(open(f'{M}.sol')) if os.path.exists(f'{M}.sol') else None),[EV,EI,o1.getvalue(),o2.getvalue()])
grava(f'{M}.tex',dict(m=M,n512=len(S[512]),n256=len(S[256])),S[512]+S[256]);print('luz',len(o1.getvalue())/1e6,len(o2.getvalue())/1e6,'faltam',sorted(fal)[:6],len(fal))
