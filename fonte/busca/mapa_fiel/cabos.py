# fios entre postes e paredes: no jogo são cordas simuladas (path_particle_rope), fora da malha do mapa. Saída: busca/cabos.json, por mapa, uma lista de fios:
# [tinta, x,y,z,grossura, x,y,z,grossura, ...] com os pontos do fio já caído. Aqui roda a mesma conta do jogo: a corrente de pontos recebe a gravidade e as molas da
# receita particles/entity/path_particle_cable_*.vpcf (gravidade 255, freio 0,1, passo de 0,01 s, molas de 0,99 a 1,01, 10 s), e "slack" encurta ou alonga cada mola.
# Os pontos e as molas seguem o Source 2 Viewer (CableMeshBuilder, BasicMovement e RopeSpringConstraint, licença MIT)
# uso: python3 cabos.py saida.json mapa=default_ents.vents ...   (cenário ao longe: mapa=arquivo.vents@x,y,z,escala; o .vents sai de: Source2Viewer-CLI -i <mapa>.vpk -f maps/<mapa>/entities/ -d -o pasta)
import re,json,sys,ctypes,tempfile,subprocess,numpy as np
C=r'''
#include <math.h>
void cai(float*p,const int*preso,int n,float mola,int passos){float dt=.01f,k=powf(1-.1f,dt*30),g=-255*dt*dt,a=.99f*mola,b=1.01f*mola,f=dt*15;float v[3*2048]={0};
for(int s=0;s<passos;s++){for(int i=0;i<n;i++)if(!preso[i])for(int c=0;c<3;c++){float d=(p[i*3+c]-v[i*3+c])*(s?k:0)+(c==2?g:0);v[i*3+c]=p[i*3+c];p[i*3+c]+=d;}
for(int i=1;i<n;i++){float d[3],l=0;for(int c=0;c<3;c++){d[c]=p[i*3+c]-p[i*3-3+c];l+=d[c]*d[c];}l=sqrtf(l);float q=l>b?b:l<a?a:l;if(q==l)continue;q=(q-l)/fmaxf(l,1e-7f)*f;float A=preso[i-1]?0:preso[i]?1:.5f,B=preso[i]?0:preso[i-1]?1:.5f;for(int c=0;c<3;c++){p[i*3-3+c]-=A*q*d[c];p[i*3+c]+=B*q*d[c];}}}}'''
def lib():
    d=tempfile.mkdtemp();open(d+'/c.c','w').write(C);subprocess.run(['gcc','-O2','-shared','-fPIC','-o',d+'/c.so',d+'/c.c','-lm'],check=True);return ctypes.CDLL(d+'/c.so')
def J(s):
    s=re.sub(r',(\s*\])',r'\1',s.strip().strip('"'))
    return json.loads(s) if s[0] in '[tf' or ' ' not in s else [float(x) for x in s.split()]
def leva(P,R,tol): # tira os pontos que não mudam o desenho do fio
    fica={0,len(P)-1};F=[(0,len(P)-1)]
    while F:
        a,b=F.pop()
        if b-a<2:continue
        d=P[b]-P[a];q=P[a+1:b]-P[a];t=np.clip(q@d/max(d@d,1e-9),0,1);e=np.linalg.norm(q-t[:,None]*d,axis=1);k=int(e.argmax())
        if e[k]>tol:k+=a+1;fica.add(k);F+=[(a,k),(k,b)]
    i=sorted(fica);return np.c_[P[i],R[i]]
def fios(arq,L,ceu=None,tol=.12): # ceu: (x,y,z da sky_camera, escala) para os fios do cenário ao longe
    S=[]
    for x in re.split(r'^====\d+====$',open(arq,errors='ignore').read(),flags=re.M):
        if not re.search(r'^classname\s+"path_particle_rope',x,re.M):continue
        def g(k,d):
            q=re.search(r'(?mi)^'+k+r'\s+"""\n(.*?)\n"""',x,re.S|re.M|re.I) or re.search(r'(?mi)^'+k+r'\s+(.+)$',x);return J(q[1]) if q else d
        N=np.array(g('pathNodes',[]),float).reshape(-1,9)
        if len(N)<2 or not g('start_active',True):continue
        n=len(N);en=lambda v,d:list(v)+[d]*(n-len(v));pin=en(g('pathNodePinsEnabled',[]),True);R=[g('radius',4)*v for v in en(g('pathNodeRadiusScales',[]),1.)];esp=g('particle_spacing',32);P=[];r=[];fixo=[]
        for j in range(n-1):
            a,b,c,d=N[j,:3],N[j,:3]+N[j,6:],N[j+1,:3]+N[j+1,3:6],N[j+1,:3];t=np.linspace(0,1,65)[:,None];z=lambda t:(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
            m=min(256,max(4,int(np.ceil(np.linalg.norm(np.diff(z(t),axis=0),axis=1).sum()/esp)))-1)
            for k in range(m):P.append(z(k/m));r.append(R[j]+(R[j+1]-R[j])*k/m);fixo.append(int(k==0 and pin[j]))
        P.append(N[-1,:3]);r.append(R[-1]);fixo.append(int(pin[-1]));P=np.array(P)
        p,y,q=np.radians(g('angles',[0,0,0]));cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(q),np.sin(q)
        A=np.array([[cp*cy,sp*sr*cy-cr*sy,sp*cr*cy+sr*sy],[cp*sy,sp*sr*sy+cr*cy,sp*cr*sy-sr*cy],[-sp,sr*cp,cr*cp]])@np.diag(g('scales',[1,1,1]))
        o=np.array(g('origin',None));P=np.ascontiguousarray(P@A.T,dtype='f4');base=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/len(P);reto=P.copy();fx=np.array(fixo,'i4')
        L.cai(P.ctypes.data_as(ctypes.c_void_p),fx.ctypes.data_as(ctypes.c_void_p),len(P),ctypes.c_float(base*g('slack',.5)),1000)
        assert np.isfinite(P).all();
        if ceu is not None:P=(P+o-ceu[:3])*ceu[3];r=[v*ceu[3] for v in r];o=0*o
        S.append((g('slack',.5),len(P),float((reto-P)[:,2].max()),float(np.linalg.norm(P[-1]-P[0])),['%02x%02x%02x'%tuple(int(v) for v in g('color_tint',[255]*3)),*leva(P+o,np.array(r),tol).round(1).ravel().tolist()]))
    return S
if __name__=='__main__':
    T={};L=lib()
    for a in sys.argv[2:]:
        m,f=a.split('=',1);f,*c=f.split('@');v=fios(f,L,np.array(c[0].split(','),float) if c else None);T.setdefault(m,[]).extend(x[4] for x in v);print(m,len(v),'maior queda',[(s,n,round(q,1),round(d)) for s,n,q,d,_ in sorted(v,key=lambda x:-x[2])[:4]])
    T={m:v for m,v in T.items() if v}
    json.dump(T,open(sys.argv[1],'w'),separators=(',',':'))
