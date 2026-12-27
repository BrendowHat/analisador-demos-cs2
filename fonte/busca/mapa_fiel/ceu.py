# céu (panorama na orientação do mapa, HDR guardado em webp) e neblina de cada mapa -> busca/de_X.webp e cabeçalho do .luz
import sys,re,json,struct,gzip,subprocess,glob,numpy as np,imagecodecs,lz4.block
sys.path.insert(0,'/root/g3d');from luz import rot
from PIL import Image
C='/root/g3d/cli/Source2Viewer-CLI';T='/tmp/ceu/materials/';
S={'dust2':'skybox/sky_de_dust2','mirage':'skybox/sky_de_mirage','ancient':'skybox/sky_hr_aztec_02_v1','anubis':'skybox/sky_de_annubis','nuke':'skybox/sky_de_nuke','overpass':'skybox/sky_de_overpass_01','train':'skybox/sky_overcast_01','vertigo':'skybox/sky_de_vertigo','cache':'de_cache/sky/de_cache_sky_001','inferno':'skybox/test/s2_de_inferno_sky01'}
def cubo(p):
    t=subprocess.run([C,'-i',p,'-b','DATA'],capture_output=True,text=True).stdout;n=int(re.search(r'Width\s*= (\d+)',t)[1]);b=open(p,'rb').read();q=re.search(r'mips, sized: ([\d, ]+)',t)
    tam=n*n*6;L=[int(x) for x in q[1].replace(' ','').split(',') if x] if q else [tam];c=[k for k in (L[0],L[-1]) if k==max(L)][0]
    d=b[-c:]
    r=d if len(d)==tam else lz4.block.decompress(d,uncompressed_size=tam);assert len(r)==tam
    A=np.frombuffer(r,np.uint8).reshape(6,-1);return np.stack([np.nan_to_num(imagecodecs.bcn_decode(A[i].tobytes(),6,shape=(n,n,3)).astype(np.float32)) for i in range(6)])
def olha(Q,d):
    n=Q.shape[1];x,y,z=d[...,0],d[...,1],d[...,2];a=np.abs(d);m=a.argmax(-1);f=m*2+(np.take_along_axis(d,m[...,None],-1)[...,0]<0);ma=a.max(-1)
    sc=np.choose(f,[-z,z,x,x,x,-x]);tc=np.choose(f,[-y,-y,z,-z,-y,-y]);u=np.clip((sc/ma+1)/2*n-.5,0,n-1.001);v=np.clip((tc/ma+1)/2*n-.5,0,n-1.001);i=u.astype(int);j=v.astype(int);fu=(u-i)[...,None];fv=(v-j)[...,None]
    return (Q[f,j,i]*(1-fu)+Q[f,j,i+1]*fu)*(1-fv)+(Q[f,j+1,i]*(1-fu)+Q[f,j+1,i+1]*fu)*fv
