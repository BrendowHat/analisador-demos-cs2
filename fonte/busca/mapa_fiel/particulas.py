# partículas fixas dos mapas (chuva da Train, vapor e goteiras da Overpass...) -> busca/particulas.json e busca/particulas.webp
# lê a receita .vpcf do jogo e guarda, por emissor, os números que o desenho em busca3v.js usa (17 vec4)
# uso: python3 particulas.py <pasta com txt/ das .vpcf decompiladas, tex/ das texturas e e/<mapa>/ das entidades> <pasta busca do site>
import sys,re,glob,json,math,os
from PIL import Image
J,S=sys.argv[1:3]
def parse(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S);T=re.findall(r'"(?:[^"\\]|\\.)*"|\w+:"[^"]*"|[\[\]{}=,]|#\[[^\]]*\]|[^\s\[\]{}=,]+',s);i=0
    def v():
        nonlocal i
        t=T[i];i+=1
        if t in'{[':
            o={} if t=='{' else [];f='}' if t=='{' else ']'
            while T[i]!=f:
                if t=='{':k=T[i].strip('"');i+=2;o[k]=v()
                else:o.append(v())
                if T[i]==',':i+=1
            i+=1;return o
        if t[0]=='"':return t[1:-1]
        if ':"' in t:return t.split(':"',1)[1][:-1]
        if t in('true','false'):return t=='true'
        try:return float(t)
        except ValueError:return t
    return v()
def ents(f):
    for b in re.split(r'====\d+====',open(f,errors='ignore').read()):
        d={}
        for l in b.split('\n'):
            p=l.split(None,1)
            if len(p)==2:d.setdefault(p[0],p[1].strip().replace('resource_name:','').strip('"'))
        if d.get('classname')=='info_particle_system' and d.get('start_active')=='true':yield d
# folha de desenhos: quadros de 128 (o splash tem 1x2 no jogo e entra achatado)
TEX={};Q=[]
def folha(n,fs,mesmo=False):TEX[n]=[len(Q),len(fs)];Q.extend(fs)
g=lambda n,p:f'{J}/tex/{n}/{n}{p}.png'
folha('glow_square_01_edgeblur',[g('glow_square_01_edgeblur','')]);sp='water_explosion_splash_01_only_surface';folha(sp,[g(sp,f'_seq0_{round(i*52/15)}') for i in range(16)])
folha('water_drop',[g('water_drop','')]);folha('blood_spray_4',[g('blood_spray_4',f'_seq0_{i*2}') for i in range(12)]);folha('blood_spray_1',[g('blood_spray_1',f'_seq0_{i*3}') for i in range(8)])
folha('smoke1',[g('smoke1',f'_seq{i}') for i in range(6)]);folha('smokeloop_i_0_sc',[g('smokeloop_i_0_sc',f'_seq0_{i*16}') for i in range(4)]);folha('smokeloop_i_0_sc_hardedge',[g('smokeloop_i_0_sc_hardedge',f'_seq1_{i*16}') for i in range(4)])
folha('paper',[g('paper',f'_seq{i}') for i in range(10)]);folha('fleks3',[g('fleks3',f'_seq{i*8}') for i in range(8)]);folha('water_surface_ring_wobbly_foam',[g('water_surface_ring_wobbly_foam','')])
TEX['vistasmokev1_emods']=TEX['smokeloop_i_0_sc'] # a nuvem desse arquivo é só um recorte de fumaça parecido
def num(x,d=0):
    if x is None:return(d,d)
    if isinstance(x,dict):
        t=x.get('m_nType','')
        if 'RANDOM' in t:return(x.get('m_flRandomMin',0),x.get('m_flRandomMax',1))
        c=x.get('m_Curve',{}).get('m_spline')
        if c:return(c[0]['y'],c[0]['y']) # curva por duração: as durações usadas ficam antes do primeiro ponto
        x=x.get('m_flLiteralValue',d)
    return(x,x)
