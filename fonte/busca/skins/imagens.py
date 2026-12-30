# imagens das pinturas -> webp. uso: imagens.py parte total  (lê /root/w/usa.json e /root/w/pp)
import sys;sys.path.insert(0,'/root/w/s')
import json,os,io,hashlib,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
Image.MAX_IMAGE_PIXELS=None
OUT='/root/w/sk/t/';U=json.load(open('/root/w/usa.json'))
nome=lambda t:hashlib.md5(t.encode()).hexdigest()[:9]
def wb(i,q=None,**k):
    f=io.BytesIO()
    if q is None:i.save(f,'WEBP',lossless=True,quality=70,method=4,exact=True)
    else:i.save(f,'WEBP',quality=q,method=4,exact=True,alpha_quality=k.get('a',85))
    return f.getvalue()
def faz(t):
    s=OUT+nome(t)+'.webp';f='/root/w/pp/'+t[:-5]+'.png'
    if os.path.exists(s):return t,os.path.getsize(s),''
    if not os.path.exists(f):return t,0,'sem'
    try:
        i=Image.open(f);i.load()
    except Exception as e:return t,0,'ruim'
    pap={(q,e) for q,e in U[t]};qs={q for q,_ in pap};w,h=i.size
    if i.mode!='RGBA':i=i.convert('RGBA')
    foto=any(q=='pat' and e>=6 for q,e in pap) or 'ov' in qs;alfa=bool(qs&{'pat','ov','cr','gt','wt'}) and i.getextrema()[3][0]<255
    m=1536 if any(q=='pat' and e in(6,7,8) for q,e in pap) else 1024
    if max(w,h)>m:
        r=max(w,h)/m;a=np.asarray(i).astype('f4');i=Image.merge('RGBA',[c.resize((round(w/r),round(h/r)),Image.BOX) for c in i.split()])
    # a transparência guarda máscara e pesa demais no webp: vai numa imagem cinza à parte, com metade do tamanho
    sep=alfa and bool(qs&{'pat','ov'})
    if sep:A=i.split()[3];wA=wb(Image.merge('RGB',[A.resize((max(1,i.width//2),max(1,i.height//2)),Image.BOX)]*3),80);open(s[:-5]+'_a.webp','wb').write(wA)
    if not alfa or sep:i=i.convert('RGB')
    if qs<={'ro','me','pm','ao','om'}:x=wb(i,78)
    elif 'nm' in qs:x=wb(i,80)
    elif 'cr' in qs:x=wb(i)
    elif foto:x=wb(i,75)
    else:
        x=wb(i,85,a=90)
        if 'mk' in qs or len(x)>60000:
            y=wb(i)
            if len(y)<len(x)*1.15:x=y
    open(s,'wb').write(x);return t,len(x),'%dx%d'%i.size
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    L=sys.argv[2:] if sys.argv[1]=='x' else sorted(U);tot=0;c={}
    with ProcessPoolExecutor(4 if sys.argv[1]!='x' else 2) as ex:
        for t,n,m in ex.map(faz,L,chunksize=8):tot+=n;c[m]=c.get(m,0)+1
    print(tot>>20,'MB',c)
