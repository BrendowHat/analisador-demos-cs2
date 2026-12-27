# lê textura do jogo (.vtex) dos arquivos do CS2 -> numpy RGBA
import vpk,os,subprocess,threading,numpy as np,itertools
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
U='/mnt/user-data/uploads/csgo/';D=vpk.open(U+'pak01_dir.vpk');S={};_t=threading.Lock();_n=itertools.count()
for f in D:
    if f.endswith('vtex_c'):S[f.rsplit('/',1)[-1]]=f
MV={}
def mapa(m):
    global MV;MV={};v=vpk.open(U+f'maps/{m}.vpk')
    for f in v:
        if f.endswith('vtex_c'):MV[f.rsplit('/',1)[-1]]=(v,f)
def bruto(t):
    n=t.rsplit('/',1)[-1]+'_c'
    if n in MV:
        with _t:return MV[n][0][MV[n][1]].read()
    p=S.get(n)
    if not p:return None
    with _t:
        q=D.get_file_meta(p);a=q['archive_index']
        if a==0x7fff:return D[p].read()
    w=U+f'pak01_{a:03d}.vpk'
    if not os.path.exists(w):return None
    with open(w,'rb') as h:h.seek(q['archive_offset']);return q['preload']+h.read(q['file_length'])
import struct,math
def rapido(b,s,normal):
    # lê direto o nível de tamanho s: só BC7, BC5, BC4 e DXT1
    import texture2ddecoder as td,lz4.block
    o,n=struct.unpack('<II',b[8:16]);p=8+o;d=None
    for k in range(n):
        if b[p:p+4]==b'DATA':d=p+4+struct.unpack('<I',b[p+4:p+8])[0]
        p+=12
    w,h,_,f,m,_,eo,ec=struct.unpack('<HHHBBIII',b[d+20:d+40])
    if f not in(1,20,21,27) or w!=h and False:return None
    bs=8 if f in(1,27) else 16;cm=None
    for q in range(ec):
        ty,of,sz=struct.unpack('<III',b[d+32+eo+q*12:d+44+eo+q*12])
        if ty==4:
            a=d+32+eo+q*12+4+of;i1,mo,mn=struct.unpack('<III',b[a:a+12])
            if i1==1:cm=struct.unpack('<%dI'%mn,b[a+4+mo:a+4+mo+4*mn])
    q=struct.unpack('<I',b[:4])[0];alvo=max(0,min(m-1,int(math.log2(max(1,min(w,h)/s))))) if s else 0
    for l in range(m-1,-1,-1):
        W,H=max(1,w>>l),max(1,h>>l);u=((W+3)//4)*((H+3)//4)*bs;c=min(cm[l],u) if cm else u
        if l==alvo:
            r=b[q:q+c];r=lz4.block.decompress(r,uncompressed_size=u) if c<u else r;P,Q=(W+3)//4*4,(H+3)//4*4
            x=np.frombuffer({1:td.decode_bc1,20:td.decode_bc7,21:td.decode_bc5,27:td.decode_bc4}[f](r,P,Q),'u1').reshape(Q,P,4)[:H,:W][...,[2,1,0,3]].copy()
            if f==27:x[...,1]=x[...,2]=x[...,0];x[...,3]=255
            if f==1:x[...,3]=255
            if normal:
                a=x[...,0]/255.;g=x[...,1]/255.
                if f==21:nx,ny=a*2-1,g*2-1
                else:nx,ny=a+g-1.003922,a-g;nz=1-abs(nx)-abs(ny);k=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx,ny=nx/k,ny/k
                R=x[...,2].copy();x[...,0]=np.clip(np.round((nx+1)*127.5),0,255);x[...,1]=np.clip(np.round((ny+1)*127.5),0,255);x[...,2]=255;x[...,3]=R
            return x
        q+=c
def ler(t,s=None):
    b=bruto(t)
    if b is None:return None
    try:x=rapido(b,s,'ormal' in t and 'mask' not in t)
    except Exception as e:x=None;print('lento',t[-40:],repr(e)[:80])
    if x is None:return cli(t,s)
    if s and x.shape[:2]!=(s,s):x=np.dstack([np.array(Image.fromarray(x[...,c]).resize((s,s),Image.BOX if min(x.shape[:2])>=s else Image.BICUBIC)) for c in range(4)])
    return x
def cli(t,s=None):
    b=bruto(t)
    if b is None:return None
    o=f'/tmp/tt/{next(_n)}';open(o+'.vtex_c','wb').write(b);subprocess.run(['/root/g3d/cli/Source2Viewer-CLI','-i',o+'.vtex_c','-d','-o',o+'.png'],capture_output=True)
    try:
        im=Image.open(o+'.png').convert('RGBA')
        if s and im.size!=(s,s):
            # reduz cada canal sozinho: o alfa aqui não é transparência
            im=Image.merge('RGBA',[c.resize((s,s),Image.BOX if min(im.size)>=s else Image.BICUBIC) for c in im.split()])
        return np.array(im)
    except Exception as e:print('falhou',t[-50:],str(e)[:60]);return None
    finally:
        for e in('.vtex_c','.png'):
            if os.path.exists(o+e):os.remove(o+e)
