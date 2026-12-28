# busca/movimentos.bin: os movimentos que faltavam nos bonecos (arranque, freada, giros, pulos, dano, defuse, quedas e gestos agachados).
# Lê os clipes já tirados do jogo em /root/arm/raw (ver tira.py). O bonecos.bin precisa existir: os ossos que mudam de lugar são os dele.
# uso: python3 movimentos.py [saída]
import gzip,json,os,re,struct,sys,numpy as np,clip
from concurrent.futures import ThreadPoolExecutor
R='/root/arm/raw/';A='animation/anims/world/';OUT=sys.argv[1] if len(sys.argv)>1 else '/root/v18site/busca/movimentos.bin';SITE=os.path.dirname(OUT) if os.path.exists(os.path.dirname(OUT)+'/bonecos.bin') else '/root/v18site/busca'
cab=lambda f:(lambda x:json.loads(x[4:4+struct.unpack_from('<I',x)[0]]))(gzip.open(f).read())
BO=cab(SITE+'/bonecos.bin');LIV=BO['livres'];D8=['n','ne','e','se','s','sw','w','nw'];CJ=('rifle','pistol','knife')
# ---------- lista: (grupo, nome no site) -> arquivo
L={}
for c in CJ:
    d=f'{c}/_default_{c}/';N=[f'planted_{v}{a}{x}' for v in('','slow_','walk_') for a in('e2w','w2e','n2s','s2n') for x in('','_crossleg')]
    N+=[f'turn_{l}_{g}{a}' for l in('left','right') for g in(23,34,45) for a in('','_crouch')]+[f'turn_{l}_loop_{g}{a}' for l in('left','right') for g in(45,90,180) for a in('','_crouch')]
    N+=[f'{p}{a}_{x}' for p in('jump','inair') for a in('','_crouch') for x in('stand','n','e','s','w')]
    for n in N:
        if n not in BO['conj'][c]:L[c,n]=d+f'{n}_{c}'
    # o jogo usa o clipe do outro lado no arranque para nordeste; os da faca não levam o nome dela
    for x in D8:L[c,'start_'+x]=d+f'planted_start_{"nw" if x=="ne" else x}'+('' if c=='knife' else '_'+c)
    s='' if c=='rifle' else '_'+c
    for n in('chest','chest_left','chest_right','chest_rear','head','head_left','head_right','head_rear','molotov'):L[c,'flinch_'+n]=f'shared/flinch_{n}{s}'
    for a in('','_crouch'):
        for f in('start','land'):L[c,f'soma_{f}{a}']=f'shared/jump_additive{a}_{f}'+('' if c=='knife' else '_'+c)
        for f in('enter','loop'):L[c,f'defuse_{f}{a}']=f'shared/defuse/defuse{a}_{f}_{c}'
for n,f in dict(golpe='frontswing',golpe_b='frontswing_b',facada='frontstab',costas='backstab_overhead').items():
    for a,b in(('',''),('_crouch','_crouching')):L['knife',n+a]=f'knife/_default_knife/{f}{b}_knife'
for n in('chest_b','gut_b','rknee_a','rknee_b','rshoulder','lowviolence'):L['rifle','death_'+n]='shared/death_'+n
L['rifle','breathing']='shared/breathing'
# gestos de cada arma agachada
WF=dict(scar20='scar',glock18='glock',usp_silencer='usp',ak47='ak')
def pasta(k):
    if k.startswith('knife'):return ['knife/'+(k[6:] if 'default' in k else k),'knife/_default_knife']
    if k in('smokegrenade','flashbang','hegrenade','incendiarygrenade','decoy','molotov'):return(['grenade/grenade_molotov'] if k=='molotov' else [])+['grenade/_default_grenade']
    if k=='c4':return ['equipment/c4']
    return [f'{t}/{t}_{WF.get(k,k)}' for t in('rifle','pistol')]
def acha(k,padrao,nao='empty|silent|2_|non_add'):
    for d in pasta(k):
        p=R+A+d
        for f in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            n=f[:-10]
            if f.endswith('.vnmclip_c') and re.match(padrao,n) and not re.search(nao,n):return d+'/'+n
ARMAS=sorted(f[:-4] for f in os.listdir(SITE+'/armas'))
for k in ARMAS:
    for n,p in dict(draw='draw_+crouch',reload='reload_+crouch',pull='pullpin_crouch',throw='crouch_throw_far',plant='planting_crouch').items():
        if(f:=acha(k,p)):L['arma:'+k,n+'_crouch']=f
    for n,p in dict(perto='throw_underhand',perto_crouch='crouch_throw_near').items():
        if(f:=acha(k,p)):L['arma:'+k,n]=f
# ---------- grava
D=[];o=0;feito={}
def poe(a):
    global o
    b=np.ascontiguousarray(a).tobytes();n=int(np.size(a));b+=b'\0'*(-len(b)%4);r=[o,n];D.append(b);o+=len(b);return r
def difq(q):
    q=q.copy()
    for f in range(1,len(q)):q[f]*=np.where((q[f]*q[f-1]).sum(1)<0,-1,1)[:,None]
    q=np.round(q*32767).astype('<i2').transpose(1,0,2);return np.diff(q,axis=1,prepend=np.zeros_like(q[:,:1])).astype('<i2')
def difp(p):p=np.round(p*200).clip(-32767,32767).astype('<i2').transpose(1,0,2);return np.diff(p,axis=1,prepend=np.zeros_like(p[:,:1])).astype('<i2')
def ler(f):return f,clip.ler(R+A+f+'.vnmclip_c')
with ThreadPoolExecutor(4) as e:C=dict(e.map(ler,sorted(set(L.values()))))
SOMA=re.compile('flinch|soma_|breathing')
NM,PA,_=clip.esqueleto('/root/arm/raw/animation/skeletons/characters/worldmodel.vnmskel_c');H=dict(conj={},armas={},nomes={n:i for i,n in enumerate(NM)})
for(g,n),f in L.items():
    c=C[f];assert c['ad']==bool(SOMA.match(n)),(n,f,c['ad'])
    if f not in feito:
        q,p,d=c['Q'],c['P'],c['d'];k=slice(None)
        if n.startswith('draw'):k=slice(0,int(round(1.4/(d/(len(q)-1))))+1)
        if n.startswith(('throw','perto')):k=slice(0,int(round(1.5/(d/(len(q)-1))))+1)
        if n=='breathing':k=slice(0,None,5)
        if n.startswith('death') or n.startswith('flinch_molotov'):k=slice(0,None,2)
        dt=d/(len(q)-1);ix=np.arange(len(q))[k];feito[f]=dict(n=len(ix),d=round(float(dt*(ix[-1]-ix[0])),4),q=poe(difq(q[ix])),p=poe(difp(p[ix][:,LIV])))
    (H['armas'].setdefault(g[5:],{}) if g.startswith('arma:') else H['conj'].setdefault(g,{}))[n]=feito[f]
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(D),9);open(OUT,'wb').write(z)
print(len(C),'clipes',len(z)//1000,'KB',{g:len(v) for g,v in H['conj'].items()},{k:sorted(v) for k,v in H['armas'].items() if len(v)<2})
