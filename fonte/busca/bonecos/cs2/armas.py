from comum import *;import shutil
from concurrent.futures import ProcessPoolExecutor
from tx import W as WT,KN
liv=json.load(open('/root/arm/livres.json'));OUT='/root/v18site/busca/armas/'
NMv,PAv,_=S['viewmodel'];LV=list(range(len(NMv)))
GL={os.path.basename(k):k for k in F}
MOD={}
for f in F:
    if f.startswith('weapon_') and not f.endswith('_physics') and f!='weapon_arms':
        k=re.sub(r'^weapon_(rif|snip|smg|pist|shot|mach)_|^weapon_','',f);MOD[k]=f
WF=dict(scar20='scar',glock18='glock',usp_silencer='usp',ak47='ak');VF=dict(ak47='ak',usp_silencer=None,m4a1_silencer=None)
ks=sorted({k.split('anims/')[1].rsplit('/',1)[0] for k in C});cm={}
def pasta(v,k):
    if k.startswith('knife'):
        if v=='world':return f'world/knife/{k[6:] if "default" in k else k}'
        return f'viewmodel/knife/{"_default_knife" if k=="knife_default_ct" else k}'
    G={'smokegrenade':'grenade_smokegrenade','flashbang':'grenade_flashbang','hegrenade':'grenade_hegrenade','incendiarygrenade':'grenade_incendiary','molotov':'grenade_molotov','decoy':'_default_grenade'}
    if k in G:return 'viewmodel/grenade/'+G[k] if v!='world' else 'world/grenade/'+('grenade_molotov' if k=='molotov' else '_default_grenade')
    if k=='c4':return v+'/equipment/c4'
    m=(WF if v=='world' else VF).get(k,k)
    if m is None:return 'viewmodel/pistol/_default_pistol' if 'usp' in k else 'viewmodel/rifle/_default_rifle'
    for t in('rifle','pistol'):
        if f'{v}/{t}/{t}_{m}' in ks:return f'{v}/{t}/{t}_{m}'
    raise KeyError((v,k))
def acha(d,*pre,nao='silent|leftempty|empty|slide_back|crouch|non_add|leftlast|rightlast'):
    L=sorted(p for p in C if p.startswith('animation/anims/'+d+'/'))
    for r in pre:
        for p in L:
            n=os.path.basename(p)[:-10]
            if re.match(r,n) and not(nao and re.search(nao,n)):return p
def corta(c,s,de=0):
    n=c['n'];dt=c['d']/max(1,n-1) if c['d'] else 1/30;a=int(round(de/dt));b=min(n,a+int(round(s/dt))+1);o=dict(c,Q=c['Q'][a:b],P=c['P'][a:b],n=b-a,d=dt*(b-a-1));o['arma']=[dict(x,Q=x['Q'][a:b],P=x['P'][a:b],n=b-a) for x in c['arma'] if x['n']==n];return o
