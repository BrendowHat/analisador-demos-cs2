# lâmpadas "stationary" do jogo (light_barn e light_omni2 com directlight 3): a luz direta delas não está na luz gravada (irradiance), o jogo soma na hora e só a sombra vem gravada,
# num canal de direct_light_shadows. Aqui essa luz é somada nos quadros do busca/<mapa>.lum, sem custo na hora de desenhar. Fórmulas do Source 2 Viewer (SceneLight.cs e lighting_barn, licença MIT)
# uso: python3 lampadas.py <mapa> <default_ents.vents> <pasta com irradiance.exr, directional_irradiance.png e direct_light_shadows.png> <malha do site aberta: x.v, x.i e x.json> <pasta das cookies em png> <lum de entrada> <lum de saída>
import sys,re,io,json,struct,ctypes,tempfile,subprocess,os,numpy as np,cv2
from PIL import Image;from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None;os.environ.setdefault('OPENCV_IO_MAX_IMAGE_PIXELS',str(2**40))
C=r'''
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef struct{float tipo,canal,o[3],F[3],Y[3],Z[3],cor[3],sx,sy,n,faixa,shx,shy,s0,s1,cx,cy,rd,ck,fa,fb,ab,as,seg,oc[3],oe[3],oR[9],mn[3],mx[3];}Lp;
static float dt(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float ss(float a,float b,float x){return a==b?(x>=a):sm((x-a)/(b-a));}
static float borda(const Lp*l,float x,float y){x=fabsf(x);y=fabsf(y);if(l->rd==0)return(l->cx<1?ss(1,l->cx,x):1)*(l->cy<1?ss(1,l->cy,y):1);
 float p=2/l->rd,q=-.5f*l->rd,a=l->cx*l->cy*powf(fmaxf(powf(l->cy*x,p)+powf(l->cx*y,p),1.175e-38f),q),b=powf(fmaxf(powf(x,p)+powf(y,p),1.175e-38f),q);return a<b?ss(b,a,1):(b>1);}
/* luz que chega em P sem olhar a normal; d: direção até a lâmpada. ck: figuras de 256x256x3 */
int luz(const Lp*l,const float*P,const float*ck,float*c,float*d){float v[3],k;for(int i=0;i<3;i++)v[i]=P[i]-l->oc[i];
 for(int j=0;j<3;j++)if(fabsf(v[0]*l->oR[j]+v[1]*l->oR[3+j]+v[2]*l->oR[6+j])>l->oe[j]*1.001f+.05f)return 0;float q[3]={1,1,1};
 if(l->tipo==1){float D=0;for(int i=0;i<3;i++){d[i]=l->o[i]-P[i];D+=d[i]*d[i];}D=sqrtf(D);float s[3];memcpy(s,d,12);for(int i=0;i<3;i++)d[i]/=D;k=sm(l->fa+l->fb*D);
  if(l->seg>0){float a[3],b[3];for(int i=0;i<3;i++){a[i]=s[i]-l->Y[i]*l->seg;b[i]=2*l->Y[i]*l->seg;}float t=-dt(a,b);t=t<=0?0:fminf(1,t/dt(b,b));for(int i=0;i<3;i++)s[i]=a[i]+b[i]*t;}
  float A=l->ab+l->as*dt(l->F,s)/fmaxf(sqrtf(dt(s,s)),1e-6f);k*=(A<0?0:A>1?1:A)*1e4f/fmaxf(D*D,1);}
 else{float x,y,z,w[3];for(int i=0;i<3;i++)w[i]=P[i]-l->o[i];x=dt(w,l->Y);y=dt(w,l->Z);z=dt(w,l->F);
  if(l->n<=0){z/=l->faixa;x=(x-l->shx*z)/l->sx;y=(y-l->shy*z)/l->sy;for(int i=0;i<3;i++)d[i]=-(l->faixa*l->F[i]+l->shx*l->Y[i]+l->shy*l->Z[i]);float D=sqrtf(dt(d,d));for(int i=0;i<3;i++)d[i]/=D;k=1;}
  else{float n=l->n,f=n+l->faixa,a=l->shx/l->faixa*n,b=l->shy/l->faixa*n,W=a*a+b*b+n*n,D=0;for(int i=0;i<3;i++){d[i]=l->o[i]-n*l->F[i]-a*l->Y[i]-b*l->Z[i]-P[i];D+=d[i]*d[i];}
   x+=a;y+=b;z+=n;if(z<=n)return 0;x=(x*n/z-a)/l->sx;y=(y*n/z-b)/l->sy;z=f/(f-n)*(1-n/z);float r=sqrtf(W)+100;k=r*r/fmaxf(D,W);D=sqrtf(D);for(int i=0;i<3;i++)d[i]/=D;}
  if(z<=0||z>=1||fabsf(x)>=1||fabsf(y)>=1)return 0;if(l->s0>0)k*=sm(z*l->s0);if(l->s1>0)k*=sm((1-z)*l->s1);
  if(l->ck>=0){float u=(.5f-.5f*x)*256-.5f,t=(.5f-.5f*y)*256-.5f;int i=floorf(u),j=floorf(t);u-=i;t-=j;const float*K=ck+(int)l->ck*256*256*3;for(int c=0;c<3;c++){float s=0;for(int h=0;h<4;h++){int a=i+(h&1),b=j+(h>>1);if(a<0||b<0||a>255||b>255)continue;s+=K[(b*256+a)*3+c]*((h&1)?u:1-u)*((h>>1)?t:1-t);}q[c]=s;}}else k*=borda(l,x,y);}
 for(int i=0;i<3;i++)c[i]=l->cor[i]*k*q[i];return k>0;}
void pontos(const Lp*L,int nl,const float*P,int n,const float*ck,float*O,float*D){for(int a=0;a<n;a++)for(int j=0;j<nl;j++)if(!luz(L+j,P+a*3,ck,O+(a*nl+j)*3,D+(a*nl+j)*3))memset(O+(a*nl+j)*3,0,12);}
/* pinta no quadro de luz: cada triângulo perto de uma lâmpada, ponto a ponto. E: luz (3), V: direção somada (2), W: quão dentro do triângulo o ponto está */
long pinta(const unsigned char*vb,const unsigned*ib,int ni,const float*mn,float ex,const Lp*L,int nl,const float*ck,const unsigned char*S,int R,float*E,float*V,unsigned char*W){long tot=0;float e=ex/65535;
 for(int t=0;t<ni;t+=3){const unsigned char*v[3];float p[3][3],lo[3],hi[3];for(int k=0;k<3;k++){v[k]=vb+(size_t)ib[t+k]*24;const unsigned short*u=(void*)v[k];for(int c=0;c<3;c++){float x=mn[c]+u[c]*e;p[k][c]=x;if(!k||x<lo[c])lo[c]=x;if(!k||x>hi[c])hi[c]=x;}}
  int us[64],nu=0;for(int j=0;j<nl&&nu<64;j++){int o=1;for(int c=0;c<3;c++)if(hi[c]<L[j].mn[c]-2||lo[c]>L[j].mx[c]+2)o=0;if(o)us[nu++]=j;}if(!nu)continue;
  float a[3],b[3],N[3][3],g[3],h[3],T[3],B[3];int fora=0;for(int k=0;k<3;k++){const unsigned short*u=(void*)v[k];if(u[6]>65534)fora=1;a[k]=u[6]/65534.f*R-.5f;b[k]=u[7]/65534.f*R-.5f;const signed char*n=(void*)(v[k]+20);for(int c=0;c<3;c++)N[k][c]=n[c]/127.f;}if(fora)continue;
  float dA=(a[1]-a[0])*(b[2]-b[0])-(a[2]-a[0])*(b[1]-b[0]);if(fabsf(dA)<1e-7f)continue;
  for(int c=0;c<3;c++){g[c]=p[1][c]-p[0][c];h[c]=p[2][c]-p[0][c];}const short*u0=(void*)(v[0]+8),*u1=(void*)(v[1]+8),*u2=(void*)(v[2]+8);float x1=u1[0]-u0[0],y1=u1[1]-u0[1],x2=u2[0]-u0[0],y2=u2[1]-u0[1],dU=x1*y2-x2*y1,sg=dU<0?-1:1;
  for(int c=0;c<3;c++){T[c]=(g[c]*y2-h[c]*y1)*sg;B[c]=(h[c]*x1-g[c]*x2)*sg;}
  int ax=floorf(fminf(a[0],fminf(a[1],a[2]))-1),bx=ceilf(fmaxf(a[0],fmaxf(a[1],a[2]))+1),ay=floorf(fminf(b[0],fminf(b[1],b[2]))-1),by=ceilf(fmaxf(b[0],fmaxf(b[1],b[2]))+1);if(ax<0)ax=0;if(ay<0)ay=0;if(bx>=R)bx=R-1;if(by>=R)by=R-1;
  float H[3];for(int k=0;k<3;k++){int i=(k+1)%3,j=(k+2)%3;H[k]=fabsf(dA)/fmaxf(hypotf(a[j]-a[i],b[j]-b[i]),1e-6f);}
  for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){float w1=((x-a[0])*(b[2]-b[0])-(a[2]-a[0])*(y-b[0]))/dA,w2=((a[1]-a[0])*(y-b[0])-(x-a[0])*(b[1]-b[0]))/dA,w0=1-w1-w2,m=fminf(w0*H[0],fminf(w1*H[1],w2*H[2]));if(m<-1.2f)continue;int q=m>=0?255:1+(int)((1.2f+m)/1.2f*250);size_t I=(size_t)y*R+x;if(q<=W[I])continue;
   float P[3],n[3],l;for(int c=0;c<3;c++){P[c]=w0*p[0][c]+w1*p[1][c]+w2*p[2][c];n[c]=w0*N[0][c]+w1*N[1][c]+w2*N[2][c];}l=sqrtf(dt(n,n));if(l<.2f)continue;for(int c=0;c<3;c++)n[c]/=l;W[I]=q;
   float t1[3],b1[3],k=dt(T,n);for(int c=0;c<3;c++)t1[c]=T[c]-n[c]*k;l=sqrtf(dt(t1,t1));for(int c=0;c<3;c++)t1[c]/=l>0?l:1;b1[0]=n[1]*t1[2]-n[2]*t1[1];b1[1]=n[2]*t1[0]-n[0]*t1[2];b1[2]=n[0]*t1[1]-n[1]*t1[0];if(dt(b1,B)<0)for(int c=0;c<3;c++)b1[c]=-b1[c];
   float o[3]={0},V0=0,V1=0;for(int z=0;z<nu;z++){const Lp*A=L+us[z];float c[3],d[3];if(!luz(A,P,ck,c,d))continue;float f=dt(d,n);if(f<=0)continue;float s=A->canal<0?1:1-S[I*3+(int)A->canal-1]/255.f;if(s<=0)continue;for(int i=0;i<3;i++)o[i]+=c[i]*s*f;float Y=(c[0]+c[1]+c[2])*s*f;V0+=Y*dt(d,t1)/fmaxf(f,.05f);V1+=Y*dt(d,b1)/fmaxf(f,.05f);}
   memcpy(E+I*3,o,12);V[I*2]=V0;V[I*2+1]=V1;tot++;}}return tot;}'''
