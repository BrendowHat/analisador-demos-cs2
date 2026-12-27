# luz guardada do jogo em qualidade cheia -> busca/<mapa>.lum : claridade + sombra do sol (8192), cor da luz (8192) e direção da luz (4096), em quadros cinza de 2048
import sys,io,json,struct,subprocess,os,shutil,numpy as np,cv2,OpenEXR
from PIL import Image;from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None
M=sys.argv[1];SAI=sys.argv[2] if len(sys.argv)>2 else '/root/v18site/busca/';L=f'/tmp/lm/maps/{M}/lightmaps/'
if not os.path.exists(L+'directional_irradiance.png'):
    subprocess.run(['/root/g3d/cli/Source2Viewer-CLI','-i',f'/root/jogo/csgo/maps/{M}.vpk','-f',','.join(f'maps/{M}/lightmaps/{x}.vtex_c' for x in('irradiance','directional_irradiance','direct_light_shadows')),'-o','/tmp/lm/','-d'],capture_output=True)
ir=np.maximum(np.nan_to_num(OpenEXR.File(L+'irradiance.exr').channels()['RGBA'].pixels[...,:3]).astype('f4'),0);so=cv2.imread(L+'direct_light_shadows.png',-1);so=so[...,2] if so.ndim==3 else so;di=cv2.imread(L+'directional_irradiance.png',-1)[...,[2,1,0]]
print(M,ir.shape,so.shape,di.shape,flush=True)
def cabe(a,s):return a if a.shape[0]==s else cv2.resize(a,(s,s),interpolation=cv2.INTER_AREA if a.shape[0]>s else cv2.INTER_NEAREST)
ir=cabe(ir,8192);so=cabe(so,8192);di=cabe(di,4096)
s=ir.sum(-1);Y=np.round(cv2.pow(np.minimum(s/24,1),1/3)*255).astype('u1');m=np.maximum(s,1e-6);R=np.round(np.sqrt(ir[...,0]/m)*255).astype('u1');B=np.round(np.sqrt(ir[...,2]/m)*255).astype('u1')
R[s<1e-5]=147;B[s<1e-5]=147;del ir,m
def w(a,b,x,y,q):o=io.BytesIO();Image.fromarray(np.vstack([a[y:y+2048,x:x+2048],b[y:y+2048,x:x+2048]])).save(o,'WEBP',quality=q,method=5);return o.getvalue()
P=[(Y,so,x,y,88) for y in range(0,8192,2048) for x in range(0,8192,2048)]+[(R,B,x,y,80) for y in range(0,8192,2048) for x in range(0,8192,2048)]+[(di[...,0],di[...,1],x,y,80) for y in(0,2048) for x in(0,2048)]+[(di[...,2],di[...,2]*0,x,y,75) for y in(0,2048) for x in(0,2048)]
with ThreadPoolExecutor(2) as e:Q=list(e.map(lambda p:w(*p),P))
j=json.dumps(dict(v=1,tam=[len(q) for q in Q]),separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(SAI+M+'.lum','wb').write(b'LUM1'+struct.pack('<I',len(j))+j+b''.join(Q))
k=[sum(len(q) for q in Q[a:b])/1e6 for a,b in((0,16),(16,32),(32,36),(36,40))];print(M,'%.1f MB'%sum(k),[round(x,1) for x in k],flush=True)
if M!='de_mirage':shutil.rmtree(f'/tmp/lm/maps/{M}')