def vet(x,d=(0,0,0)):
    if x is None:return(tuple(d),)*2
    if isinstance(x,dict):
        if 'm_vRandomMin' in x and 'RANDOM' in x['m_nType']:return tuple(x['m_vRandomMin']),tuple(x['m_vRandomMax'])
        x=x.get('m_LiteralColor') if 'COLOR' in x.get('m_nType','') else x.get('m_vLiteralValue',d)
    return(tuple(x[:3]),)*2
L1=lambda c:[((v if isinstance(v,float) else 255.)/255)**2.2 for v in c[:3]]
soma=lambda a,b:[x+y for x,y in zip(a,b)]
def camadas(f,vis=None):
    d=parse(open(f'{J}/txt/{f}').read());R=[];cr=d.get('m_flConstantRadius',5.);cl=d.get('m_flConstantLifespan',1.);co=L1(d.get('m_ConstantColor',[255.]*3))
    v=dict(taxa=0,vida=(cl,cl),raio=(cr,cr),alfa=(1,1),rot=(0,0),giro=(0,0),rabo=(.1,.1),b0=[0,0,0],b1=[0,0,0],forma=0,v0=[0,0,0],v1=[0,0,0],rad=(0,0),g=[0,0,0],arr=0,e0=1,e1=1,vb=.5,fi=0,fo=0,flip=0,cor=co)
    for o in d.get('m_Emitters',[]):
        k=o['_class']
        if k=='C_OP_ContinuousEmitter':a,b=num(o.get('m_flEmitRate'),100);v['taxa']+=(a+b)/2 if a>=0 else b*b/2/(b-a)
        elif k=='C_OP_NoiseEmitter':a,b=o.get('m_flOutputMin',0),o.get('m_flOutputMax',100);v['taxa']+=b*b/2/(b-a) if a<0 else(a+b)/2
        elif k=='C_OP_InstantaneousEmitter':pass
    for o in d.get('m_Initializers',[]):
        k=o['_class'][7:]
        if k=='InitFloat':
            c={3:'raio',1:'vida',7:'alfa',4:'rot',5:'giro',10:'rabo'}.get(int(o.get('m_nOutputField',3)))
            if c:v[c]=num(o.get('m_InputValue'))
        elif k in('CreateWithinBox','PositionOffset'):
            p,q=('m_vecMin','m_vecMax') if k[0]=='C' else('m_OffsetMin','m_OffsetMax');a,b=vet(o.get(p))[0],vet(o.get(q))[0]
            if v['forma']==0:v['b0']=soma(v['b0'],a);v['b1']=soma(v['b1'],b)
            else:v['desl']=[(x+y)/2 for x,y in zip(a,b)]
        elif k=='CreateWithinSphereTransform':
            v['forma']=1;r=num(o.get('m_fRadiusMax'))[1];bi=vet(o.get('m_vecDistanceBias'),(1,1,1))[0];v['b0']=[r*x for x in bi];v['b1']=[num(o.get('m_fRadiusMin'))[0]/r if r else 0,0,0];v['rad']=(num(o.get('m_fSpeedMin'))[0],num(o.get('m_fSpeedMax'))[1])
            v['v0']=soma(v['v0'],vet(o.get('m_LocalCoordinateSystemSpeedMin'))[0]);v['v1']=soma(v['v1'],vet(o.get('m_LocalCoordinateSystemSpeedMax'))[0])
        elif k=='RingWave':v['forma']=1;r=num(o.get('m_flInitialRadius'))[0];v['b0']=[r,r,0];v['b1']=[1,0,0]
        elif k=='VelocityRandom':v['v0']=soma(v['v0'],vet(o.get('m_LocalCoordinateSystemSpeedMin'))[0]);v['v1']=soma(v['v1'],vet(o.get('m_LocalCoordinateSystemSpeedMax'))[0])
        elif k=='InitialVelocityNoise':v['v0']=soma(v['v0'],vet(o.get('m_vecOutputMin'))[0]);v['v1']=soma(v['v1'],vet(o.get('m_vecOutputMax'))[0])
        elif k=='ScaleVelocity':
            a,b=vet(o.get('m_vecScale'),(1,1,1));m=[(x+y)/2 for x,y in zip(a,b)]
            for c in('v0','v1'):v[c]=[x*y for x,y in zip(v[c],m)]
        elif k in('RandomColor','ColorLitPerParticle'):v['cor']=[(x+y)/2 for x,y in zip(L1(o.get('m_ColorMin',[255.]*3)),L1(o.get('m_ColorMax',[255.]*3)))]
        elif k=='RandomYawFlip':v['flip']=1
    for o in d.get('m_Operators',[]):
        k=o['_class'][5:]
        if k=='BasicMovement':v['g']=vet(o.get('m_Gravity'))[0];v['arr']=num(o.get('m_fDrag'))[0]
        elif k=='InterpolateRadius':v['e0'],v['e1'],v['vb']=num(o.get('m_flStartScale'),1)[0],num(o.get('m_flEndScale'),1)[0],num(o.get('m_flBias'),.5)[0]
        elif k in('FadeIn','FadeOut'):
            p='m_fl'+k+'Time';a=(o.get(p+'Min',.25)+o.get(p+'Max',.25))/2;v['fi' if k=='FadeIn' else 'fo']=a if o.get('m_bProportional',True) else -a # negativo: em segundos
        elif k=='FadeOutSimple':v['fo']=num(o.get('m_flFadeOutTime'),.25)[0]
        elif k=='FadeAndKill':v['fi'],v['fo']=o.get('m_flEndFadeInTime',.5) if o.get('m_flStartAlpha',1)==0 else 0,1-o.get('m_flStartFadeOutTime',.5)
    for r in d.get('m_Renderers',[]):
        if r.get('m_bOnlyRenderInEffectsBloomPass'):continue
        t=[x.get('m_hTexture','').rsplit('/',1)[-1][:-5] for x in r.get('m_vecTexturesInput',[]) if isinstance(x.get('m_hTexture'),str)];ra='Trails' in r['_class'];re_=r.get('m_bRefract');md=r.get('m_nOutputBlendMode','')
        # desvio da imagem de trás (a gota é uma lente): aqui vira um fio claro com a luz do lugar
        tx=TEX.get('glow_square_01_edgeblur' if re_ and t and t[0]=='warp1_normal' else t[0] if t else '')
        if not tx or 'MOD2X' in md:continue
        a=num(r.get('m_flAlphaScale'),1)[0]*(.25 if re_ else 1);cs=L1(vet(r.get('m_vecColorScale'),(255.,)*3)[0]);ob=num(r.get('m_flOverbrightFactor'),1)[0];rs=num(r.get('m_flRadiusScale'),1)[0]
        si,df=num(r.get('m_flSelfIllumAmount'),0)[0],num(r.get('m_flDiffuseAmount'),1)[0]
        if re_:si,df=0,.6
        c=v['cor'];c=[x*y*ob for x,y in zip(c,cs)];n=max(1,math.ceil(v['taxa']*v['vida'][1]));fl='Z_ALIGNED' in r.get('m_nOrientationType','');fit='FIT' in r.get('m_nAnimationType','');dst=d.get('m_flMaxDrawDistance',0)
        n=min(n,int(d.get('m_nMaxParticles',1000)),600)
        R.append([min(v['taxa'],n/v['vida'][1]),n,*v['vida'], *v['b0'],v['forma'], *v['b1'],v['rad'][0], *v['v0'],v['arr'], *v['v1'],v['rad'][1], *v['g'],num(r.get('m_flLengthScale'),1)[0] if ra else 0,
          v['raio'][0]*rs,v['raio'][1]*rs,v['e0'],v['e1'], v['alfa'][0]*a,v['alfa'][1]*a,v['fi'],v['fo'], *c,1 if 'ADD' in md else 0, *v['rot'],(v['giro'][0]+v['giro'][1])/2,v['flip'],
          *tx,1 if fit or t[0].startswith('blood') else 0,.5 if t[0]==sp else 1, si,df,num(r.get('m_flMaxLength'),2000)[0],num(r.get('m_flCenterYOffset'),0)[0], *v['rabo'],v['vb'],dst if 0<dst<6000 else 0, *v.get('desl',[0,0,0]),1 if fl else 0])
    for c in d.get('m_Children',[]):
        c=c['m_ChildRef'][10:]
        if 'water_drip_splash' in c:R.append('respingo')
        elif os.path.exists(f'{J}/txt/{c}') and 'screen_fog' not in c and 'volume_initial' not in c:R+=camadas(c)
    return R
