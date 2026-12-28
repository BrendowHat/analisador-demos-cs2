# reflexos do jogo: cubos já borrados por rugosidade -> octaedros por nível; volumes (caixa, prioridade) e luz média
import sys,re,struct,subprocess,io,os,json,numpy as np,imagecodecs,lz4.block
from PIL import Image
from scipy.ndimage import map_coordinates as MC
C='/tmp/s2v/Source2Viewer-CLI';V='/mnt/user-data/uploads/csgo/maps/';O='/tmp/cb/'
def rot(a):
    p,y,r=np.radians(a);cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
    return np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
def traz(m):
    a=O+f'maps/{m}/cubemaps/env_cubemap_array.vtex_c';e=O+f'maps/{m}/entities/default_ents.vents'
    if not os.path.exists(a):subprocess.run([C,'-i',V+m+'.vpk','-f',f'maps/{m}/cubemaps/env_cubemap_array','-o',O],capture_output=True)
    if not os.path.exists(e):subprocess.run([C,'-i',V+m+'.vpk','-f',f'maps/{m}/entities/default_ents','-o',O,'-d'],capture_output=True)
    return open(a,'rb').read(),open(e).read(),a
def niveis(b):
    o,n=struct.unpack('<II',b[8:16]);p=8+o
    for k in range(n):
        if b[p:p+4]==b'DATA':d=p+4+struct.unpack('<I',b[p+4:p+8])[0]
        p+=12
    w,h,D,f,mm,_,eo,ec=struct.unpack('<HHHBBIII',b[d+20:d+40]);cm=None
    for q in range(ec):
        ty,of,sz=struct.unpack('<III',b[d+32+eo+q*12:d+44+eo+q*12])
        if ty==4:
            a=d+32+eo+q*12+4+of;i1,mo,mn=struct.unpack('<III',b[a:a+12])
            if i1==1:cm=struct.unpack('<%dI'%mn,b[a+4+mo:a+4+mo+4*mn])
    q=struct.unpack('<I',b[:4])[0];R=[None]*mm
    for l in range(mm-1,-1,-1):
        s=w>>l;z=max(1,(s+3)//4);u=z*z*16*6*D;c=min(cm[l],u) if cm else u;r=b[q:q+c];q+=c
        if c<u:r=lz4.block.decompress(r,uncompressed_size=u)
        R[l]=(s,z*4,r)
    return w,D,f,R
def cubo(N,l,k): # (6,s,s,3)
    s,p,r=N[l];t=p*p;x=[imagecodecs.bcn_decode(r[(k*6+j)*t:(k*6+j+1)*t],6,shape=(p,p,3)).astype('f4')[:s,:s] for j in range(6)]
    return np.maximum(np.stack(x),0)
def olha(F,d): # amostra o cubo na direção d (n,3)
    s=F.shape[1];x,y,z=d.T;a=np.abs(d);e=a.argmax(1);f=e*2+(d[np.arange(len(d)),e]<0);m=a.max(1)
    sc=np.choose(f,[-z,z,x,x,x,-x])/m;tc=np.choose(f,[-y,-y,z,-z,-y,-y])/m
    # um ponto de borda de cada lado basta: as faces do jogo já foram borradas através das quinas
    c=[f,np.clip((tc+1)/2*s-.5,0,s-1),np.clip((sc+1)/2*s-.5,0,s-1)];i=np.zeros((len(d),3),'f4');y0=np.floor(c[1]).astype(int);x0=np.floor(c[2]).astype(int);y1=np.minimum(y0+1,s-1);x1=np.minimum(x0+1,s-1);fy=(c[1]-y0)[:,None];fx=(c[2]-x0)[:,None]
    return ((F[f,y0,x0]*(1-fx)+F[f,y0,x1]*fx)*(1-fy)+(F[f,y1,x0]*(1-fx)+F[f,y1,x1]*fx)*fy).astype('f4')
def dirs(s,k=2):
    g=(np.arange(s*k)+.5)/(s*k)*2-1;x,y=np.meshgrid(g,g);z=1-abs(x)-abs(y);t=np.maximum(-z,0);x=x+np.where(x>=0,-t,t);y=y+np.where(y>=0,-t,t);d=np.stack([x,y,z],-1).reshape(-1,3);return d/np.linalg.norm(d,axis=1,keepdims=True)
def oct(F,s,D):
    x=olha(F,D).reshape(s,2,s,2,3).mean((1,3))
    for _ in range(1): # costura: pontos que se tocam na borda do octaedro ficam iguais
        for a in(x[0],x[-1],x[:,0],x[:,-1]):a[:]=(a+a[::-1])/2
        x[0,0]=x[0,-1]=x[-1,0]=x[-1,-1]=(x[0,0]+x[0,-1]+x[-1,0]+x[-1,-1])/4
    return x
def volumes(E,b,sh):
    vs=[]
    for e in re.split(r'\n====\d+====\n','\n'+E):
        t={}
        for l in e.split('\n'):
            p=l.split(None,1)
            if len(p)==2:t[p[0].lower()]=p[1].strip()
        c=t.get('classname','').strip('"')
        if c not in('env_combined_light_probe_volume','env_cubemap_box','env_cubemap'):continue
        g=lambda k,d=None:[float(x) for x in t[k].strip('[] ').split(',')] if k in t else d
        n=lambda k,d=0.:float(t[k].strip('"')) if k in t else d
        v=dict(t=c,k=int(n('array_index',-1)),o=np.array(g('origin')),R=rot(g('angles')),a=np.array(g('box_mins',[-1]*3)),b=np.array(g('box_maxs',[1]*3)),f=np.maximum(g('edge_fade_dists',[16]*3),.01),i=n('indoor_outdoor_level'),on=t.get('startdisabled')!='true');v['vol']=float(np.prod(v['b']-v['a']));vs.append(v)
    vs=[v for v in vs if v['k']>=0 and v['on']];vs.sort(key=lambda v:(-v['i'],v['vol'],v['k']));W=np.array([.2126,.7152,.0722])
    for v in vs:
        q=np.array(sh[v['k']*27:v['k']*27+27]).reshape(3,9);L=W@q;c=L[0]*.282095
        if c<=0:v['n']=[0,0,0,.01];continue
        z=v['R']@(np.array([-L[3],-L[1],L[2]])*.325735);z*=min(c*.99/np.linalg.norm([*z,c]),1);v['n']=[*z,c]
    return vs
def sh(a):
    t=subprocess.run([C,'-i',a,'-b','DATA'],capture_output=True,text=True).stdout;i=t.index('RADIANCE_SH');return t[i:]
if __name__=='__main__':
    m=sys.argv[1];b,E,a=traz(m);w,D,f,N=niveis(b);print(m,w,D,f,[x[:2] for x in N]);print(sh(a)[:600])
