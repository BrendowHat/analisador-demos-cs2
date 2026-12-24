import numpy as np,cv2,sys,json,base64,time
from PIL import Image
U=4
def coer(I,sig,eig,n):
    # filtro de choque guiado pela direção da borda: endurece sem serrilhar
    for _ in range(n):
        g=cv2.cvtColor(I,cv2.COLOR_RGB2GRAY);e=cv2.cornerEigenValsAndVecs(g,eig,3);x,y=e[...,4],e[...,5]
        xx=cv2.Sobel(g,cv2.CV_32F,2,0,ksize=sig);xy=cv2.Sobel(g,cv2.CV_32F,1,1,ksize=sig);yy=cv2.Sobel(g,cv2.CV_32F,0,2,ksize=sig)
        gvv=x*x*xx+2*x*y*xy+y*y*yy;k=np.ones((3,3),np.uint8);er=cv2.erode(I,k);di=cv2.dilate(I,k);J=np.where((gvv<0)[...,None],di,er)
        I=cv2.addWeighted(I,.4,J.astype(np.uint8),.6,0)
    return I
def hd(m):
    a=np.array(Image.open(f'/root/an/png/{m}.png').convert('RGBA'));h,w=a.shape[:2];al=a[...,3];rgb=a[...,:3].copy()
    core=(al>235).astype(np.uint8);d,lab=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);idx=np.zeros(lab.max()+1,int);idx[lab[core>0]]=np.flatnonzero(core)
    rgb=rgb.reshape(-1,3)[idx[lab]].reshape(h,w,3)
    R=cv2.GaussianBlur(cv2.resize(rgb,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC).astype(np.float32),(0,0),1.5)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13));lo=cv2.GaussianBlur(cv2.erode(R,k),(0,0),1.6);hi=cv2.GaussianBlur(cv2.dilate(R,k),(0,0),1.6);d=hi-lo
    t=np.clip(((R-lo)/np.maximum(d,1e-3)-.5)*3.6+.5,0,1);t=t*t*(3-2*t);W=np.clip((d.max(2,keepdims=True)-7)/12,0,1);W=cv2.GaussianBlur(W,(0,0),2)[...,None]
    O=R*(1-W)+(lo+d*t)*W
    A=cv2.GaussianBlur(cv2.resize(al,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC),(0,0),2.2).astype(np.float32);A=np.clip((A-127)/28*.5+.5,0,1)*255
    return np.dstack([O.clip(0,255).astype(np.uint8),A.astype(np.uint8)])
if __name__=='__main__':
    for m in sys.argv[1:]:
        t=time.time();o=hd(m);im=Image.fromarray(o);im.save(f'/tmp/{m}.png')
        import os
        for q in(60,75):im.save(f'/tmp/{m}_{q}.webp',quality=q,method=6);print(m,q,os.path.getsize(f'/tmp/{m}_{q}.webp'),round(time.time()-t,1))
