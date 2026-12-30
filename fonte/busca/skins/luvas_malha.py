# malha das luvas de cada tipo, para as mãos em primeira e terceira pessoa. -> /root/w/sk/l/<def>.bin
import sys;sys.path.insert(0,'/root/w/s');sys.path.insert(0,'/home/user/analisador-demos-cs2/fonte/busca/bonecos/cs2')
import types;_f=types.ModuleType('fk');import numpy as np
_t=open('/home/user/analisador-demos-cs2/fonte/busca/bonecos/cs2/fk.py').read();_f.np=np;exec(_t[_t.index('def rot'):_t.index('def mul')],_f.__dict__);sys.modules['fk']=_f
import glob,gzip,struct,json,subprocess,tempfile,os
from g import Glb
import comum as C
C.rot=_f.rot
S='/home/user/analisador-demos-cs2/busca/'
def cab(b):
    x=gzip.decompress(open(S+b+'.bin','rb').read());n=struct.unpack_from('<I',x)[0];return json.loads(x[4:4+n]),np.frombuffer(x[4+n:],'u1')
HB,BB=cab('bracos');HC,BC=cab('bonecos')
NMv=sorted(HB['nomes'],key=HB['nomes'].get)
NMw=[None]*len(HC['pais'])
for k,v in HC['nomes'].items():NMw[v]=k
D={5027:'bloodhound',5028:'fingerless',5029:'hardknuckle',5030:'sporty',5031:'slick',5032:'handwrap',5033:'motorcycle',5034:'specialist',5035:'hydra',4725:'brokenfang'}
for i,n in((9,'arm_upper_L'),(10,'arm_lower_L'),(13,'arm_upper_R'),(14,'arm_lower_R')):NMw[i]=n
for l,o in(('L',28),('R',48)):
    for a,d in(('middle',0),('pinky',4),('index',8),('thumb',12),('ring',15)):
        for q,s in enumerate(['0','1','2'] if a=='thumb' else ['meta','0','1','2']):NMw[o+d+q]=f'finger_{a}_{s}_{l}'
NMw=[n or f'?{i}' for i,n in enumerate(NMw)]
def faz(d,k):
    g=Glb(f'/root/w/glb2/glove_{k}.glb');P=C.Pac();out={}
    for q,s,NM,H in(('v','viewmodel',NMv,HB),('w','worldmodel',NMw,HC)):
        mi=next(i for i,e in enumerate(g.j['meshes']) if e['name'].endswith(s));nd=next(n for n in g.j['nodes'] if n.get('mesh')==mi);sk=g.j['skins'];g2=g.j['skins']=[sk[nd['skin']]]+sk[1:]
        o={x:[] for x in 'PNUJW'};L=[];n=0
        for p in g.j['meshes'][mi]['primitives']:
            a=p['attributes'];I=g.a(p['indices']).ravel().astype('u4');U=g.a(a['TEXCOORD_0']).astype('f4');T=len(I)//3
            # o braço de fora é sempre a mesma malha; os pedaços da luva usam a mesma imagem nas duas mãos, espelhada
            pele=T in(4868,1216,5386,4776) if q=='v' else k in('bloodhound','brokenfang','handwrap','hydra') and p is g.j['meshes'][mi]['primitives'][0] or k=='fingerless' and T==1466
            if not pele:U[:,0]=np.abs(U[:,0])
            v=g.a(a['POSITION']);o['P'].append(v);o['N'].append(g.a(a['NORMAL']));o['U'].append(U);o['J'].append(g.a(a['JOINTS_0']).astype(int));o['W'].append(g.a(a['WEIGHTS_0']).astype('f8'));L.append(('arm' if pele else 'luva',I+n));n+=len(v)
        o={x:np.concatenate(v) for x,v in o.items()};L=[(t,np.concatenate([i for u,i in L if u==t])) for t in dict.fromkeys(t for t,_ in L)]
        J,b,pm,_=C.paleta(g,o['J'],o['W'],NM);g.j['skins']=sk
        nm=lambda x:NM[x] if x<len(NM) else C.VIRT[x-len(NM)]
        ix={}
        for l in('CT','T'):
            B=H['lados'][l]['b'];ix[l]=np.array([B.index(x if x in B else NM.index(nm(x).replace('attachHand','hand'))) for x in b])
        js={}
        P0=C.malha(P,o['P']*C.E,o['N'],o['U'],ix['CT'][J],o['W'],L,[60000] if q=='v' else [60000,900],400);h=P0
        # a mesma malha com as juntas do outro lado: troca só a coluna das juntas
        ob,nb=h['j'];jj=np.frombuffer(b''.join(P.D)[ob:ob+nb],'u1');tr=np.zeros(256,'u1');tr[ix['CT']]=ix['T'];assert len(set(ix['CT']))==len(ix['CT']) or all(len(set(ix['T'][ix['CT']==c]))==1 for c in ix['CT']),k
        h['jT']=P.poe(tr[jj]);out[q]=h
    z=P.grava(out,f'/root/w/sk/l/{d}.bin');print(d,k,z//1024,'KB',[(q,[[(t,n//3) for t,_,n in x] for x in h['niv']]) for q,h in out.items()])
if __name__=='__main__':
    for d,k in D.items():faz(d,k)
