# ajuste de cor de cada material, como no jogo: contraste, saturação, brilho e tinta de cada camada -> matriz no .luz
import pickle,json,gzip,struct,sys,os,subprocess,numpy as np,vpk
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
U='/mnt/user-data/uploads/csgo/';LW=np.array([.2125,.7154,.0721]);LN=LW/np.linalg.norm(LW)
c=np.cross(LN,[0,0,1]);a=np.arctan2(np.linalg.norm(c),LN[2]);x,y,z=c/np.linalg.norm(c);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);Ro=(np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K).T # vetor linha
def m4(A=np.eye(3),t=(0,0,0)):M=np.eye(4);M[:3,:3]=A;M[3,:3]=t;return M
di=lambda *v:m4(np.diag(np.broadcast_to(np.array(v,float),3)))
def csb(C,Sa,B,o):return m4(t=-o)@di(C)@m4(t=o)@di(B)@di(*LN)@m4(Ro)@di(Sa,Sa,1)@m4(Ro.T)@di(*(1/LN))
def tinta(r):
    r=np.array(r,float);s=0 if r.max()==0 else (r.max()-r.min())/r.max();g=(r*LN)@Ro;d=1-s;f=1-s*s
    return di(*LN)@m4(Ro)@m4(t=(-g[0],-g[1],0))@di(d,d,f)@m4(t=(g[0],g[1],(1-f)*g[2]))@m4(Ro.T)@di(*(1/LN))
D=vpk.open(U+'pak01_dir.vpk');S={f.rsplit('/',1)[-1]:f for f in D if f.endswith('vtex_c')};CF='/root/vis/mascg2.json';Cg=json.load(open(CF)) if os.path.exists(CF) else {}
import vt
def canal(f): # histograma do canal da máscara (a transparência desse arquivo é outra coisa: cada canal é lido sozinho)
    n=f.rsplit('/',1)[-1]
    if n in Cg:return
    x=vt.ler(f,256)
    if x is not None:Cg[n]=np.histogram(x[...,1],32,(0,256))[0].tolist()
def media(f,c,b):
    h=Cg.get((f or '').rsplit('/',1)[-1])
    if not h:return 1.
    h=np.array(h)/sum(h);return float((np.clip((((np.arange(32)+.5)/32-.5)*c+.5)*b,0,1)*h).sum())
for m in sys.argv[1:]:
    M='de_'+m;mats=pickle.load(open(f'/root/vis/novo/{M}.mats','rb'));p=f'/root/v18site/busca/{M}.luz';b=gzip.decompress(open(p,'rb').read());n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);MT=H['mat'];assert len(MT)==len(mats)
    vt.mapa(M)
    env=[(t,v) for t,(i,mt,v) in zip(MT,mats.values()) if 'csgo_environment' in v['ShaderName']]
    with ThreadPoolExecutor(2) as ex:list(ex.map(canal,{v['TextureParams'][k] for t,v in env for k in('g_tHeight1','g_tHeight2','g_tHeight3') if v['TextureParams'].get(k)}))
    json.dump(Cg,open(CF,'w'));nq=0
    for t,(i,mt,v) in zip(MT,mats.values()):
        for k in('j1','j2','j3','z'):t.pop(k,None)
        I,F,V,T=v['IntParams'],v['FloatParams'],v['VectorParams'],v['TextureParams'];sh=v['ShaderName'];z=[0,0,0]
        if I.get('F_TRANSMISSIVE_BACKFACE_NDOTL'):z[2]=1
        if 'csgo_environment' in sh:
            bl='blend' in sh;am=F.get('g_flModelTintAmount',1)
            for L in(('1','2','3') if t.get('e') else ('1','2')) if bl else('1',):
                o=(np.array(t['c'] if L=='1' else t.get('d') or t['c'])/255.)**2.2;# a camada 3 é refeita depois por camada3.py, com a média da própria textura
                f=lambda k,d=1:F.get(k+L,d)
                k=csb(f('g_fTextureColorContrast'),f('g_fTextureColorSaturation'),f('g_fTextureColorBrightness'),o);tt=V.get('g_vTextureColorTint'+L,[1,1,1])[:3];mk=media(T.get('g_tHeight'+L),f('g_fTintMaskContrast'),f('g_fTintMaskBrightness'))
                cor=k if I.get('g_nColorCorrectionMode'+L)==1 else np.eye(4);tin=k@tinta(tt) if bl or I.get('F_MATERIAL_REFERENCE') else np.eye(4)
                A=cor*(1-mk)+tin*mk;z[{'1':0,'2':1,'3':2}[L]*(L!='3')]=z[0] if L=='3' else (1 if I.get('g_bModelTint'+L,1) else 0)*am+1 # 0 multiplica; 1..2 = troca o tom com força z-1
                if abs(A-np.eye(4)).max()>.004:t['j'+L]=[round(float(q),4) for q in A[:,:3].T.reshape(-1)];nq+=1
        elif 'foliage' in sh or 'overlay' in sh:
            o=(np.array(t['c'])/255.)**2.2;f=lambda k:F.get(k,1)
            A=csb(f('g_fTextureColorContrast'),f('g_fTextureColorSaturation'),f('g_fTextureColorBrightness'),o)@tinta(V.get('g_vTextureColorCorrectionTint',V.get('g_vTextureColorTint',[1,1,1]))[:3])
            if abs(A-np.eye(4)).max()>.004:t['j1']=[round(float(q),4) for q in A[:,:3].T.reshape(-1)];nq+=1
        if t['al']==2 and ('water' in sh or 'g_tFoam' in str(T) or t['n'] in('inferno_fountain',) or 'water_canal' in t['n']):A=csb(1,.45,.3,np.zeros(3));t['j1']=[round(float(q),4) for q in A[:,:3].T.reshape(-1)]
        if any(z):t['z']=[round(q,3) for q in z]
    j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(p,'wb').write(gzip.compress(b[:4]+struct.pack('<I',len(j))+j+b[8+n:],9,mtime=0));print(m,len(MT),'materiais',len(env),'ajustes',nq,os.path.getsize(p),flush=True)
