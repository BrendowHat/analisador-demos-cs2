# lê os clipes de animação do CS2: posição e giro de cada osso por quadro, e o esqueleto da arma que vem junto
import re,os,subprocess,numpy as np,pickle,sys
from concurrent.futures import ThreadPoolExecutor
CLI='/tmp/s2v/Source2Viewer-CLI'
def bloco(ab):
    n=int(re.search(r'm_nNumFrames = (\d+)',ab)[1]);d=float(re.search(r'm_flDuration = ([\d.e-]+)',ab)[1])
    h=re.search(r'm_compressedPoseData = \s*#\[([^\]]*)\]',ab)[1];D=np.frombuffer(bytes.fromhex(re.sub(r'\s','',h)),'<u2')
    s=ab[ab.index('m_trackCompressionSettings'):];o=[int(v) for v in re.findall(r'\d+',re.search(r'm_compressedPoseOffsets = \s*\[([^\]]*)\]',ab)[1])]
    TR=[]
    for b in s.split('m_translationRangeX')[1:]:
        a=[float(v) for v in re.findall(r'm_flRangeStart = (-?[\d.e+-]+)',b)][:4];l=[float(v) for v in re.findall(r'm_flRangeLength = (-?[\d.e+-]+)',b)][:4];q=[float(v) for v in re.search(r'm_constantRotation = \s*\[([^\]]+)',b)[1].split(',') if v.strip()]
        TR.append((a,l,q,*[re.search(k+r' = (\w+)',b)[1]=='true' for k in('m_bIsRotationStatic','m_bIsTranslationStatic','m_bIsScaleStatic')]))
    Q=np.zeros((n,len(TR),4));P=np.zeros((n,len(TR),3));m=-1/2**.5;L=2/2**.5
    for f in range(n):
        p=o[f]
        for i,(a,l,q,rs,ts,ss) in enumerate(TR):
            Q[f,i]=q;P[f,i]=a[:3]
            if not rs:
                x,y,z=D[p:p+3];v=[int(w)*L/32767+m for w in(x&0x7fff,y&0x7fff,z)];w=max(0,1-sum(c*c for c in v))**.5;k=(int(x)>>14&2)|int(y)>>15;v.insert(k,w);Q[f,i]=v;p+=3
            if not ts:P[f,i]=[a[j]+D[p+j]/65535*l[j] for j in range(3)];p+=3
            if not ss:p+=1
    return dict(n=n,d=d,Q=Q,P=P,esq=re.search(r'm_skeleton = resource:"([^"]+)"',ab)[1].split('/')[-1][:-8])
def ler(f):
    t=subprocess.run([CLI,'-i',f,'-b','DATA'],capture_output=True,text=True).stdout;t=t[t.index('Data for block'):]
    i=t.find('m_secondaryAnimations');j=t.find('\n\tm_syncTrack',i);a=t[:i];r=bloco(a);sec=t[i:j]
    r['ad']=re.search(r'\n\tm_bIsAdditive = (\w+)',t)[1]=='true';r['arma']=[bloco('m_skeleton'+x) for x in sec.split('\n\t\t\tm_skeleton')[1:]];
    r['ev']=[(e[1],float(e[0])) for e in re.findall(r'm_flStartTime =\s*\{?\s*(?:m_flValue = )?([\d.]+).*?m_ID = "(\w*)"',t[j:],re.S)] if j>0 else []
    return r
def esqueleto(f):
    t=subprocess.run([CLI,'-i',f,'-b','DATA'],capture_output=True,text=True).stdout;t=t[t.index('Data for block'):]
    nm=re.findall(r'"([^"]+)"',t[t.index('m_boneIDs'):t.index('m_parentIndices')]);pa=[int(v) for v in re.findall(r'-?\d+',t[t.index('m_parentIndices')+15:t.index('m_parentSpaceReferencePose')])]
    v=[float(x) for x in re.findall(r'-?\d+\.\d+(?:e-?\d+)?',t[t.index('m_parentSpaceReferencePose'):t.index('m_modelSpaceReferencePose')])];return nm,pa,np.array(v).reshape(-1,8)
