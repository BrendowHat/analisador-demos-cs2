# busca/gestos/<arma>.bin: gestos de primeira pessoa que só o treino usa (golpes de faca, inspeção, silenciador, arremesso de leve, recarga com o pente vazio).
# Ficam à parte dos pacotes das armas para a demo não baixar o que não usa. Lê os clipes já tirados do jogo (ver tira.py) e o pacote de cada arma pronto.
# uso: python3 gestos.py <pasta raw> <pasta busca do site>
import gzip,json,os,re,struct,sys,numpy as np,clip
from concurrent.futures import ThreadPoolExecutor
RAW,SITE=sys.argv[1],sys.argv[2];VM=RAW+'/animation/anims/viewmodel/';SK=RAW+'/animation/skeletons/weapons/'
def abre(f):
    x=gzip.open(f).read();n=struct.unpack_from('<I',x)[0];return json.loads(x[4:4+n]),x[4+n:]
def rot(q):
    x,y,z,w=np.moveaxis(np.asarray(q),-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(*np.shape(q)[:-1],3,3)
def quat(M):# uma matriz por quadro
    o=[]
    for m in M:
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3
        w,v=np.linalg.eigh(K);o.append(v[:,3])
    return np.array(o)
def fk(Q,P,pa):
    R=rot(Q);W=[];T=[]
    for i,p in enumerate(pa):
        if p<0:W.append(R[:,i]);T.append(P[:,i])
        else:W.append(W[p]@R[:,i]);T.append(T[p]+np.einsum('nij,nj->ni',W[p],P[:,i]))
    return np.stack(W,1),np.stack(T,1)
def difq(q):
    q=q.copy()
    for f in range(1,len(q)):q[f]*=np.where((q[f]*q[f-1]).sum(1)<0,-1,1)[:,None]
    q=np.round(q*32767).astype('<i2').transpose(1,0,2);return np.diff(q,axis=1,prepend=np.zeros_like(q[:,:1])).astype('<i2')
def difp(p):p=np.round(p*200).clip(-32767,32767).astype('<i2').transpose(1,0,2);return np.diff(p,axis=1,prepend=np.zeros_like(p[:,:1])).astype('<i2')
G=dict(smokegrenade='smokegrenade',flashbang='flashbang',hegrenade='hegrenade',incendiarygrenade='incendiary',molotov='molotov')
def pasta(k):
    if k.startswith('knife'):return 'knife/'+('_default_knife' if k=='knife_default_ct' else k)
    if k in G:return 'grenade/grenade_'+G[k]
    if k=='decoy':return 'grenade/_default_grenade'
    if k=='c4':return 'equipment/c4'
    if k in('usp_silencer','m4a1_silencer'):return 'pistol/_default_pistol' if k[0]=='u' else 'rifle/_default_rifle'
    n=dict(ak47='ak').get(k,k);return next(f'{t}/{t}_{n}' for t in('rifle','pistol') if os.path.isdir(VM+f'{t}/{t}_{n}'))
NOMES=[('golpe1','light_miss1_'),('golpe2','light_miss2_'),('acerta1','light_hit1_'),('acerta2','light_hit2_'),('costas1','light_backstab_'),('forte','heavy_miss1_(?!noflip)'),('forteacerta','heavy_hit1_'),('fortecostas','heavy_backstab_'),('olha','lookat01_(?!draw|transfix)(?!.*lgcy)'),('olha2','lookat02_(?!draw|transfix)'),('olha3','lookat03_(?!draw|transfix)'),('poe','silencer_attach_'),('tira','silencer_detach_'),('perto','throw_underhand_'),('recarga0','reload_empty_')]
def faz(k):
    H,b=abre(f'{SITE}/armas/{k}.bin');JN=H['juntas'];d=VM+pasta(k);A=sorted(os.listdir(d));D=[];o=0;V={}
    def poe(a):
        nonlocal o
        z=np.ascontiguousarray(a).tobytes();n=int(np.size(a));z+=b'\0'*(-len(z)%4);r=[o,n];D.append(z);o+=len(z);return r
    ref=None
    for n,p in NOMES:
        f=next((f for f in A if f.endswith('.vnmclip_c') and re.match(p,f)),None)
        if not f:continue
        c=clip.ler(f'{d}/{f}');assert not c['ad'],f;m=len(c['Q']);z=dict(n=m,d=round(c['d'],4),q=poe(difq(c['Q'])),p=poe(difp(c['P'])));x=c['arma'][0]
        # peças da arma: a pose parada é a de referência do esqueleto dela
        nm,pa,rf=clip.esqueleto(f'{SK}{x["esq"]}.vnmskel_c');W0,T0=fk(rf[None,:,4:],rf[None,:,:3],pa);W,T=fk(x['Q'],x['P'],pa);R=[];S=[]
        for j in JN:
            i=nm.index(j) if j in nm else 0
            M=W[:,i]@W0[0,i].T;R.append(quat(M));S.append(T[:,i]-np.einsum('nij,j->ni',M,T0[0,i]))
        z['a']=dict(q=poe(difq(np.stack(R,1))),p=poe(difp(np.stack(S,1))));V[n]=z
    j=json.dumps(dict(k=k,v=V),separators=(',',':')).encode();j+=b' '*(-len(j)%4);z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(D),9)
    os.makedirs(SITE+'/gestos',exist_ok=True);open(f'{SITE}/gestos/{k}.bin','wb').write(z);return k,len(z)//1000,{n:v['d'] for n,v in V.items()}
if __name__=='__main__':
    T=0
    with ThreadPoolExecutor(4) as e:
        for r in e.map(faz,sorted(f[:-4] for f in os.listdir(SITE+'/armas'))):T+=r[1];print(*r)
    print('total',T,'KB')
