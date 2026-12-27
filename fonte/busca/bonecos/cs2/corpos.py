from comum import *
P=Pac();H=dict(lados={},tex={},conj={})
NM,PA,_=S['worldmodel'];NB=len(NM)
TX={'CT':{'ctm_sas_body':'ct_body','ctm_sas_bodylegs':'ct_legs','ctm_sas_head_gasmask':'ct_head','ctm_sas_lenses':'lente','glove_hardknuckle_black':'ct_glove'},'T':{'tm_phoenix_v2_body_variante':'t_body','tm_phoenix_v2_legs_variantb':'t_legs','tm_phoenix_v2_balaclava_varianta':'t_head','glove_fullfinger':'t_glove','bare_arm_133':'arm'}}
for lado,m in(('CT','ctm_sas'),('T','tm_phoenix')):
    M=mats(f'agents/models/{m}/{m}.vmdl_c');g=Glb(F[m]);fora=set()
    def mapa(x):
        if x not in TX[lado]:fora.add(x)
        return TX[lado].get(x)
    o,L=junta(g,['thirdperson_body','thirdperson_default_gloves'],M,mapa);print(lado,[(t,len(i)//3) for t,i in L],'fora',fora)
    J,b,pm,tor=paleta(g,o['J'],o['W'],NM);pm[:,:3,3]*=E;h=malha(P,o['P']*E,o['N'],o['U'],J,o['W'],L,[60000,5000],400)
    h.update(b=b,m=P.poe(pm[:,:3].astype('<f4')),tor=tor);H['lados'][lado]=h;print(lado,h['n'],[sum(q[2] for q in z)//3 for z in h['niv']],'ossos',len(b))
for k in sorted({t for l in H['lados'].values() for z in l['niv'] for t,_,_ in z}):
    if k!='lente':H['tex'][k]=texturas(P,k,2048 if 'body' in k else 1024,1024,q=82,rug=.62 if k=='ct_body' else None)
# movimentos: os mesmos nomes nos três jeitos de segurar (arma longa, pistola, faca e granada)
D8=['n','ne','e','se','s','sw','w','nw'];LS=[f'{a}_{d}' for a in('run','walk','crouch') for d in D8]+['idle','idle_crouch','inair_stand','inair_crouch_stand','jump_stand','jump_n','turn_left_45','turn_right_45']
K={(c,n):cl(f'world/{c}/_default_{c}/{n}_{c}') for c in('rifle','pistol','knife') for n in LS}
ref=K['rifle','idle']['P'][0]
outros=[v for k,v in C.items() if '/world/' in k and v['esq']=='worldmodel' and ('+non_add' in k or not v['ad'])]
liv=[b for b in range(NB) if max(np.abs(v['P'][:,b]-ref[b]).max() for v in outros)>.02];print('livres',[NM[b] for b in liv])
E2=E
def vel(c):
    W,T=fk(c,PA);v=[]
    for f in('ball_L','ball_R'):
        p=T[:-1,NM.index(f)];m=p[:,2]<p[:,2].min()+.6;v.append(np.median(np.hypot(*(np.roll(p,-1,0)-p)[m,:2].T)))
    return round(float(np.mean(v)/(c['d']/(c['n']-1))))
def guarda(c,**x):return dict(n=c['n'],d=round(c['d'],4),q=P.poe(difq(c['Q'])),p=P.poe(difp(c['P'][:,liv])),**x)
for (c,n),v in K.items():H['conj'].setdefault(c,{})[n]=guarda(v,v=vel(v) if n[:3] in('run','wal','cro') else 0)
for n in('death_chest_a','death_gut_a','flashed','flashed_crouch'):
    p='animation/anims/world/shared/'+n+'.vnmclip_c'
    if p not in C:
        from pak import tem,le
        assert tem(p),p;f='/root/arm/raw/'+p;os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(le(p));import clip;C[p]=clip.ler(f)
    H['conj']['rifle'][n]=guarda(C[p],v=0)
print({k:(round(v['d'],2),v['v']) for k,v in H['conj']['pistol'].items() if v['v']})
H.update(pais=PA,nomes={n:NM.index(n) for n in('pelvis','spine_0','spine_1','spine_2','spine_3','neck_0','head_0','clavicle_L','clavicle_R','wpn','wpnPivot','hand_R','hand_L')},fixo=P.poe(ref.astype('<f4')),livres=liv)
json.dump(liv,open('/root/arm/livres.json','w'));print(P.grava(H,'/root/v18site/busca/bonecos.bin'))
