# respingos de sangue nos quadros vazios (7, 14 e 15) de busca/marcas.webp. Desenhados aqui: quanto mais escuro que 128, mais sangue
import sys,numpy as np
from PIL import Image,ImageFilter
f=sys.argv[1];im=np.array(Image.open(f).convert('L')).astype(np.uint8);S=128;Q=4
for k,(n,alonga,cheio) in {7:(70,1.0,.30),14:(95,1.7,.22),15:(48,1.25,.38)}.items():
    r=np.random.default_rng(k*7+1);N=S*Q;y,x=np.mgrid[0:N,0:N]/N*2-1;A=np.zeros((N,N))
    a=np.arctan2(y,x);d=np.hypot(x,y*alonga)
    borda=cheio*(1+sum(r.uniform(.05,.2)/np.sqrt(m)*np.sin(m*a+r.uniform(0,6.28)) for m in(2,3,5,7,11,17)))
    A=np.maximum(A,np.clip((borda-d)*40,0,1))
    for _ in range(9): # fios que saem do meio
        t=r.uniform(0,6.28);L=r.uniform(.35,.78);u=x*np.cos(t)+y*np.sin(t);v=-x*np.sin(t)+y*np.cos(t);w=r.uniform(.012,.034)*np.clip(1-u/L,0,1)**.6
        A=np.maximum(A,np.clip((w-abs(v))*70,0,1)*(u>0))
        g=r.uniform(.02,.045);A=np.maximum(A,np.clip((g-np.hypot(u-L,v*1.2))*60,0,1))
    for _ in range(n): # gotas
        t=r.uniform(0,6.28);D=.22+.62*r.random()**1.1;g=r.uniform(.006,.05)*(1.15-D);cx,cy=D*np.cos(t),D*np.sin(t)/alonga**.5;u=(x-cx)*np.cos(t)+(y-cy)*np.sin(t);v=-(x-cx)*np.sin(t)+(y-cy)*np.cos(t)
        A=np.maximum(A,np.clip((g-np.hypot(u/r.uniform(1,2.6),v))*70,0,1))
    A*=.8+.2*np.clip(d/cheio,0,1)
    b=np.array(Image.fromarray((A*255).astype(np.uint8)).resize((S,S),Image.LANCZOS)).astype(float)/255
    im[(k//4)*S:(k//4+1)*S,(k%4)*S:(k%4+1)*S]=np.round(128-126*b)
Image.fromarray(im).convert('RGB').save(f,lossless=True)
