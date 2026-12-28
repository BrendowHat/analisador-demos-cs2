# tira de um .vis ou .lev publicado as peças que não existem no competitivo: as do Braço Direito (props.2v2, brush.blocker),
# as do Retakes e as que começam desligadas (StartDisabled). Compara triângulo por triângulo com o modelo original de cada peça.
# uso: python3 tira_modos.py de_mapa <pasta de trabalho, a mesma do corrige_vis.py> entrada saída [entrada saída ...]
import sys,os,re,struct,json,gzip,numpy as np,meshoptimizer as mo
from g import abre
DT=np.dtype([('p','<u2',3),('m','<u2'),('u','<i2',2),('l','<u2',2),('t','u1',4),('n','i1',4)])
MODO=re.compile(r'2v2|blocker|retake|wingman|deathmatch|cooperative|coop_|guardian|training',re.I)
def le(f):
    b=open(f,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);o=8+n;R=[]
    for k in H['tam']:R.append(b[o:o+k]);o+=k
    V=np.frombuffer(np.asarray(mo.decode_vertex_buffer(H['nv'],24,R[0])).tobytes(),DT);return b[:4],H,V,np.asarray(mo.decode_index_buffer(H['ni'],4,R[1])).astype('u4'),R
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
        yield n,np.eye(4) if 'skin' in n else T
def fora(M,TRAB):
    for x in re.split(r'====\d+====',open(f'{TRAB}/ents/maps/{M}/entities/default_ents.vents').read())[1:]:
        g=lambda k,d='':(lambda q:q[1].strip() if q else d)(re.search(r'(?i)\n'+k+r' +(?:resource_name:|resource:)?"?((?:\[PR#\])?[^"\]\n]*)',x));nome=g('targetname').replace('[PR#]','')
        if not g('model') or not g('classname').startswith(('func_','prop_')) or not(MODO.search(nome) or g('startdisabled').lower() in('true','1')):continue
        v=lambda k,d:[float(q) for q in (g(k) or d).strip('[').split(',')[:3]];p,y,r=np.radians(v('angles','0,0,0'));cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
        yield nome,g('model'),np.array([[cp*cy,sp*sr*cy-cr*sy,sp*cr*cy+sr*sy],[cp*sy,sp*sr*sy+cr*cy,sp*cr*sy-sr*cy],[-sp,sr*cp,cr*cp]])@np.diag(v('scales','1,1,1')),np.array(v('origin','0,0,0'))
def pecas(M,TRAB):
    ab={}
    for nome,m,A,o in fora(M,TRAB):
        f=next((q for q in(f'{TRAB}/obj/{M}/{m[:-5]}.gltf',f'{TRAB}/obj/pak/{m[:-5]}.gltf') if os.path.exists(q)),None)
        if not f:print('  sem modelo',nome,m);continue
        if f not in ab:
            ab[f]=[]
            if json.load(open(f)).get('buffers'):
                J,acc=abre(f)
                for n,T in nos(J):
                    for p in J['meshes'][n['mesh']]['primitives']:
                        if 'material' not in p:continue
                        mt=J['materials'][p['material']];nm=mt.get('extras',{}).get('vmat',{}).get('Name',mt['name']).rsplit('/',1)[-1][:-5];P=acc(p['attributes']['POSITION'])[np.unique(acc(p['indices'])[:,0])].astype('f8');ab[f].append((nm,((P@T[:3,:3].T+T[:3,3])/.0254)[:,[2,0,1]],acc(p['indices']).size//3))
        yield nome,m,[(nm,(P@A.T+o).astype('f4'),t) for nm,P,t in ab[f]]
ch=lambda q:(q[...,0].astype('i8')<<40)|(q[...,1].astype('i8')<<20)|q[...,2].astype('i8')
if __name__=='__main__':
    M,TRAB=sys.argv[1:3];L=list(pecas(M,TRAB))
    for ent,sai in zip(sys.argv[3::2],sys.argv[4::2]):
        mag,H,V,I,R=le(ent);T=I.reshape(-1,3);mn=np.array(H['mn'],'f4');K=ch(V['p'].astype('i8'))[T];mt=(V['m']&511)[T[:,0]];nomes=np.array([t.get('n','') for t in H['mat']])[mt];cai=np.zeros(len(T),bool);rel={}
        por={n:np.flatnonzero(nomes==n) for n in {nm for _,_,P in L for nm,_,_ in P}}
        for nome,m,P in L:
            for nm,p,t in P:
                s=por[nm]
                if not len(s):continue
                r=np.isin(K[s],ch(np.clip(np.round((p-mn)/H['ex']*65535),0,65535))).all(1);cai[s[r]]=True;a=rel.setdefault((nome,m.split('/')[-1],nm),[0,0,0]);a[0]+=1;a[1]+=int(r.sum());a[2]+=t
        print(M,ent.split('/')[-1],'triângulos',len(T),'tira',int(cai.sum()))
        for k,a in sorted(rel.items()):
            if a[1]:print('   ',*k,'peças %d, tirados %d de %d'%tuple(a))
        # as três faixas do índice (cheio, recorte, vidro) encolhem juntas
        fim=np.cumsum(H['fx'])//3;assert fim[-1]==len(T),(H['fx'],H['ni']);H['fx']=[int(3*(~cai[a:b]).sum()) for a,b in zip([0,*fim[:-1]],fim)]
        I2=T[~cai].ravel();_,pri=np.unique(I2,return_index=True);od=I2[np.sort(pri)];nv=np.zeros(len(V),'u4');nv[od]=np.arange(len(od));I2=nv[I2].astype('u4');V2=V[od]
        b=[bytes(mo.encode_vertex_buffer(np.ascontiguousarray(V2).view('u1').reshape(len(V2),24),len(V2),24)),bytes(mo.encode_index_buffer(np.ascontiguousarray(I2),len(I2),len(V2))),*R[2:]]
        H.update(nv=len(V2),ni=len(I2),tam=[len(x) for x in b]);j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(sai,'wb').write(gzip.compress(mag+struct.pack('<I',len(j))+j+b''.join(b),6,mtime=0))