def faz(k):
    f=MOD[k];P=Pac();g=Glb(F[f]);p=next(l.strip() for l in open(V+'ms.txt') if l.strip().endswith('/'+f+'.vmdl_c'));M=mats(p);ms=[m['name'] for m in g.j['meshes']];hd=any(m.endswith('body_hd') for m in ms)
    tk='knife_'+k[6:] if k.startswith('knife') else k;gr=k in('smokegrenade','flashbang','hegrenade','incendiarygrenade','molotov','decoy')
    pecas=['body_hd'] if hd else ['body_legacy','.body','unnamed_1'];
    fora=set()
    def mapa(m):
        if re.search('sticker|flame|digits|chargemeter|screen',m):fora.add(m);return None
        if 'liquid' in m:return 'vidro'
        if re.search('lens|glass',m):return 'lente'
        if 'shared_scope' in m:return 'preto'
        if re.search('bullet',m):return 'bala'
        return 'a'
    o,L=junta(g,pecas,M,mapa)
    N=g.j['nodes'];s=g.j['skins'][0];jn=[N[i]['name'] for i in s['joints']];ib=g.a(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);ra=ib[jn.index('weapon')]
    Pw=(o['P']@ra[:3,:3].T+ra[:3,3])*E;Nw=o['N']@ra[:3,:3].T
    us=sorted(set(o['J'][o['W']>0].tolist()));mp={v:i for i,v in enumerate(us)};J=np.where(o['W']>0,np.vectorize(lambda v:mp.get(v,0))(o['J']),0);JN=[jn[u] for u in us]
    bind=np.array([ra@np.linalg.inv(ib[u]) for u in us]);bind[:,:3,3]*=E;ibind=np.linalg.inv(bind)
    esc=min(800,32000/np.abs(Pw).max());h=malha(P,Pw,Nw,o['U'],J,o['W'],L,[22000,2200 if not gr and k!='c4' else 1500],esc)
    r=dict(k=k,malha=h,juntas=JN,cl='knife' if k.startswith('knife') or gr else 'pistol' if k=='c4' or '/pistol/' in pasta('world',k) else 'rifle',w={},v={})
    def partes(c):
        # peças que mexem (ferrolho, pente, gatilho): giro e lugar em relação à arma parada, por quadro
        if not c['arma']:return None
        x=c['arma'][0]
        if x['esq'] not in S:return None
        nm,pa,_=S[x['esq']];W,T=fk(x,pa);n=c['n'];q=np.zeros((n,len(JN),4));q[...,3]=1;t=np.zeros((n,len(JN),3))
        for i,nj in enumerate(JN):
            if nj not in nm:
                # osso de física, que as animações não trazem (o pano da molotov): fica preso à primeira peça
                if 'weapon' not in nm:
                    if i and JN[0] in nm:q[:,i]=q[:,0];t[:,i]=t[:,0]
                    continue
                R=W[:,0]@bind[i][:3,:3];Z=np.einsum('nij,j->ni',W[:,0],bind[i][:3,3])+T[:,0]
            else:R=W[:,nm.index(nj)];Z=T[:,nm.index(nj)]
            A=R@ibind[i][:3,:3];t[:,i]=np.einsum('nij,j->ni',R,ibind[i][:3,3])+Z
            w=np.sqrt(np.maximum(0,1+A[:,0,0]+A[:,1,1]+A[:,2,2]))/2;xx=np.sqrt(np.maximum(0,1+A[:,0,0]-A[:,1,1]-A[:,2,2]))/2;yy=np.sqrt(np.maximum(0,1-A[:,0,0]+A[:,1,1]-A[:,2,2]))/2;zz=np.sqrt(np.maximum(0,1-A[:,0,0]-A[:,1,1]+A[:,2,2]))/2
            z4=np.stack([xx,yy,zz,w],-1);m=z4.argmax(1);s1=np.stack([A[:,2,1]-A[:,1,2],A[:,0,2]-A[:,2,0],A[:,1,0]-A[:,0,1]],-1);sy=np.stack([A[:,0,1]+A[:,1,0],A[:,0,2]+A[:,2,0],A[:,1,2]+A[:,2,1]],-1)
            sg=np.ones((n,4))
            for f in range(n):
                if m[f]==3:sg[f,:3]=np.where(s1[f]<0,-1,1)
                elif m[f]==0:sg[f]=[1,-1 if sy[f,0]<0 else 1,-1 if sy[f,1]<0 else 1,-1 if s1[f,0]<0 else 1]
                elif m[f]==1:sg[f]=[-1 if sy[f,0]<0 else 1,1,-1 if sy[f,2]<0 else 1,-1 if s1[f,1]<0 else 1]
                else:sg[f]=[-1 if sy[f,1]<0 else 1,-1 if sy[f,2]<0 else 1,1,-1 if s1[f,2]<0 else 1]
            q[:,i]=z4*sg
        if np.abs(t).max()<.004 and (1-np.abs(q[...,3])).max()<1e-6:return None
        return dict(q=P.poe(difq(q)),p=P.poe(difp(t,200)))
    def guarda(c,L):
        z=dict(n=c['n'],d=round(c['d'],4),q=P.poe(difq(c['Q'])),p=P.poe(difp(c['P'][:,L])));a=partes(c)
        if a:z['a']=a
        return z
    d=pasta('world',k);usa={}
    for n,pr,s in(('idle',('idle_(?!.*crouch)',),9),('idle_crouch',('idle_crouch',),9),('shoot',('shoot_right1','shoot',),.5),('shoot2',('shoot_left1',),.5),('draw',('draw_','draw'),1.4),('reload',('reload_','reload'),9),('pull',('pullpin',),2),('throw',('throw_overhand',),1.5),('plant',('planting',),9)):
        p=acha(d,*pr,nao='silent|empty|non_add|last' if n=='idle_crouch' else 'silent|empty|slide_back|crouch|non_add|last')
        if not p:continue
        if n=='reload' and len([1])and k in('nova','sawedoff','xm1014'):p=p
        c=C[p];usa['w.'+n]=os.path.basename(p)[:-10];assert c['ad']==(n in('idle','idle_crouch','shoot','shoot2')),(p,c['ad']);r['w'][n]=guarda(corta(c,s),liv)
    d=pasta('viewmodel',k)
    for n,pr,s in(('idle',('idle1?_',),0),('shoot',('shoot_right1','shoot1?_'),1.2),('shoot2',('shoot_left1',),1.2),('draw',('draw_silenced','draw_') if k=='usp_silencer' else ('draw_(?!sil)','draw'),1.6),('reload',('reload_','reload'),9),('pull',('pullpin',),2),('throw',('throw_overhand',),1.2),('plant',('plant',),9)):
        p=acha(d,*pr) or(acha(d,'idle2') if n=='idle' else None)
        if not p:continue
        c=C[p];usa['v.'+n]=os.path.basename(p)[:-10];r['v'][n]=guarda(corta(c,s),LV)
    esq=next((S[x['esq']] for c in[C[p] for p in C if d in p] for x in c['arma'] if x['esq'] in S),None)
    for z in S:
        if z.replace('galil','galilar')==k or z==k:esq=S[z]
    if esq and 'muzzle' in esq[0]:
        W,T=fk(dict(Q=esq[2][None,:,4:],P=esq[2][None,:,:3]),esq[1]);r['cano']=[round(float(x),2) for x in T[0,esq[0].index('muzzle')]]
    if gr:
        # as granadas já estão no site com a textura original: o desenho é o mesmo na mão
        x=gzip.decompress(open('/root/v18site/busca/granadas.bin','rb').read());nh=struct.unpack_from('<I',x)[0];GH=json.loads(x[4:4+nh]);r['tex']={}
        for i,q in enumerate(GH[{'smokegrenade':'smoke','flashbang':'flash','hegrenade':'he','incendiarygrenade':'inc','molotov':'fire','decoy':'decoy'}[k]]):
            z=lambda a:x[4+nh+a[0]:4+nh+a[0]+a[1]];r['tex']['a' if not i else 'b']=dict(c=P.poe(z(q['c'])),t=P.poe(z(q['t'])),nome=q['m'])
    else:r['tex']={'a':texturas(P,tk,2048 if hd else 1024,1024,q=72 if hd else 78,arma=True)}
    t=P.grava(r,OUT+k+'.bin');return k,t//1000,h['n'],[sum(q[2] for q in z)//3 for z in h['niv']],r['cl'],sorted(fora),{t for t,_ in L},r.get('cano'),usa,{n:round(v['d'],2) for n,v in r['v'].items()}
