# folha das marcas de bala do CS2 (materials/decals), em cinza: 128 não muda a parede, menos escurece e mais clareia
# uso: python3 marcas.py <pasta com os PNG tirados do pak> <saida.webp>
import sys,glob
import numpy as np
from PIL import Image
D,O=sys.argv[1:];im=lambda f:Image.open(sorted(glob.glob(f'{D}/**/{f}*.png',recursive=True))[0]).convert('RGBA');N=128;S=np.full((512,512),128.)
def poe(k,a):S[k//4*N:k//4*N+N,k%4*N:k%4*N+N]=np.asarray(Image.fromarray(np.clip(a,0,255).astype('u1')).resize((N,N),Image.LANCZOS))
def marca(c,n,esc,luz,gan):
    c=np.asarray(im(c)).astype(float);a=c[...,3]/255;l=c[...,:3].mean(2);b=np.average(l,weights=np.where((a>.3)&(a<.95),1,1e-6));r=l/b
    # luz de cima no relevo
    if n:
        q=np.asarray(im(n)).astype(float)[...,:2]/127.5-1;r=r*np.clip(1+luz*q[...,1],.35,1.8)
    return 128*np.power(np.clip(1+(r*esc-1)*a*1.0,.05,1.99),gan)
for i in range(4):poe(i,marca(f'bullethole_concrete_{i+1}_color',f'bullethole_concrete_{i+1}_normal',.93,.75,1.25))
for i in range(3):poe(4+i,marca(f'bullethole_metal_{i+1}_color',f'bullethole_metal_{i+1}_normal',[.62,.7,.8][i],.6,1.5))
for i in range(4):poe(8+i,np.asarray(im(f'shot{i+1}_color')).astype(float)[...,0])
v=sorted(glob.glob(f'{D}/**/glass/shot1_color*.png',recursive=True))
for i,f in enumerate((v[2],v[0])):
    c=np.asarray(Image.open(f).convert('RGBA')).astype(float);poe(12+i,128+(c[...,:3].mean(2)-90)*c[...,3]/255*.9)
Image.fromarray(np.clip(S,0,255).astype('u1')).save(O,quality=92,method=6)
