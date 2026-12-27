# bonecos com esqueleto: malha do jogo com pesos + clipes do jogo, num arquivo só
import sys,json,gzip,struct,subprocess,numpy as np
sys.path.insert(0,'/root/g3d');sys.path.insert(0,'/root/anim')
s=open('/root/g3d/bon_monta.py').read();exec(s[:s.index('H={};D=[]')])
import fk;C=fk.C;NB=75
H={'lados':{},'clipes':{}};D=[];off=0
def poe(a):
    global off
    b=a.tobytes();b+=b'\0'*(-len(b)%4);o=off;D.append(b);off+=len(b);return[o,int(a.size)]
for lado,m,arma in(('CT','ctm_sas','m4a4/weapon_rif_m4a4'),('T','tm_phoenix','ak47/weapon_rif_ak47')):
    g,N,s,pai,loc=modelo(f'{B}out/agents/models/{m}/{m}.glb');J=s['joints'];nm=[N[i]['name'] for i in J];ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    P,No,Jo,We,K,I=malha(g,['thirdperson_body','thirdperson_default_gloves']);We=We/We.sum(1,keepdims=True);I=I.reshape(-1)
    a,Na,sa,pa,la=modelo(f'{B}out/weapons/models/{arma}.glb');Q,Nq,_,_,Kq,Iq=malha(a,['body_hd' if lado=='CT' else 'body_legacy']);Iq=simplifica(Q,solda(Q,Iq),3500)
    raizA=next(i for i,n in enumerate(Na) if n['name']=='weapon');iA=np.linalg.inv(la[raizA])
    # paleta: osso do clipe + matriz fixa (junta que o clipe não tem anda grudada no osso de cima)
    PB=[];PM=[]
    for q,j in enumerate(J):
        M=np.eye(4);i=j
        while N[i]['name'] not in NM:M=loc[i]@M;i=pai[i]
        PB.append(NM.index(N[i]['name']));PM.append(M@ib[q])
    PB.append(NM.index('wpn'));PM.append(iA);nw=len(PB)-1
    us=sorted(set(Jo[We>0].tolist())|{nw});mp={v:i for i,v in enumerate(us)}
    Jo=np.where(We>0,np.vectorize(lambda v:mp.get(v,0))(Jo),0)
    PM=np.array(PM)[us];PB=[PB[i] for i in us];PM[:,:3,3]*=E
    P=np.concatenate([P,Q])*E;No=np.concatenate([No,Nq]);Jo=np.concatenate([Jo,np.tile([mp[nw],0,0,0],(len(Q),1))]);We=np.concatenate([We,np.tile([1.,0,0,0],(len(Q),1))]);K=np.concatenate([K,Kq]);I=np.concatenate([I,Iq+len(P)-len(Q)])
    u,I=np.unique(I,return_inverse=True);I=I.ravel();P,No,Jo,We,K=P[u],No[u],Jo[u],We[u],K[u];No=No/(np.linalg.norm(No,axis=1,keepdims=True)+1e-9)
    w=np.round(We*255).astype(int);w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1)
    H['lados'][lado]=dict(n=len(u),p=poe(np.c_[np.round(P*200),np.zeros(len(P))].clip(-32767,32767).astype('<i2')),no=poe(np.c_[np.round(No*127),np.zeros(len(P))].astype('i1')),c=poe(np.c_[np.clip(K*255,0,255),np.zeros(len(P))].astype('u1')),j=poe(Jo.astype('u1')),w=poe(w.astype('u1')),i=poe(I.astype('<u2')),b=PB,m=poe(PM[:,:3].astype('<f4')))
    print(lado,len(u),len(I)//3,'paleta',len(us),'bind',P.min(0).round(1),P.max(0).round(1))
usa=[k for k in C if not k.startswith(('flinch','jump_add'))]
ref=C['idle']['P'][0];liv=[b for b in range(NB) if max(np.abs(C[k]['P'][:,b]-ref[b]).max() for k in usa)>.02];print('livres',[NM[b] for b in liv])
H.update(pais=PA,nomes={n:NM.index(n) for n in('pelvis','spine_0','spine_1','spine_2','spine_3','neck_0','head_0','wpn','wpnPivot','hand_R','hand_L')},fixo=poe(ref.astype('<f4')),livres=liv)
def vel(k):
    W,T=fk.fk(C[k]);i=NM.index;v=[]
    for f in('ball_L','ball_R'):
        p=T[:-1,i(f)];m=p[:,2]<p[:,2].min()+.6;v.append(np.median(np.hypot(*(np.roll(p,-1,0)-p)[m,:2].T)))
    return float(np.mean(v)/(C[k]['d']/(C[k]['n']-1)))
for k in usa:
    c=C[k];q=c['Q'].copy()
    for f in range(1,c['n']):q[f]*=np.where((q[f]*q[f-1]).sum(1)<0,-1,1)[:,None]
    q=np.round(q*32767).astype('<i2').transpose(1,0,2);d=np.diff(q,axis=1,prepend=np.zeros_like(q[:,:1])).astype('<i2')
    p=np.round(c['P'][:,liv]*200).clip(-32767,32767).astype('<i2').transpose(1,0,2);e=np.diff(p,axis=1,prepend=np.zeros_like(p[:,:1])).astype('<i2')
    H['clipes'][k]=dict(n=c['n'],d=round(c['d'],4),q=poe(d),p=poe(e),v=round(vel(k)) if k[:3] in('run','wal','cro') else 0)
print({k:v['v'] for k,v in H['clipes'].items() if v['v']})
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);x=struct.pack('<I',len(j))+j+b''.join(D);z=gzip.compress(x,9);open('/root/v18site/busca/corpos.bin','wb').write(z);print(len(x),len(z))