FIXO={'inferno':[('maps/de_overpass/overpass_steam_rising_noise.vpcf',[-1420.079,821.739,-24.408],[0,330,0]),('maps/de_overpass/overpass_steam_rising_noise.vpcf',[-1674.455,764.256,-21.141],[0,330,0])],
 'anubis':[('water_fx/waterfall_anubis.vpcf',[1821,1895.285,-74.755],[0,281,0]),('water_fx/waterfall_anubis.vpcf',[1724.813,1997.512,-77.401],[0,11,0])],
 'mirage':[('maps/de_dust/dust_fog_volume_128_128.vpcf',[-2232,1028,-80],[0,0,0]),('maps/de_dust/dust_devil_paper.vpcf',[-2901.17,912,-88],[0,0,0])]}
CAM={'node_2_62088_14238_160':[-75.32,154.95,-1.21],'node_2_62088_14238_172':[-74.85,144.27,-.16],'node_2_62088_14238_206':[-64,129,-2],'node_2_62088_14238_263':[-52.09,92.86,1.5]} # fim do caminho reto de cada saída de vapor (.vsnap)
E={'v':1,'c':{},'m':{}}
nl=lambda s:[float(x) for x in s.strip('[] ').split(',')]
for m in('train','overpass','inferno','anubis','mirage'):
    L=FIXO.get(m) or [(d['effect_name'][10:],nl(d['origin']),nl(d['angles']),os.path.basename(d.get('snapshot_file','')).split('.')[0]) for d in ents(glob.glob(f'{J}/e/{m}/maps/de_{m}/entities/default_ents.vents')[0])]
    X=E['m']['de_'+m]=[]
    for f,o,a,*c in L:
        n=os.path.basename(f)[:-5]
        if n not in E['c']:
            R=camadas(f)
            if not R:print('sem desenho',n);continue
            E['c'][n]=[[round(q,4) for q in r] if r!='respingo' else r for r in R]
        X.append([n,*[round(q,2) for q in o+a],*(CAM[c[0]] if c and c[0] in CAM else [])])
r=camadas('environment/water_drip_splash_01.vpcf');E['respingo']=[[round(q,4) for q in x] for x in r]
W=Image.new('RGBA',(16*128,((len(Q)+15)//16)*128))
for i,f in enumerate(Q):W.paste(Image.open(f).convert('RGBA').resize((124,124),Image.LANCZOS),(i%16*128+2,i//16*128+2))
W.save(S+'/particulas.webp',quality=86,alpha_quality=90,method=6,exact=True);json.dump(E,open(S+'/particulas.json','w'),separators=(',',':'))
print(len(Q),'desenhos',W.size,os.path.getsize(S+'/particulas.webp'),os.path.getsize(S+'/particulas.json'),{m:len(x) for m,x in E['m'].items()})
for n,R in E['c'].items():print(n,[(r[0],r[1],[round(x,3) for x in r[28:32]],r[40]) if r!='respingo' else r for r in R])
