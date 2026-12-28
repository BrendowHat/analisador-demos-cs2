# conserta um .vis já publicado sem refazer o mapa, a partir da malha original do jogo:
#  1) luz: peça sem coordenada de luz própria usava a coordenada 1 comum e lia a luz de outro lugar do mapa; passa a usar as sondas
#  2) textura: posição guardada com pouca precisão; volta à exata, aproximada do zero em saltos inteiros, com passo fino
# uso: python3 corrige_vis.py de_mapa <pasta dos .vis atuais> <pasta de saída> <pasta de trabalho>
# a pasta de trabalho tem, extraídos com o Source2Viewer-CLI: x_<mapa>/ (worldnodes em gltf, com materiais e extras),
# ents/ (default_ents.vents) e obj/<mapa>/ e obj/pak/ (modelos soltos em gltf)
import sys,os,re,struct,json,gzip,numpy as np,meshoptimizer as mo
from g import abre
M,VELHO,SAI,TRAB=sys.argv[1:5];LIM=int(os.environ.get('LIM',2048));os.makedirs(SAI,exist_ok=True)
DT=np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)])
def le(f):
    b=open(f,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);o=8+n;R=[]
    for k in H['tam']:R.append(b[o:o+k]);o+=k
    V=np.zeros((H['nv'],24),'u1');V=np.asarray(mo.decode_vertex_buffer(H['nv'],24,R[0]));V=np.frombuffer(V.tobytes(),DT)
    I=np.asarray(mo.decode_index_buffer(H['ni'],4,R[1])).astype('u4')
    return H,V,I,R
CL={'func_brush','func_breakable','func_door','func_door_rotating','prop_dynamic','prop_dynamic_override','prop_physics_multiplayer','prop_physics','prop_physics_override','prop_door_rotating','func_movelinear','func_rotating','func_illusionary','func_wall','func_physbox','func_physbox_multiplayer','func_tracktrain'}
def lista(m):
    R=[]
    for x in re.split(r'====\d+====',open(f'{TRAB}/ents/maps/{m}/entities/default_ents.vents').read())[1:]:
        g=lambda k,d='':(lambda q:q[1].strip() if q else d)(re.search(r'\n'+k+r' +(?:resource_name:|resource:)?"?\[?([^"\]\n]*)',x))
        if not g('model') or g('classname') not in CL:continue
        v=lambda k,d:[float(q) for q in (g(k) or d).split(',')[:3]]
        p,y,r=np.radians(v('angles','0,0,0'));cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
        A=np.array([[cp*cy,sp*sr*cy-cr*sy,sp*cr*cy+sr*sy],[cp*sy,sp*sr*sy+cr*cy,sp*cr*sy-sr*cy],[-sp,sr*cp,cr*cp]])@np.diag(v('scales','1,1,1'))
        R.append(dict(m=g('model'),A=A,o=np.array(v('origin','0,0,0'))))
    return R
def arquivo(M,m):
    return next((q for q in(f'{TRAB}/obj/{M}/{m[:-5]}.gltf',f'{TRAB}/obj/pak/{m[:-5]}.gltf') if os.path.exists(q)),None)
