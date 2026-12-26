# força média da tinta em cada material (canal da máscara no mapa de altura, com brilho e contraste do material)
import pickle,vpk,subprocess,os,sys,json,numpy as np
from PIL import Image
M=sys.argv[1];mats,G=pickle.load(open(f'{M}.pk','rb'));U='/mnt/user-data/uploads/csgo/';D=vpk.open(U+'pak01_dir.vpk');S={f.rsplit('/',1)[-1]:f for f in D if f.endswith('vtex_c')}
us=set();F={};R={}
for g in G:
    if np.ptp(np.array(g[6]))>.08:us.add(g[0])
ks=list(mats)
D0="d2m/maps/de_dust2/worldnodes/" if M=="de_dust2" else f"{M}x/maps/{M}/worldnodes/"
def opaco(tp,sh,v): # só conta onde o material aparece (folha tem fundo transparente)
    c=(tp.get('g_tColor') or '').rsplit('/',1)[-1].rsplit('.',1)[0]
    # em material opaco o alfa da cor é outra coisa (metal), não transparência
    if 'g_tTintMask' in tp and v.get('IntParams',{}).get('F_ALPHA_TEST'):
        for q in(c,c.lower()):
            if q and os.path.exists(D0+q+'.png'):
                w=np.array(Image.open(D0+q+'.png').convert('RGBA').resize(sh[::-1]))[...,3]/255.>.4
                if w.any():return w
    return np.ones(sh)
os.makedirs('/tmp/hm',exist_ok=True);fa=set()
for i in sorted(us):
    v=mats[ks[i]][2];tp=v.get('TextureParams',{});fp=v.get('FloatParams',{});r=[]
    for q in('1',''):  # camada 1; sem máscara a tinta vale inteira
        for n in('g_tHeight','g_tTintMask'):
            f=tp.get(n+q)
            if not f:continue
            p=S.get(f.rsplit('/',1)[-1]+'_c')
            if not p:continue
            a=D.get_file_meta(p)['archive_index'];ok=a==0x7fff or os.path.exists(U+f'pak01_{a:03d}.vpk')
            if not ok:fa.add(a);r.append((n+q,'pak',a));continue
            o='/tmp/hm/'+f.rsplit('/',1)[-1]
            if not os.path.exists(o+'.png'):
                open(o+'_c','wb').write(D[p].read() if a==0x7fff else (lambda h,m:(h.seek(m['archive_offset']),m['preload']+h.read(m['file_length']))[1])(open(U+f'pak01_{a:03d}.vpk','rb'),D.get_file_meta(p)));subprocess.run(['/root/g3d/cli/Source2Viewer-CLI','-i',o+'_c','-d','-o',o+'.png'],capture_output=True)
            try:
                x=np.array(Image.open(o+'.png').convert('RGBA'))/255.;h=x[...,1] if 'Height' in n else x[...,0];c=fp.get('g_fTintMaskContrast1',1);b=fp.get('g_fTintMaskBrightness1',1);h=np.clip(((h-.5)*c+.5)*b,0,1);R[ks[i]]=[o+'.png',1 if 'Height' in n else 0,c,b];F[ks[i]]=round(float((h*(w:=opaco(tp,h.shape,v))).sum()/max(w.sum(),1)),3)
            except Exception as e:r.append((n+q,str(e)[:60]))
print('faltam',sorted(fa))

# folhagem de textura cinza é pintada inteira pela tinta; a de textura colorida só nas flores
for k in F:
    if 'foliage' in mats[k][2].get('ShaderName',''):
        c=mats[k][2].get('TextureParams',{}).get('g_tColor','').rsplit('/',1)[-1].rsplit('.',1)[0]
        for q in(c,c.lower()):
            if q and os.path.exists(D0+q+'.png'):
                x=np.array(Image.open(D0+q+'.png').convert('RGBA').resize((256,256))).reshape(-1,4);x=x[x[:,3]>100][:,:3].mean(0) if (x[:,3]>100).any() else np.zeros(3);z=float((x.max()-x.min())/max(x.max(),1));print('folha',k[-40:],F[k],'saturação %.2f'%z)
                if z<.18 and F[k]<.3:F[k]=1;R.pop(k,None)
                break
json.dump(R,open(f'{M}.mapa','w'));json.dump(F,open(f'{M}.masc','w'),indent=0);print(len(F),{k[-40:]:v for k,v in F.items() if 'plaster' in k or 'tile' in k or 'bush' in k})
