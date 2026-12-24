import sys,json,io,base64,time,re
from multiprocessing import Pool
from PIL import Image
import numpy as np,traca,vetor
def b64(c,q):
    b=io.BytesIO();Image.fromarray(c).save(b,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def caixa(d):
    v=[];
    for t in re.findall(r'[MLA][^MLAZ]*',d):
        n=[float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?',t)]
        if t[0]=='A':r=max(n[0],n[1]);v+=[(n[-2]-2*r,n[-1]-2*r),(n[-2]+2*r,n[-1]+2*r)]
        else:v.append((n[0],n[1]))
    a=np.array(v);return [int(np.floor(a[:,0].min())),int(np.floor(a[:,1].min())),int(np.ceil(a[:,0].max())),int(np.ceil(a[:,1].max()))]
def um(m):
    t=time.time();traca.LIM=3.3 if m=='de_dust2' else 1.3;o=traca.vetoriza(m);F=[]
    for f in o['formas']:
        q=dict(d=f['d'],b=caixa(f['d']))
        if 'c' in f:q['c']=f['c']
        else:q['g']=f['g'];q['s']=f['s']
        if 'l' in f:q['l']=f['l']
        F.append(q)
    json.dump(dict(v=1,sil=o['sil'],z=o['zonas'],f=F,base=b64(o['base'],86),cam=[b64(c,92) for c in o['camadas']]),open(f'/root/v8site/mapas/{m}.json','w'),separators=(',',':'))
    import os;return m,len(F),len(o['camadas']),len(o['zonas']),os.path.getsize(f'/root/v8site/mapas/{m}.json')//1024,round(time.time()-t)
if __name__=='__main__':
    L=sys.argv[1:] or ['de_ancient','de_anubis','de_cache','de_dust2','de_inferno','de_mirage','de_nuke','de_nuke_lower','de_overpass','de_train','de_train_lower','de_vertigo','de_vertigo_lower']
    with Pool(2) as p:
        for r in p.imap_unordered(um,L):print(*r,flush=True)
