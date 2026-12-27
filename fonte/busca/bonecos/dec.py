import re,os,subprocess,numpy as np,pickle,glob
CLI='/root/g3d/cli/Source2Viewer-CLI'
def ler(f):
    t=subprocess.run([CLI,'-i',f,'-b','DATA'],capture_output=True,text=True).stdout
    fim=t.find('m_secondaryAnimations');ab=t[:fim] if fim>0 else t
    n=int(re.search(r'm_nNumFrames = (\d+)',ab)[1]);d=float(re.search(r'm_flDuration = ([\d.e-]+)',ab)[1])
    h=re.search(r'm_compressedPoseData = \s*#\[([^\]]*)\]',ab)[1];D=np.frombuffer(bytes.fromhex(re.sub(r'\s','',h)),'<u2')
    s=ab[ab.index('m_trackCompressionSettings'):];o=[int(v) for v in re.findall(r'\d+',re.search(r'm_compressedPoseOffsets = \s*\[([^\]]*)\]',ab)[1])]
    TR=[]
    for b in s.split('m_translationRangeX')[1:]:
        a=[float(v) for v in re.findall(r'm_flRangeStart = (-?[\d.e+-]+)',b)][:4];l=[float(v) for v in re.findall(r'm_flRangeLength = (-?[\d.e+-]+)',b)][:4];q=[float(v) for v in re.search(r'm_constantRotation = \s*\[([^\]]+)',b)[1].split(',') if v.strip()]
        TR.append((a,l,q,*[re.search(k+r' = (\w+)',b)[1]=='true' for k in('m_bIsRotationStatic','m_bIsTranslationStatic','m_bIsScaleStatic')]))
    Q=np.zeros((n,len(TR),4));P=np.zeros((n,len(TR),3));m=-1/2**.5;L=2/2**.5
    for f_ in range(n):
        p=o[f_]
        for i,(a,l,q,rs,ts,ss) in enumerate(TR):
            Q[f_,i]=q;P[f_,i]=a[:3]
            if not rs:
                x,y,z=D[p:p+3];v=[(int(w))*L/32767+m for w in(x&0x7fff,y&0x7fff,z)];w=max(0,1-sum(c*c for c in v))**.5;k=(int(x)>>14&2)|int(y)>>15;v.insert(k,w);Q[f_,i]=v;p+=3
            if not ts:P[f_,i]=[a[j]+D[p+j]/65535*l[j] for j in range(3)];p+=3
            if not ss:p+=1
    return dict(n=n,d=d,Q=Q,P=P,ad='m_bIsAdditive = true' in ab)
if __name__=='__main__':
    C={}
    for f in sorted(glob.glob('raw/**/*.vnmclip_c',recursive=True)):
        k=os.path.basename(f)[:-10].replace('_rifle','');C[k]=ler(f)
    pickle.dump(C,open('clipes.pk','wb'))
    for k,c in C.items():print(k,c['n'],round(c['d'],3),c['Q'].shape[1],'ad' if c['ad'] else '',end=' | ')