def bracos():
    P=Pac();H=dict(pais=PAv,nomes={n:i for i,n in enumerate(NMv)},lados={},tex={})
    TX={'CT':{'glove_hardknuckle_black':'ct_glove','sleeve_ctm_sas':'ct_sleeve','bare_arm_133':'arm'},'T':{'glove_fullfinger':'t_glove','bare_arm_133':'arm','tm_phoenix_v2_body_variante':None}}
    for lado,m in(('CT','ctm_sas'),('T','tm_phoenix')):
        M=mats(f'agents/models/{m}/{m}.vmdl_c');g=Glb(F[m]);v=[]
        o,L=junta(g,['firstperson_default_gloves_arms','firstperson_sleeves'],M,lambda x:(v.append(x),TX[lado].get(x))[1]);print(lado,v,[(t,len(i)//3) for t,i in L])
        J,b,pm,tor=paleta(g,o['J'],o['W'],NMv);pm[:,:3,3]*=E;h=malha(P,o['P']*E,o['N'],o['U'],J,o['W'],L,[60000],400);h.update(b=b,m=P.poe(pm[:,:3].astype('<f4')),tor=tor);H['lados'][lado]=h
    for k in('ct_glove','ct_sleeve','t_glove','arm'):H['tex'][k]=texturas(P,k,1024,1024,q=82)
    print('bracos',P.grava(H,'/root/v18site/busca/bracos.bin'))
if __name__=='__main__':
    if len(sys.argv)<2:shutil.rmtree(OUT,ignore_errors=True);bracos()
    K=sys.argv[1:] or sorted(MOD);tot=0
    for k in K:
        z=faz(k);tot+=z[1];print(*z)
    print('total',tot,'KB',len(K))
