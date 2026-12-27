import io,json,gzip,struct,subprocess,re,os,sys,numpy as np
from g import *;from fk import *;from PIL import Image
Image.MAX_IMAGE_PIXELS=None
E=1/.0254;V='/root/arm/'
class Pac:
    def __init__(s):s.D=[];s.o=0
    def poe(s,a):
        b=a if isinstance(a,bytes) else np.ascontiguousarray(a).tobytes();n=len(b) if isinstance(a,bytes) else int(np.size(a));b+=b'\0'*(-len(b)%4);o=s.o;s.D.append(b);s.o+=len(b);return[o,n]
    def grava(s,H,f):
        j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(s.D),9);os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(z);return len(z)
def abre(k,m,s,modo='RGB'):
    f=f'{V}png/{k}.{m}.png'
    if not os.path.exists(f):return None
    im=Image.open(f)
    if modo=='RGB' and im.mode=='RGBA':im=Image.merge('RGB',im.split()[:3])# a máscara de tinta fica de fora
    if modo=='A':im=im.split()[-1] if im.mode=='RGBA' else None
    if im is None:return None
    return np.asarray(im.resize(s,Image.BOX)).astype('f4')/255
def webp(a,q):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype('u1'));f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);return f.getvalue()
def texturas(P,k,lc,lt,q=80,rug=None,arma=False):
    # c: cor (rgb) e sombra própria (a) ; t: relevo xy, aspereza (b) e metal (a)
    f=f'{V}png/{k}.color.png';w,h=Image.open(f).size;S=lambda l:(min(w,l),min(h,l)) if w==h else (min(w,l),min(w,l)*h//w)
    c=abre(k,'color',S(lc));ao=abre(k,'ao',S(lc));n=abre(k,'normal',S(lt));R=abre(k,'rough',S(lt));al=abre(k,'normal',S(lt),'A');mt=abre(k,'metal',S(lt))
    z=S(lt);n=n if n is not None else np.dstack([np.full(z[::-1],.5),np.full(z[::-1],.5),np.ones(z[::-1])])
    r=R[...,0] if R is not None else (np.full(z[::-1],rug) if rug else al if al is not None else np.full(z[::-1],.7));m=R[...,1] if R is not None else mt[...,1] if mt is not None else np.zeros(z[::-1])
    ao=ao[...,0] if ao is not None and ao.ndim==3 else ao if ao is not None else np.ones(c.shape[:2])
    # sombra e metal vão lado a lado numa imagem cinza menor, porque webp com alfa pesa muito
    zz=(max(4,lc//4),max(4,lc//4*z[1]//z[0]));g=lambda a:np.asarray(Image.fromarray((a*255).clip(0,255).astype('u1')).resize(zz if not arma else (zz[0]*2,zz[1]*2),Image.BOX)).astype('f4')/255
    return dict(c=P.poe(webp(c,q)),t=P.poe(webp(np.dstack([n[...,0],n[...,1],r]),q+4)),m=P.poe(webp(np.dstack([g(ao),g(m),np.zeros_like(g(m))]),q)))
def mats(f):
    t=subprocess.run(['/tmp/s2v/Source2Viewer-CLI','-i',V+'raw/'+f,'-b','MDAT'],capture_output=True,text=True).stdout
    return [(int(a)//3,b.split('/')[-1]) for a,b in re.findall(r'm_nIndexCount = (\d+).*?m_material = resource:"([^"]+)\.vmat"',t,re.S)]
def junta(g,nomes,M,mapa):
    # todas as peças pedidas numa malha só; mapa: material -> nome da textura (None = fora)
    o={k:[] for k in 'PNUJW'};L=[];n=0;tri={}
    for me in g.j['meshes']:
        if not any(me['name'].endswith(q) for q in nomes):continue
        for p in me['primitives']:
            I=g.a(p['indices']).ravel().astype('u4');c=[m for t,m in M if t==len(I)//3];mat=c[0] if c else '?';tx=mapa(mat)
            if tx is None:continue
            a=p['attributes'];v=g.a(a['POSITION']);o['P'].append(v);o['N'].append(g.a(a['NORMAL']));o['U'].append(g.a(a['TEXCOORD_0']).astype('f4'));o['J'].append(g.a(a['JOINTS_0']).astype(int));o['W'].append(g.a(a['WEIGHTS_0']).astype('f8'));L.append((tx,I+n));n+=len(v)
    return {k:np.concatenate(v) for k,v in o.items()},L
def reduz(P,N,U,I,alvos):
    b='/tmp/simp';np.asarray(P,'<f4').tofile(b+'.p');np.c_[N,U].astype('<f4').tofile(b+'.a');I.astype('<u4').tofile(b+'.i');x=subprocess.run(['node',V+'simp.mjs',b,*map(str,alvos)],capture_output=True,text=True);assert not x.returncode,x.stderr
    return [np.fromfile(f'{b}.o{k}','<u4') for k in range(len(alvos))]
def malha(Pc,P,N,U,J,W,L,lods,esc):
    # L: [(textura, índices)], lods: triângulos no total por nível
    tot=sum(len(i) for _,i in L)//3;niv=[[] for _ in lods]
    for tx,I in L:
        for k,i in enumerate(reduz(P,N,U,I,[max(60,round(a*len(I)/3/tot)) if a<tot else len(I)//3+1 for a in lods])):niv[k].append((tx,i))
    todos=np.concatenate([i for z in niv for _,i in z]);u,inv_=np.unique(todos,return_inverse=True);inv_=inv_.ravel().astype('<u4');assert len(u)<65536,len(u);inv_=inv_.astype('<u2');H=dict(n=len(u),e=esc,niv=[])
    a=0;I=[]
    for z in niv:
        q=[]
        for tx,i in z:q.append([tx,a,len(i)]);a+=len(i)
        H['niv'].append(q)
    N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);W=W/W.sum(1,keepdims=True);w=np.round(W*255).astype(int);w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1)
    p=np.round(P[u]*esc);assert np.abs(p).max()<32768,np.abs(P).max();z=np.zeros(len(u));u0=U[u].min(0);u1=np.ptp(U[u],0)+1e-9
    H.update(p=Pc.poe(np.c_[p,z].astype('<i2')),no=Pc.poe(np.c_[np.round(N[u]*127),z].astype('i1')),uv=Pc.poe(np.round((U[u]-u0)/u1*65535).astype('<u2')),uo=[*map(float,u0),*map(float,u1)],j=Pc.poe(J[u].astype('u1')),w=Pc.poe(w[u].astype('u1')),i=Pc.poe(inv_))
    return H
def difq(q):# por osso, com o sinal contínuo, e só a diferença para o quadro de antes
    q=q.copy()
    for f in range(1,len(q)):q[f]*=np.where((q[f]*q[f-1]).sum(1)<0,-1,1)[:,None]
    q=np.round(q*32767).astype('<i2').transpose(1,0,2);return np.diff(q,axis=1,prepend=np.zeros_like(q[:,:1])).astype('<i2')
def difp(p,e=200):p=np.round(p*e).clip(-32767,32767).astype('<i2').transpose(1,0,2);return np.diff(p,axis=1,prepend=np.zeros_like(p[:,:1])).astype('<i2')
VIRT=['arm_lower_L_TWIST','arm_lower_L_TWIST1','arm_upper_L_TWIST','arm_upper_L_TWIST1','arm_lower_R_TWIST','arm_lower_R_TWIST1','arm_upper_R_TWIST','arm_upper_R_TWIST1','leg_upper_L_TWIST','leg_upper_L_TWIST1','leg_upper_R_TWIST','leg_upper_R_TWIST1']
def mt(n):
    m=np.eye(4);m[:3,:3]=rot(np.array(n.get('rotation',[0,0,0,1]),float));m[:3,3]=n.get('translation',[0,0,0]);return m
def paleta(g,J,W,NM):
    # junta do modelo -> osso do clipe (ou osso de torção) e a matriz fixa que leva o vértice até ele
    N=g.j['nodes'];s=g.j['skins'][0];js=s['joints'];ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);pai={c:i for i,n in enumerate(N) for c in n.get('children',[])};B=[];M=[]
    TV=[]
    for q,j in enumerate(js):
        m=np.eye(4);i=j
        while N[i]['name'] not in NM and N[i]['name'] not in VIRT and i in pai:m=mt(N[i])@m;i=pai[i]
        nm=N[i]['name'];B.append(NM.index(nm) if nm in NM else len(NM)+VIRT.index(nm) if nm in VIRT else 0);M.append(m@ib[q])
    M=np.array(M);us=sorted(set(J[W>0].tolist()));mp={v:i for i,v in enumerate(us)};J=np.where(W>0,np.vectorize(lambda v:mp.get(v,0))(J),0)
    loc={N[j]['name']:mt(N[j]) for j in js};tor=[]
    for k,n in enumerate(VIRT):
        if n not in loc:tor.append(None);continue
        base=n.split('_TWIST')[0];l=n[-1]!='1';pn=base
        src=('hand_'+base[-1]) if 'lower' in base else base
        if src not in NM or pn not in NM:tor.append(None);continue
        qs=N[next(j for j in js if N[j]['name']==src)].get('rotation',[0,0,0,1]);qn=N[next(j for j in js if N[j]['name']==n)];f=(.5 if l else 1.) if 'lower' in base else (-1. if l else -.5)
        tor.append([NM.index(pn),NM.index(src),f,1 if 'lower' in base else 0,[round(float(v),6) for v in qs],[round(float(v),6) for v in qn.get('rotation',[0,0,0,1])],[round(float(v)*E,5) for v in qn.get('translation',[0,0,0])]])
    return J,[B[i] for i in us],M[us],tor