class Lp(ctypes.Structure):_fields_=[(k,ctypes.c_float*n if n>1 else ctypes.c_float) for k,n in [('tipo',1),('canal',1),('o',3),('F',3),('Y',3),('Z',3),('cor',3)]+[(k,1) for k in 'sx sy n faixa shx shy s0 s1 cx cy rd ck fa fb ab as seg'.split()]+[('oc',3),('oe',3),('oR',9),('mn',3),('mx',3)]]
def lib():
    d=tempfile.mkdtemp();open(d+'/c.c','w').write(C);subprocess.run(['gcc','-O3','-ffast-math','-march=native','-shared','-fPIC','-o',d+'/c.so',d+'/c.c','-lm'],check=True);l=ctypes.CDLL(d+'/c.so');l.pinta.restype=ctypes.c_long;return l
def rot(a):
    p,y,r=np.radians(a);cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r);return np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]])
def kelvin(k):
    n=k/100;L=np.log;v=[329.69873*(n-60)**-.13320476 if n>66 else 255,288.12216*(n-60)**-.075514846 if n>66 else 99.4708*L(n)-161.11957,138.51773*L(n-10)-305.0448 if n<66 else 255];return np.clip(v,0,255)/255
def ler(arq,cookies):
    R=[];K=[]
    for x in re.split(r'^====\d+====$',open(arq,errors='ignore').read(),flags=re.M):
        e={a.lower():b.strip() for a,b in re.findall(r'^(\S+)\s+(.*)$',x,re.M)};c=e.get('classname','').strip('"')
        if c not in('light_barn','light_omni2') or e.get('directlight','').strip('"') not in('2','3') or e.get('enabled')=='false':continue
        v=lambda k,d=None:[float(q) for q in re.findall(r'-?[\d.]+(?:e-?\d+)?',e[k])] if k in e else d;f=lambda k,d=0.:(v(k) or [d])[0]
        A=rot(v('angles'));l=Lp();l.tipo=c=='light_omni2';l.canal=f('bakedshadowindex',-1);l.o[:]=v('origin');l.F[:],l.Y[:],l.Z[:]=A.T;s=v('size_params')
        cor=kelvin(f('colortemperature',6600)) if f('colormode') else np.array(v('color'))/255;cor=np.where(cor<=.04045,cor/12.92,((cor+.055)/1.055)**2.4);l.cor[:]=cor*2**f('brightness')*f('brightnessscale',1)
        l.faixa=f('range',512);l.ck=-1
        if l.tipo:
            sk=(1-f('skirt',.1))*l.faixa;w=max(l.faixa,sk*1.0000001+1e-4)-sk;l.fa=(sk+w)/w;l.fb=-1/w;o,i=f('outer_angle',180),f('inner_angle');sh=int(f('shape'))
            co,ci=np.cos(np.radians(o)),np.cos(np.radians(min(i,o-.001))) if i>0 else 1;q=min(co-ci,-1e-7);l.ab,_=(1,0) if o>=180 else (co/q,0);setattr(l,'as',0 if o>=180 else 1/q);l.seg=s[1] if sh in(1,2) else f('luminaire_size') if sh==0 else 0
        else:
            l.sx,l.sy=s[:2];l.n=1/s[2] if s[2]>0 else 0;l.shx,l.shy=v('shear',[0,0]);a,b,n,r=f('skirt_near',.05),f('skirt',.1),l.n,l.faixa
            if n>0:l.s0=(n+a*r)/((n+r)*a) if a>0 else 0;l.s1=(n+(1-b)*r)/(n*b) if b>0 else 0
            else:l.s0=1/a if a>0 else 0;l.s1=1/b if b>0 else 0
            l.cx,l.cy=1-f('soft_x',.25),1-f('soft_y',.25);q=f('shape');l.rd=min(q,1)*.875+.125 if q>0 else 0;k=re.search(r'([^/"]+)\.vtex',e.get('lightcookie',''))
            if k:
                if k[1] not in K:K.append(k[1])
                l.ck=K.index(k[1])
        assert e.get('precomputedfieldsvalid','').strip('"')=='1';l.oc[:]=v('precomputedobborigin');l.oe[:]=v('precomputedobbextent');l.oR[:]=rot(v('precomputedobbangles')).ravel();l.mn[:]=v('precomputedboundsmins');l.mx[:]=v('precomputedboundsmaxs');R.append(l)
    ck=np.zeros((max(len(K),1),256,256,3),'f4')
    for i,k in enumerate(K):
        a=cv2.imread(f'{cookies}/{k}.png',cv2.IMREAD_UNCHANGED);assert a is not None,k;a=a[...,None] if a.ndim==2 else a[...,2::-1];ck[i]=cv2.resize(np.repeat(a,3,2) if a.shape[2]==1 else a,(256,256),interpolation=cv2.INTER_AREA).astype('f4')/255
    return (Lp*len(R))(*R),ck,K
