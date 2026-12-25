# vpk do mapa -> <map>.bin (9 float + 4 bytes por triângulo) com camadas padronizadas, entidades sólidas, nascimentos e lugares
import vpk,re,sys,subprocess,os,json,numpy as np
M=sys.argv[1];os.makedirs('m',exist_ok=True)
p=vpk.open(f'/mnt/user-data/uploads/csgo/maps/{M}.vpk');nomes=set(p)
def tx(f,b,o):
    if not os.path.exists(o):
        open(o+'.c','wb').write(p[f].read());subprocess.run(f'./cli/Source2Viewer-CLI -i {o}.c -b {b} > {o} 2>/dev/null',shell=True);os.remove(o+'.c')
    return o
hx=lambda s:bytes.fromhex(''.join(s.split()))
def lerphys(arq):
    t=open(arq).read()
    if 'm_collisionAttributes' not in t:return[],[],[]
    ca=t[t.index('m_collisionAttributes = '):];cls=[]
    for b in re.split(r'm_nIncludeDetailLayerCount',ca)[1:]:
        g=lambda k:set(x.lower() for x in re.findall(r'"([^"]+)"',(re.search(k+r' =\s*\[(.*?)\]',b,re.S)or[0,''])[1]));A=g('m_InteractAsStrings');X=g('m_InteractExcludeStrings')
        gx='csgo_thrown_grenade'in X;px='player'in X
        if'sky'in A or A=={'navclip'} or (A&{'trigger','water','slime','navignore'} and'solid'not in A):c=6
        elif A&{'csgo_grenadeclip','grenadeclip'}:c=4
        elif A&{'playerclip','npcclip'} and not A&{'solid','passbullets'}:c=2 if'playerclip'in A else 6
        else:c=7 if gx and px else 8 if gx else 3 if px else 1 if'passbullets'in A else 0
        cls.append((c,sorted(A),sorted(X)))
    st=[m.start() for m in re.finditer(r'm_nCollisionAttributeIndex = ',t)]+[t.index('m_collisionAttributes')];T=[];C=[];S=[]
    def blob(k,a,b):
        i=t.index(k+' =',a,b);j=t.index('#[',i)+2;return hx(t[j:t.index(']',j)])
    def num(k,a,b):
        i=t.find(k+' = ',a,b)
        if i<0:return 0
        i+=len(k)+3;return int(t[i:t.index('\n',i)])
    for a,b in zip(st,st[1:]):
        c=cls[num('m_nCollisionAttributeIndex',a,b)][0] if num('m_nCollisionAttributeIndex',a,b)<len(cls) else 0;sf=num('m_nSurfacePropertyIndex',a,b)
        if t.find('m_Hull = ',a,b)>0:
            P=np.frombuffer(blob('m_VertexPositions',a,b),'<f4').reshape(-1,3);E=np.frombuffer(blob('m_Edges',a,b),'u1').reshape(-1,4)
            for f in np.frombuffer(blob('m_Faces',a,b),'u1'):
                L=[];e=int(f)
                while 1:
                    L.append(int(E[e][2]));e=int(E[e][0])
                    if e==f or len(L)>300:break
                for i in range(1,len(L)-1):T.append(P[[L[0],L[i],L[i+1]]]);C.append(c);S.append(sf)
        elif t.find('m_Mesh = ',a,b)>0:
            P=np.frombuffer(blob('m_Vertices',a,b),'<f4').reshape(-1,3);q=P[np.frombuffer(blob('m_Triangles',a,b),'<i4').reshape(-1,3)];T.extend(q);C+=[c]*len(q);S+=[sf]*len(q)
    return T,C,cls
T,C,cls=lerphys(tx(f'maps/{M}/world_physics.vmdl_c','PHYS',f'm/{M}.phys'))
print(M,len(T),'camadas',cls)
E=open(tx(f'maps/{M}/entities/default_ents.vents_c','DATA',f'm/{M}.ents')).read()
from collections import Counter
ents=[]
for b in re.split(r'\n\t*values = ',E)[1:]:
    c=re.search(r'classname = "([^"]+)"',b)
    if c:
        v=lambda k:(re.search(r'\n\s*'+k+r' = \[([^\]]*)\]',b));f=lambda k:[float(x) for x in v(k)[1].split(',')] if v(k) else [0,0,0];md=re.search(r'\n\s*model = resource_name:"([^"]+)"',b);tn=re.search(r'place_name = "([^"]+)"',b);ents.append((c[1],f('origin'),f('angles'),md and md[1],tn and tn[1],b))
print(Counter(e[0] for e in ents if e[3] and not e[0].startswith(('env_','light','path_','info_','point_','post'))).most_common(24))
nasc=[e[1] for e in ents if e[0] in('info_player_terrorist','info_player_counterterrorist')];lug=[]
def rot(P,a):
    p,y,r=np.radians(a);cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    R=np.array([[cp*cy,sr*sp*cy-cr*sy,cr*sp*cy+sr*sy],[cp*sy,sr*sp*sy+cr*cy,cr*sp*sy-sr*cy],[-sp,sr*cp,cr*cp]]);return P@R.T
for i,(c,o,a,md,tn,b) in enumerate(ents):
    if not md or md+'_c' not in nomes:continue
    g=lambda k:(re.search(r'\n\s*'+k+r' = (.*)',b) or [0,''])[1].strip('"')
    # barreiras do 2x2 e do Retakes, placas e vidros de efeito não existem no 5x5
    if re.search('blocker|tag|retake|2v2|wingman|magicbox|additive',g('targetname'),re.I) or g('StartDisabled')=='true' or c=='func_brush' and g('Solidity')=='1':continue
    if c in('func_brush','func_clip_vphysics','func_wall','func_static','func_door','func_door_rotating','func_movelinear','env_cs_place'):
        t,q,_=lerphys(tx(md+'_c','PHYS',f'm/{M}_{os.path.basename(md)}.phys'))
        if not t:continue
        t=rot(np.array(t),a)+np.array(o)
        if c=='env_cs_place':lug.append([tn,*[round(float(x)) for x in t.min((0,1))],*[round(float(x)) for x in t.max((0,1))]])
        else:T.extend(t.astype('f4'));C+=[6 if c=='func_clip_vphysics' else 0]*len(t)
T=np.array(T,'f4');C=np.array(C,'u1');r=np.zeros(len(T),dtype=[('v','<f4',9),('a','u1',4)]);r['v']=T.reshape(-1,9);r['a'][:,0]=C;open(f'm/{M}.bin','wb').write(r.tobytes());json.dump({'nasc':nasc,'lug':lug},open(f'm/{M}.json','w'));print('  tri',len(T),dict(zip(*np.unique(C,return_counts=True))),'nasc',len(nasc),'lugares',len(lug),[l[0] for l in lug][:8])
