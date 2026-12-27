import pickle,re,numpy as np
sk=open('/tmp/bon/skel.txt').read();NM=re.findall(r'"([^"]+)"',sk[sk.index('m_boneIDs'):sk.index('m_parentIndices')]);PA=[int(v) for v in re.findall(r'-?\d+',sk[sk.index('m_parentIndices')+15:sk.index('m_parentSpaceReferencePose')])]
C=pickle.load(open('/root/anim/clipes.pk','rb'));E=1/.0254
def rot(q):
    x,y,z,w=np.moveaxis(q,-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(*q.shape[:-1],3,3)
def fk(c):
    R=rot(c['Q']);P=c['P'];W=[];T=[]
    for i,p in enumerate(PA):
        if p<0:W.append(R[:,i]);T.append(P[:,i])
        else:W.append(W[p]@R[:,i]);T.append(T[p]+np.einsum('nij,nj->ni',W[p],P[:,i]))
    return np.stack(W,1),np.stack(T,1)