lin=lambda c:[((v/255)/12.92 if v<=10.3 else ((v/255+.055)/1.055)**2.4) for v in c]
for m in sys.argv[1:]:
    E=open(f'/root/g3d/m/de_{m}.ents').read();B=re.split(r'\n\t*values = ',E)[1:]
    def ent(c,ok=lambda b:True):return [b for b in B if f'classname = "{c}"' in b and ok(b)]
    def v(b,k,d=None):
        r=re.search(r'\n\s*'+k+r' = "?(\[[^\]]*\]|[^"\n]*)',b);return d if not r else [float(x) for x in r[1].strip('[] ').split(',')] if r[1][0]=='[' else r[1]
    sk=ent('env_sky',lambda b:S[m]+'.vmat' in b);ce=sk[0] if sk else None
    mt=subprocess.run([C,'-i',T+S[m]+'.vmat_c','-b','DATA'],capture_output=True,text=True).stdout;g=lambda k:float((re.search(k+r'"\s*m_flValue = (-?[\d.]+)',mt) or [0,0])[1])
    p='/tmp/ceu/'+re.search(r'resource:"(materials/[^"]+)\.vtex"',mt)[1]+'.vtex_c';Q=cubo(p);n=Q.shape[1]
    R=rot(v(ce,'angles') if ce else [0,0,0]);esc=(float(v(ce,'brightnessscale',1)) if ce else 1)*2**(g('g_flBrightnessExposureBias')+g('g_flRenderOnlyExposureBias'));tint=np.array(lin(v(ce,'tint_color'))) if ce else 1
    W=min(4096,n*4);H=W//2;az=(np.arange(W)+.5)/W*2*np.pi-np.pi;el=np.pi/2-(np.arange(H)+.5)/H*np.pi;o=np.zeros((H,W,3),np.float32)
    for y in range(0,H,64):
        e=el[y:y+64,None];d=np.stack([np.cos(e)*np.cos(az),np.cos(e)*np.sin(az),np.repeat(np.sin(e),W,1)],-1);o[y:y+64]=olha(Q,d@R)
    q=f'/root/v18site/busca/de_{m}.luz';b=gzip.decompress(open(q,'rb').read());h0=json.loads(b[8:8+struct.unpack('<I',b[4:8])[0]])
    o=o*esc*tint;k=o.sum(-1);j=np.unravel_index(k.argmax(),k.shape);sol=ent('light_environment')[0];an=v(sol,'angles')
    TOPO=float(min(8,np.percentile(o,99.95)*1.05,2**h0["t"][7]/2.8/h0["e"][0]*1.02));Image.fromarray((np.clip(o/TOPO,0,1)**(1/2.4)*255+.5).astype(np.uint8)).save(f'/root/v18site/busca/de_{m}.webp',quality=95,method=6)
    F={}
    for b in ent('env_gradient_fog',lambda b:v(b,'StartDisabled')!='true')[:1]:
        f=lambda q:float(v(b,q));hs,he=f('fogstartheight'),f('fogendheight');h=v(b,'heightfog')=='true' and hs!=he;s=1/(f('fogend')-f('fogstart'));F['g']=dict(c=[round(x*f('fogstrength'),4) for x in lin(v(b,'fogcolor'))],o=f('fogmaxopacity'),d=[-f('fogstart')*s,s,f('fogfalloffexponent')],h=[1+hs/(he-hs),-1/(he-hs),f('fogverticalexponent')] if h else [1,0,1])
    for b in ent('env_cubemap_fog',lambda b:v(b,'StartDisabled')!='true')[:1]:
        f=lambda q:float(v(b,'cubemapfog'+q));hs,he=f('heightstart'),f('heightend');h=v(b,'cubemapheightfog')=='true' and hs!=he;s=1/(f('enddistance')-f('startdistance'));F['c']=dict(o=f('maxopacity'),d=[-f('startdistance')*s,s,f('falloffexponent')],h=[1+hs/(he-hs),-1/(he-hs),f('heightexponent')] if h else [1,0,1],b=f('lodbiase'))
    F['mip']=np.log2(n)-3;F['topo']=TOPO
    q=f'/root/v18site/busca/de_{m}.luz';b=gzip.decompress(open(q,'rb').read());nj=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+nj]);h['ceu']=F;jj=json.dumps(h,separators=(',',':')).encode();jj+=b' '*(-len(jj)%4);open(q,'wb').write(gzip.compress(b[:4]+struct.pack('<I',len(jj))+jj+b[8+nj:],9,mtime=0))
    import os;print(m,n,'esc',round(esc,2),'max',o.max().round(1),'med',np.median(o,(0,1)).round(2),'brilho em az/el',round(np.degrees(az[j[1]])),round(np.degrees(el[j[0]])),'sol',round((an[1]+180+180)%360-180),round(an[0]),'topo',round(TOPO,2),'kB',os.path.getsize(f'/root/v18site/busca/de_{m}.webp')//1024,flush=True)
