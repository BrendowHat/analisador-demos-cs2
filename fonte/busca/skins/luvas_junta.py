# junta as saídas do shader em um pacote por pintura e desgaste -> /root/w/sk/l/p<id>_<n>.bin
import sys;sys.path.insert(0,'/root/w/s')
import types;sys.modules.setdefault('fk',types.ModuleType('fk'));sys.path.insert(0,'/home/user/analisador-demos-cs2/fonte/busca/bonecos/cs2')
import comum as C,numpy as np,io,os,glob
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
NV={8:0,25:1,55:2};R='/root/w/lv/r/'
def wb(a,q):f=io.BytesIO();Image.fromarray(a).save(f,'WEBP',quality=q,method=5);return f.getvalue()
def faz(b):
    i,w=b;z=[np.fromfile(f'{R}{i}_{w}_{m}.rgba','u1') for m in range(4)];n=int((z[0].size/4)**.5);z=[x.reshape(n,n,4) for x in z];P=C.Pac()
    r,g=z[1][...,0]/255.,z[1][...,1]/255.;x=r+g-1;y=r-g;h=1-abs(x)-abs(y);l=np.sqrt(x*x+y*y+h*h)
    t=np.dstack([(x/l*.5+.5)*255+.5,(y/l*.5+.5)*255+.5,z[1][...,2]]).clip(0,255).astype('u1')
    m=np.dstack([z[3][...,0],z[2][...,1],np.zeros((n,n),'u1')]);m=np.asarray(Image.fromarray(m).resize((n//2,n//2),Image.BOX))
    c,t,m=wb(z[0][...,:3],80),wb(t,68),wb(m,78)
    s=P.grava(dict(tex=dict(luva=dict(c=P.poe(c),t=P.poe(t),m=P.poe(m)))),f'/root/w/sk/l/p{i}_{NV[w]}.bin')
    for q in range(4):os.remove(f'{R}{i}_{w}_{q}.rgba')
    return s,len(c),len(t),len(m)
if __name__=='__main__':
    L=[tuple(map(int,os.path.basename(f).split('_')[:2])) for f in glob.glob(R+'*_3.rgba')];L=[x for x in L if x[1] in NV]
    with ProcessPoolExecutor(3) as e:z=list(e.map(faz,L))
    print(len(z),'média KB',(np.mean(z,0)/1024).round() if z else '')
