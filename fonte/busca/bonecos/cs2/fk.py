import pickle,numpy as np
C,S=pickle.load(open('/root/arm/clipes.pk','rb'));A='animation/anims/'
def cl(p):return C[A+p+'.vnmclip_c']
def rot(q):
    x,y,z,w=np.moveaxis(np.asarray(q),-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(*np.shape(q)[:-1],3,3)
def mul(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0);bx,by,bz,bw=np.moveaxis(b,-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
inv=lambda q:q*np.array([-1,-1,-1,1])
def fk(c,pa):
    R=rot(c['Q']);P=c['P'];W=[];T=[]
    for i,p in enumerate(pa):
        if p<0:W.append(R[:,i]);T.append(P[:,i])
        else:W.append(W[p]@R[:,i]);T.append(T[p]+np.einsum('nij,nj->ni',W[p],P[:,i]))
    return np.stack(W,1),np.stack(T,1)
def ang(a,b):return np.degrees(2*np.arccos(np.clip(np.abs((a*b).sum(-1)),0,1)))
