# escadas de mão: peças de colisão com a marca "ladder" no world_physics do mapa, já aberto em texto (Source2Viewer-CLI -b PHYS > de_mapa.phys). uso: python3 escadas.py de_mapa
import re,sys,json,numpy as np
hx=lambda s:bytes.fromhex(''.join(s.split()))
M=sys.argv[1];t=open(M+'.phys').read()
ca=t[t.index('m_collisionAttributes = '):];K={}
for i,b in enumerate(re.split(r'm_nIncludeDetailLayerCount',ca)[1:]):
    g=lambda k:re.findall(r'"([^"]+)"',(re.search(k+r' =\s*\[(.*?)\]',b,re.S)or[0,''])[1])
    if 'ladder' in b.lower():K[i]=g('m_InteractAsStrings'),g('m_InteractExcludeStrings'),g('m_InteractWithStrings')
print(M,K)
st=[m.start() for m in re.finditer(r'm_nCollisionAttributeIndex = ',t)]+[t.index('m_collisionAttributes')]
O=[]
for a,b in zip(st,st[1:]):
    n=int(re.match(r'm_nCollisionAttributeIndex = (\d+)',t[a:a+50])[1])
    if n not in K:continue
    def blob(k):
        i=t.index(k+' =',a,b);j=t.index('#[',i)+2;return hx(t[j:t.index(']',j)])
    if t.find('m_Hull = ',a,b)>0:P=np.frombuffer(blob('m_VertexPositions'),'<f4').reshape(-1,3);Q='hull'
    else:P=np.frombuffer(blob('m_Vertices'),'<f4').reshape(-1,3);Q='mesh'
    O.append(P.tolist());print(n,Q,len(P),np.round(P.min(0),2),np.round(P.max(0),2))
json.dump(O,open(M+'.esc.json','w'))
print('--- faces');TT=[]
for a,b in zip(st,st[1:]):
    n=int(re.match(r'm_nCollisionAttributeIndex = (\d+)',t[a:a+50])[1])
    if n in K:
        i=t.index('m_Vertices =',a,b);j=t.index('#[',i)+2;P=np.frombuffer(hx(t[j:t.index(']',j)]),'<f4').reshape(-1,3);i=t.index('m_Triangles =',a,b);j=t.index('#[',i)+2;T=np.frombuffer(hx(t[j:t.index(']',j)]),'<i4').reshape(-1,3)
        for q in T:
            v=P[q];c=np.cross(v[1]-v[0],v[2]-v[0]);print(np.round(c/np.linalg.norm(c),3).tolist(),np.round(v,2).tolist())
        TT+=[P[q].tolist() for q in T];json.dump(TT,open(M+'.tri.json','w'))
