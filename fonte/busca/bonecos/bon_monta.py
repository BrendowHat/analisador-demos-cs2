import sys,json,gzip,subprocess,numpy as np;sys.path.insert(0,'/root/g3d')
from bon_pose import *
E=1/.0254
def tex(g,mi,uv):
    m=g.j['materials'][mi];p=m.get('pbrMetallicRoughness',{});k=p.get('baseColorTexture')
    f=np.array(p.get('baseColorFactor',[1,1,1,1])[:3])
    def abre(q,lado):
        im=Image.open(g.d+g.j['images'][g.j['textures'][q['index']]['source']]['uri']).convert('RGB');return np.asarray(im.resize((lado,lado),Image.BOX)).astype('f4')/255
    def am(A,uv):
        n=len(A);u=(uv%1)*n-.5;i=np.floor(u).astype(int);w=u-i;r=0
        for a in(0,1):
            for b in(0,1):r=r+A[(i[:,1]+b)%n,(i[:,0]+a)%n]*((w[:,0] if a else 1-w[:,0])*(w[:,1] if b else 1-w[:,1]))[:,None]
        return r
    c=am(abre(k,512),uv) if k else np.ones((len(uv),3))*.12
    o=m.get('occlusionTexture')
    import os
    if o and os.path.exists(g.d+g.j['images'][g.j['textures'][o['index']]['source']]['uri']):c=c*(.45+.55*am(abre(o,512),uv)[:,:1])
    return c*f
def malha(g,nomes):
    P=[];U=[];N=[];J=[];W=[];I=[];K=[];n=0
    for me in g.j['meshes']:
        if not any(me['name'].endswith(q) for q in nomes):continue
        for p in me['primitives']:
            a=p['attributes'];v=g.a(a['POSITION']);uv=g.a(a['TEXCOORD_0']);P.append(v);N.append(g.a(a['NORMAL']));J.append(g.a(a['JOINTS_0']).astype(int));W.append(g.a(a['WEIGHTS_0']).astype('f8'));K.append(tex(g,p['material'],uv));I.append(g.a(p['indices']).ravel().astype('u4')+n);n+=len(v)
    return [np.concatenate(x) for x in(P,N,J,W,K,I)]
def simplifica(P,I,alvo):
    P.astype('<f4').tofile('/tmp/bon/s.p');I.astype('<u4').tofile('/tmp/bon/s.i');open('/tmp/bon/s.mjs','w').write("""import{MeshoptSimplifier as S}from'%s';import fs from'fs';await S.ready;const r=f=>{const b=fs.readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};const p=new Float32Array(r('/tmp/bon/s.p')),i=new Uint32Array(r('/tmp/bon/s.i'));const[o,e]=S.simplify(i,p,3,%d,1,['Permissive','Prune']);fs.writeFileSync('/tmp/bon/s.o',Buffer.from(o.buffer,o.byteOffset,o.byteLength));console.log(i.length/3,o.length/3,e)"""%(MO,alvo*3));print(subprocess.run(['node','/tmp/bon/s.mjs'],capture_output=True,text=True));return np.fromfile('/tmp/bon/s.o','<u4')
def solda(P,I):# mesma posição = mesmo vértice, para a simplificação não rasgar nas emendas
    _,p,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True);return p[inv.ravel()][I]
MO=subprocess.run("find / -path /proc -prune -o -name 'meshopt_simplifier.js' -print 2>/dev/null | head -1",shell=True,capture_output=True,text=True).stdout.strip()
def src(v):return v
H={};D=[];off=0
def poe(a):
    global off
    b=a.tobytes();b+=b'\0'*(-len(b)%4);o=off;D.append(b);off+=len(b);return[o,int(a.size)]
for lado,m,arma in(('CT','ctm_sas','m4a4/weapon_rif_m4a4'),('T','tm_phoenix','ak47/weapon_rif_ak47')):
    g,N,s,pai,loc=modelo(f'{B}out/agents/models/{m}/{m}.glb');J=s['joints'];nm=[N[i]['name'] for i in J];ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    P,No,Jo,We,K,I=malha(g,['thirdperson_body','thirdperson_default_gloves']);We=We/We.sum(1,keepdims=True)
    I=I.reshape(-1)
    a,Na,sa,pa,la=modelo(f'{B}out/weapons/models/{arma}.glb');Q,Nq,_,_,Kq,Iq=malha(a,['body_hd' if lado=='CT' else 'body_legacy']);Iq=simplifica(Q,solda(Q,Iq),3500)
    raizA=next(i for i,n in enumerate(Na) if n['name']=='weapon');iA=np.linalg.inv(la[raizA])
    I=np.concatenate([I,Iq+len(P)]);u,I=np.unique(I,return_inverse=True);I=I.ravel()
    col=np.concatenate([K,Kq])[u];h={'n':len(u),'c':poe(np.c_[np.clip(col*255,0,255),np.zeros(len(u))].astype('u1')),'i':poe(I.astype('<u2'))}
    for po in('idle_rifle','idle_crouch_rifle'):
        R=pose(po);L={};S={}
        for i,(t,q) in enumerate(R):
            l=mat(np.array(t[:3])*.0254,q);
            if PA[i]<0:l=loc[J[nm.index('root_motion')]]@l
            S[i]=(S[PA[i]] if PA[i]>=0 else np.eye(4))@l
            if NM[i] in nm:L[J[nm.index(NM[i])]]=l
        W=np.array(mundo(N,s,pai,loc,L))@ib;M=(W[Jo]*We[...,None,None]).sum(1)
        p=np.einsum('nij,nj->ni',M[:,:3,:3],P)+M[:,:3,3];n=np.einsum('nij,nj->ni',M[:,:3,:3],No)
        w=S[NM.index('wpn')]@iA;p2=Q@w[:3,:3].T+w[:3,3];n2=Nq@w[:3,:3].T
        p=src(np.concatenate([p,p2]))[u]*E;n=src(np.concatenate([n,n2]))[u];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        cb=S[NM.index('head_0')][:3,3];print(lado,po,len(u),len(I)//3,'min',p.min(0).round(1),'max',p.max(0).round(1),'cabeça',src(cb[None])[0]*E)
        p[:,2]-=min(0,p[:,2].min());h[po]=poe(np.round(np.c_[p*200,np.zeros(len(p))]).clip(-32767,32767).astype('<i2'));h[po+'_n']=poe(np.round(np.c_[n*127,np.zeros(len(n))]).astype('i1'))
    H[lado]=h
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);x=struct.pack('<I',len(j))+j+b''.join(D);open('/root/v18site/busca/bonecos.bin','wb').write(gzip.compress(x,9));print(len(x),len(gzip.compress(x)))
