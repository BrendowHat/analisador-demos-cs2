# conserta no .luz a mistura das camadas de tinta e sujeira:
#  j3: o contraste gira em volta da cor média da própria textura, e o ajuste.py usava a média da camada 2
#  mi: a camada de cima pode só multiplicar a de baixo em vez de trocar: [troca e multiplicação da 2, da 3, troca do relevo da 2, da 3]
# uso: python3 camada3.py de_<mapa> arquivo.luz [--falta]
import sys,os,re,gzip,json,struct,shutil,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vt,ref_kv
LW=np.array([.2125,.7154,.0721]);LN=LW/np.linalg.norm(LW)
c=np.cross(LN,[0,0,1]);a=np.arctan2(np.linalg.norm(c),LN[2]);x,y,z=c/np.linalg.norm(c);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);Ro=(np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K).T
def m4(A=np.eye(3),t=(0,0,0)):M=np.eye(4);M[:3,:3]=A;M[3,:3]=t;return M
di=lambda *v:m4(np.diag(np.broadcast_to(np.array(v,float),3)))
def csb(C,Sa,B,o):return m4(t=-o)@di(C)@m4(t=o)@di(B)@di(*LN)@m4(Ro)@di(Sa,Sa,1)@m4(Ro.T)@di(*(1/LN))
def tinta(r):
    r=np.array(r,float);s=0 if r.max()==0 else (r.max()-r.min())/r.max();g=(r*LN)@Ro;d=1-s;f=1-s*s
    return di(*LN)@m4(Ro)@m4(t=(-g[0],-g[1],0))@di(d,d,f)@m4(t=(g[0],g[1],(1-f)*g[2]))@m4(Ro.T)@di(*(1/LN))
def mascara(f,c,b): # média do canal da tinta
    x=vt.ler(f,256) if f else None
    return 1. if x is None else float(np.clip(((x[...,1]/255.-.5)*c+.5)*b,0,1).mean())
M,p=sys.argv[1:3];b=gzip.decompress(open(p,'rb').read());n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);vt.mapa(M)
P={}
for f in vt.D:
    if f.endswith('.vmat_c'):P.setdefault(f.rsplit('/',1)[-1][:-7],[]).append(f)
def cand(n):
    q=P.get(n,[]);k=M[3:];o=lambda f:(k in f,not any(o in f for o in('anubis','nuke','cache','train','ancient','overpass','inferno','vertigo','mirage','dust')if o!=k))
    return sorted(q,key=o,reverse=True)[:1]
R='/tmp/camada3/raw_'+M;shutil.rmtree(R,ignore_errors=True);sem={};onde={}
for t in H['mat']:
    if not t.get('bl'):continue
    for f in cand(t['n']):
        q=vt.D.get_file_meta(f)['archive_index']
        if q!=0x7fff and not os.path.exists(vt.U+f'pak01_{q:03d}.vpk'):sem.setdefault(q,[]).append(t['n']);continue
        os.makedirs(os.path.dirname(R+'/'+f),exist_ok=True);open(R+'/'+f,'wb').write(vt.D[f].read());onde[t['n']]=f
VM={k.replace('\\','/').split('/')[-1].replace('.vmat',''):v for k,v in ref_kv.le(R).items()}
print(M,'materiais',len(onde),'lidos',len(VM),'pak que falta',sem)
if '--falta' in sys.argv:
    for t in H['mat']:
        if t.get('e') and t['n'] in VM:
            f=VM[t['n']]['T'].get('g_tColor3','').rsplit('/',1)[-1]+'_c'
            if f in vt.S:
                q=vt.D.get_file_meta(vt.S[f])['archive_index']
                if q!=0x7fff and not os.path.exists(vt.U+f'pak01_{q:03d}.vpk'):print('textura',q,f)
    sys.exit()
nm=n3=0
for t in H['mat']:
    v=VM.get(t['n']);t.pop('mi',None)
    if not t.get('bl') or not v:continue
    F,V,I,T=v['F'],v['V'],v['I'],v['T']
    mi=[round(float(F.get(k,d)),3) for k,d in(('g_flColorReplace2',1),('g_flColorOverlay2',0),('g_flColorReplace3',1),('g_flColorOverlay3',0),('g_flNormalReplace2',1),('g_flNormalReplace3',1))]
    if mi!=[1,0,1,0,1,1]:t['mi']=mi;nm+=1;print(t['n'],'mistura',mi)
    if not t.get('e') or not T.get('g_tColor3'):continue
    q=vt.ler(T['g_tColor3'],256)
    if q is None:print('sem textura',t['n'],T['g_tColor3']);continue
    o=np.array((q[...,:3].reshape(-1,3).mean(0)/255.)**2.2);f=lambda k,d=1:F.get(k+'3',d)
    k=csb(f('g_fTextureColorContrast'),f('g_fTextureColorSaturation'),f('g_fTextureColorBrightness'),o);mk=mascara(T.get('g_tHeight3'),f('g_fTintMaskContrast'),f('g_fTintMaskBrightness'))
    A=(k if I.get('g_nColorCorrectionMode3')==1 else np.eye(4))*(1-mk)+k@tinta(V.get('g_vTextureColorTint3',[1,1,1])[:3])*mk
    j=[round(float(q),4) for q in A[:,:3].T.reshape(-1)];w=t.pop('j3',None)
    if abs(A-np.eye(4)).max()>.004:t['j3']=j
    if w is None or abs(np.array(w)-j).max()>.01:n3+=1;print(t['n'],'j3 mudou',0 if w is None else round(float(abs(np.array(w)-j).max()),3),onde[t['n']])
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(p,'wb').write(gzip.compress(b[:4]+struct.pack('<I',len(j))+j+b[8+n:],9,mtime=0))
print(M,'misturas',nm,'j3 corrigidos',n3)