H,V,I,R=le(f'{VELHO}/{M}.vis');MT=H['mat'];mn=np.array(H['mn'],'f4');ex=H['ex'];mt=V['m']&511
alvo={i for i,t in enumerate(MT) if t['ue']<LIM};NO={}
for i in alvo:NO.setdefault(MT[i]['n'],[]).append(i)
ident=np.eye(4)
def nos(J):
    def loc(n):
        if 'matrix' in n:return np.array(n['matrix'],'f8').reshape(4,4).T
        T=np.eye(4)
        if 'rotation' in n:x,y,z,w=n['rotation'];T[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
        if 'scale' in n:T[:3,:3]=T[:3,:3]@np.diag(n['scale'])
        if 'translation' in n:T[:3,3]=n['translation']
        return T
    pai={c:i for i,n in enumerate(J['nodes']) for c in n.get('children',[])}
    for i,n in enumerate(J['nodes']):
        if 'mesh' not in n:continue
        T=loc(n);k=i
        while k in pai:k=pai[k];T=loc(J['nodes'][k])@T
        yield n,ident if 'skin' in n else T
def fontes():
    J,acc=abre(f'{TRAB}/x_{M}/maps/{M}/worldnodes/');c={}
    for n in J['nodes']:
        if 'mesh' in n:yield J,acc,c,n,np.array(n['matrix'],'f8').reshape(4,4).T if 'matrix' in n else ident,None
    L=lista(M)
    ab={}
    for o in L:
        f=arquivo(M,o['m'])
        if not f:continue
        if f not in ab:ab[f]=(*abre(f),{}) if json.load(open(f)).get('buffers') else None
        if ab[f] is None:continue
        for n,T in nos(ab[f][0]):yield *ab[f],n,T,o
S={};LK=[];lnm={};vis_l={};nr=0
for J,acc,c,n,T,ob in fontes():
    for p in J['meshes'][n['mesh']]['primitives']:
        if 'material' not in p:continue
        m=J['materials'][p['material']];v=m.get('extras',{}).get('vmat',{});nm=v.get('Name',m['name']).rsplit('/',1)[-1][:-5]
        # sem coordenada de luz própria: a 1 só vale se tiver o passo e o teto (0,875) da luz do mapa
        A=p['attributes'];ruim=False
        if ob is None and 'TEXCOORD_1' in A and 'TEXCOORD_2' not in A:
            a1=A['TEXCOORD_1']
            if a1 not in vis_l:
                x=acc(a1).astype('f8');vis_l[a1]=(np.ptp(x,0).max()>1e-6 and x.min()>=-1e-3 and x.max()<=1.001) and (x.max()>.8752 or np.abs(x*65535-np.round(x*65535)).max()>.05)
            ruim=vis_l[a1]
        if nm not in NO and not ruim:continue
        k=(p['indices'],p['attributes']['POSITION'])
        if k not in c:
            i=acc(p['indices'])[:,0].astype('u4');u,i=np.unique(i,return_inverse=True);c[k]=(u,i.astype('u4'))
        u,i=c[k];A=p['attributes'];P=acc(A['POSITION'])[u].astype('f8');P=(P@T[:3,:3].T+T[:3,3])/.0254;P=P[:,[2,0,1]].astype('f4')
        N=acc(A['NORMAL'])[u].astype('f8')@T[:3,:3].T;N=N[:,[2,0,1]];N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if ob is not None:P=(P@ob['A'].T+ob['o']).astype('f4');N=N@np.linalg.inv(ob['A']);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        if ruim:LK.append((np.round((P-mn)/ex*65535),np.round(N*127),np.round(np.clip(acc(A['TEXCOORD_1'])[u]*1.14284,0,1)*65534)));lnm[nm]=lnm.get(nm,0)+len(i)//3
        if nm not in NO:continue
        U=acc(A['TEXCOORD_0'])[u].astype('f8');f=np.abs(U).max()>30 or not any('TexCoordScale' in k and x!=[1,1] and [round(z)==z for z in x[:2]]!=[True,True] for k,x in v.get('VectorParams',{}).items())
        S.setdefault(nm,[]).append((np.round((P-mn)/ex*65535),np.round(N*127),U-(np.floor(U.mean(0)) if f else 0),U,i.reshape(-1,3)))
def chave(*a):
    a=np.ascontiguousarray(np.concatenate([x.astype('i4') for x in a],1));return a.view(f'V{a.shape[1]*4}').ravel()
def passo(t): # menor salto inteiro que não muda a repetição de nenhuma camada
    L=[x[:4] for x in t.get('uv',[])]
    for k in(1,2,4,8,16,32,64):
        if all(abs(z*k-round(z*k))<2e-3 for x in L for z in x):return max(k,4)
    return 0
if LK:
    kb=chave(*[np.concatenate([x[j] for x in LK]) for j in range(3)]);kv=chave(V['p'],V['n'][:,:3],V['l']);r=np.isin(kv,kb);V=V.copy();V['l'][r]=65535
    q=r[I].reshape(-1,3);print('luz errada: pontos',r.sum(),'triângulos',q.all(1).sum(),'parciais',(q.any(1)&~q.all(1)).sum(),'de',len(q),'achados %.3f'%(np.isin(kb,kv).mean()),sorted(lnm.items(),key=lambda x:-x[1])[:6])
T=I.reshape(-1,3);tm=mt[T[:,0]];NV=[V];cont=len(V);T2=T.copy();rel=[]
for i in sorted(alvo):
    t=MT[i];g=S.get(t['n']);sel=np.flatnonzero(tm==i)
    if not len(sel):continue
    C=T[sel];q=t['ue'];W=V[C.ravel()];kk=chave(W['p'],W['n'][:,:3],W['u'])
    if not g:rel.append((i,t['n'],q,'sem original',len(sel)));continue
    of=np.cumsum([0]+[len(x[0]) for x in g]);P=np.concatenate([x[0] for x in g]);N=np.concatenate([x[1] for x in g]);U=np.concatenate([x[2] for x in g]);UR=np.concatenate([x[3] for x in g]);TR=np.concatenate([x[4]+o for x,o in zip(g,of)])
    ko=chave(P,N,np.clip(np.round(U*q),-32767,32767));tk,iv=np.unique(np.r_[ko,kk],return_inverse=True);io,ic=iv[:len(ko)],iv[len(ko):].reshape(-1,3)
    # 1) o mesmo triângulo no original (qualquer giro)
    def gira(a):
        s=a.argmin(1);return np.stack([a[np.arange(len(a)),(s+j)%3] for j in range(3)],1),s
    a,sa=gira(io[TR]);b,sb=gira(ic);ka,kb=chave(a),chave(b);oa=np.argsort(ka,kind='stable');kas=ka[oa];po=np.searchsorted(kas,kb);ok=(po<len(kas));ok[ok]=kas[po[ok]]==kb[ok];res=np.full((len(sel),3),-1,'i8')
    w=np.flatnonzero(ok);to=oa[po[w]]
    for j in range(3):res[w,(sb[w]+j)%3]=TR[to,(sa[to]+j)%3]
    # 2) triângulo simplificado: um ponto original por canto, todos do mesmo pedaço quando der
    fal=np.flatnonzero(~ok);nf=0
    if len(fal):
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        cc=connected_components(coo_matrix((np.ones(len(TR)*2,'u1'),(np.r_[TR[:,0],TR[:,1]],np.r_[TR[:,1],TR[:,2]])),shape=(len(P),)*2),directed=False)[1]
        # cantos com posição e normal conhecidas; o pedaço é decidido pelo canto com menos candidatos
        ordn=np.argsort(io,kind='stable');ios=io[ordn];lo=np.searchsorted(ios,ic[fal],'left');hi=np.searchsorted(ios,ic[fal],'right')
        for z,(l,h) in zip(fal,zip(lo,hi)):
            if (h==l).any():nf+=1;continue
            cs=[ordn[l[j]:h[j]] for j in range(3)];s=[set(cc[x]) for x in cs];co=s[0]&s[1]&s[2]
            if co:k=min(co);r=[x[cc[x]==k] for x in cs]
            else:r=cs
            if max(len(x) for x in r)>1: # menor contorno na textura entre as opções
                a=r[0][:6];b_=r[1][:6];c_=r[2][:6];d=np.linalg.norm(UR[a][:,None,None]-UR[b_][None,:,None],axis=-1)+np.linalg.norm(UR[b_][None,:,None]-UR[c_][None,None],axis=-1)+np.linalg.norm(UR[a][:,None,None]-UR[c_][None,None],axis=-1);x,y,zz=np.unravel_index(d.argmin(),d.shape);r=[a[x:],b_[y:],c_[zz:]]
            res[z]=[x[0] for x in r]
    bom=(res>=0).all(1);UN=np.where(bom[:,None,None],UR[np.maximum(res,0)],V['u'][C]/q)
    k=passo(t)
    if k:
        # um salto só por pedaço ligado (menos pontos repetidos); pedaço grande demais é dividido por triângulo
        ce=UN.mean(1);UN-=(np.round(ce/k)*k)[:,None]
    # triângulo com muitas repetições não pode baixar a precisão dos outros: um punhado encolhe, o resto ganha uma cópia do material com passo próprio
    tx=np.abs(UN).max((1,2));Pt=V['p'][C]/65535.*ex;ar=np.linalg.norm(np.cross(Pt[:,1]-Pt[:,0],Pt[:,2]-Pt[:,0]),axis=1)/2;fo=tx>8;enc=0
    if k and fo.any() and ar[fo].sum()/ar.sum()<.002 and ar[fo].max()<200:enc=fo.sum();ce=UN[fo].mean(1,keepdims=True);UN[fo]=(ce-np.round(ce))+(UN[fo]-ce)*(6/tx[fo])[:,None,None];tx=np.abs(UN).max((1,2))
    ps=[]
    for cl,w in enumerate((tx<=8,(tx>8)&(tx<=64),tx>64)):
        if not w.any():continue
        q2=int(min(8192,32000/max(tx[w].max(),1e-3)));idx=i
        if ps:idx=len(MT);MT.append({**t,'de':i})
        MT[idx]['ue']=q2;W=V[C[w].ravel()];A=W.copy();A['u']=np.round(UN[w].reshape(-1,2)*q2);A['m']=(A['m']&0xfe00)|idx
        uu,inv=np.unique(A.view('V24'),return_inverse=True);NV.append(uu.view(DT));T2[sel[w]]=(inv.reshape(-1,3)+cont);cont+=len(uu);ps.append((idx,q2,int(w.sum())))
    rel.append((i,t['n'][:44],q,'->',ps,'salto',k,'tri',len(sel),'iguais %.3f'%ok.mean(),'sem %d'%(~bom).sum(),'encolhidos %d'%enc))
assert len(MT)<=511
for r in rel:print(*r)
V2=np.concatenate(NV);I2=T2.ravel();_,pri=np.unique(I2,return_index=True);od=I2[np.sort(pri)];nv=np.zeros(len(V2),'u4');nv[od]=np.arange(len(od));I2=nv[I2].astype('u4');V2=V2[od]
EV=bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V2).view('u1').reshape(len(V2),24),len(V2),24));EI=bytes(mo.encode_index_buffer(np.ascontiguousarray(I2),len(I2),len(V2)));b=[EV,EI,*R[2:]]
H.update(nv=len(V2),ni=len(I2),tam=[len(x) for x in b]);j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(f'{SAI}/{M}.vis','wb').write(gzip.compress(b'VIS1'+struct.pack('<I',len(j))+j+b''.join(b),6,mtime=0))
print(M,'pontos',len(V),'->',len(V2),'%.1f -> %.1f MB'%(os.path.getsize(f'{VELHO}/{M}.vis')/1e6,os.path.getsize(f'{SAI}/{M}.vis')/1e6))