def pt(a):return a.ctypes.data_as(ctypes.c_void_p)
def cabe(a,s):return a if a.shape[0]==s else cv2.resize(a,(s,s),interpolation=cv2.INTER_AREA if a.shape[0]>s else cv2.INTER_NEAREST)
if __name__=='__main__':
    M,ents,LM,malha,cookies,ent,sai=sys.argv[1:8];lb=lib();L,ck,K=ler(ents,cookies);print(M,len(L),'lâmpadas',K,flush=True)
    so=cabe(cv2.imread(LM+'/direct_light_shadows.png',-1),8192);assert so.shape[2]==4,so.shape;so=np.ascontiguousarray(so[...,[1,0,3]])
    h=json.load(open(malha+'.json'));vb=np.fromfile(malha+'.v','u1');ib=np.fromfile(malha+'.i','u4');E=np.zeros((8192,8192,3),'f4');V=np.zeros((8192,8192,2),'f4');W=np.zeros((8192,8192),'u1')
    n=lb.pinta(pt(vb),pt(ib),h['ni'],(ctypes.c_float*3)(*h['mn']),ctypes.c_float(h['ex']),L,len(L),pt(ck),pt(so),8192,pt(E),pt(V),pt(W));del vb,ib,W,so
    tem=E.sum(-1)>.002;print('pontos',n,'com luz',int(tem.sum()),'máximo',E.max(),flush=True)
    import OpenEXR
    ir=cabe(np.maximum(np.nan_to_num(OpenEXR.File(LM+'/irradiance.exr').channels()['RGBA'].pixels[...,:3]).astype('f4'),0),8192);di=cv2.imread(LM+'/directional_irradiance.png',-1)[...,[2,1,0]]
    so=cv2.imread(LM+'/direct_light_shadows.png',-1);so=cabe(so[...,2],8192);b=open(ent,'rb').read();q=struct.unpack('<I',b[4:8])[0];tam=json.loads(b[8:8+q])['tam'];o=8+q;Q=[]
    for t in tam:Q.append(b[o:o+t]);o+=t
    # a direção guardada passa a ser a soma das duas luzes, cada uma com seu peso
    m4=lambda a:cv2.resize(a,(4096,4096),interpolation=cv2.INTER_AREA);d=cabe(di,4096).astype('f4')/255;I0=m4(ir).sum(-1);I1=m4(E).sum(-1);v1=m4(V);e=d[...,:2]*2-1;l=np.sqrt((e**2).sum(-1));e*=(.99619/np.maximum(.99619,l))[...,None];lz=np.sqrt(1-(e**2).sum(-1));z=d[...,2];A=I0*(1-z)
    vx=np.stack([A*e[...,k]/lz+v1[...,k] for k in(0,1)],-1);A+=I1;r=np.sqrt((vx**2).sum(-1)+A**2);muda=I1>.002;r=np.maximum(r,1e-6)
    D=np.where(muda[...,None],np.dstack([vx/r[...,None]*.5+.5,z*I0/np.maximum(I0+I1,1e-6)]),d);D=np.round(np.clip(D,0,1)*255).astype('u1');del d,e,lz,A,vx,r,v1,V
    ir+=E;del E;s=ir.sum(-1);Y=np.round(cv2.pow(np.minimum(s/24,1),1/3)*255).astype('u1')
    fonte=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'luzn.py')).read();fonte=fonte[fonte.index('def cores('):fonte.index('s=ir.sum(-1);Y=')];exec(fonte);Rr,Bb=cores(ir,s)
    def w(a,b,x,y,q):f=io.BytesIO();Image.fromarray(np.vstack([a[y:y+2048,x:x+2048],b[y:y+2048,x:x+2048]])).save(f,'WEBP',quality=q,method=5);return f.getvalue()
    T=[]
    for k in range(40):
        g=16 if k<32 else 4;i=k%g;c=4 if k<32 else 2;x,y=i%c*2048,i//c*2048
        if (tem if k<32 else muda)[y:y+2048,x:x+2048].any():T.append((k,(Y,so,x,y,88) if k<16 else (Rr,Bb,x,y,95) if k<32 else (D[...,0],D[...,1],x,y,80) if k<36 else (D[...,2],D[...,2]*0,x,y,75)))
    with ThreadPoolExecutor(4) as p:
        for (k,_),c in zip(T,p.map(lambda t:w(*t[1]),T)):Q[k]=c
    j=json.dumps(dict(v=1,tam=[len(c) for c in Q]),separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(sai,'wb').write(b'LUM1'+struct.pack('<I',len(j))+j+b''.join(Q));print(M,'quadros refeitos',len(T),'tamanho',len(b)//1000,'->',os.path.getsize(sai)//1000,'kB')
