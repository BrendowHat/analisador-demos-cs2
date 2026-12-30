# receita de cada pintura, pronta para o navegador
import sys;sys.path.insert(0,'/root/w/s')
from rec import *
import math
lin=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
r4=lambda v:round(float(v),5)
def cor(v):
    v=list(v)[:3]
    if any(isinstance(x,int) and x>1 for x in v) or all(isinstance(x,int) for x in v):v=[x/255 for x in v]
    return [r4(lin(x)) for x in v]
v4=lambda v,n=4:[r4(x) for x in (list(v)+[0]*n)[:n]]
def receita(i):
    o=bruto(i)
    if not o:return None
    k=P[i];N=o['_novo'];g=lambda n,d=None:o.get(n,d);T={};s=g('F_PAINT_STYLE',0);R=dict(s=s)
    lm=k.get('use_legacy_model')=='1' or False
    if lm:R['l']=1
    lig=lambda f,u:bool(g(f)) and (not N or bool(g(u,True)))
    wmin=float(k.get('wear_remap_min',0.06));wmax=float(k.get('wear_remap_max',.8));R['w']=[wmin,wmax]
    if s not in(6,) and g('g_vColor0') is not None:R['c']=[cor(g(f'g_vColor{j}',[.5]*3)) for j in range(4)]
    if g('g_vPaintDurability'):R['d']=[r4(1-x) for x in v4(g('g_vPaintDurability'))]
    if g('g_vPaintMetalness') and any(v4(g('g_vPaintMetalness'))):R['m']=v4(g('g_vPaintMetalness'))
    if g('g_flPaintMetalness'):R['m1']=r4(g('g_flPaintMetalness'))
    if g('g_bUseRoughnessByColor') or (not N and g('F_ROUGHNESS_PER_COLOR')):R['r']=v4(g('g_vPaintRoughness'))
    R['r1']=r4(g('g_flPaintRoughness',.6 if s in(0,) else .2))
    b=g('g_flColorBrightness',1)
    if b!=1:R['b']=r4(b)
    if g('g_flPearlescentScale'):R['p']=r4(g('g_flPearlescentScale'))
    if g('g_fWearSoftness'):R['ws']=r4(g('g_fWearSoftness'))
    if g('g_nColorAdjustmentMode',1)==0:R['ca']=0
    if g('g_bPearlescentOnMetallicOnly'):R['pmo']=1
    pt=lambda t:t and T.__setitem__
    if s not in(0,3) or lig('F_CASE_HARDENING','_'):T['pat']=g('g_tPattern') if not isinstance(g('g_tPattern'),list) else None
    pat='g_tPattern' in o or s in(1,2,4,5,6,7,8)
    if pat:
        R['ps']=r4(g('g_flPatternTexCoordScale',1));R['pr']=[[r4(x) for x in q] for q in g('g_flPatternTexCoordRotation#',[[g('g_flPatternTexCoordRotation',0)]*2])][0]
        of=(list(g('g_vPatternTexCoordOffset',[0,0]))+[0,0])[:2];R['po']=[[r4(x) for x in q] for q in g('g_vPatternTexCoordOffset#',[[of[0]]*2,[of[1]]*2])]
        if g('g_bIgnoreWeaponSizeScale'):R['ig']=1
        h,v=g('g_nPatternTextureHorizontalSampling',0),g('g_nPatternTextureVerticalSampling',0)
        if h or v:R['cl']=[h,v]
    if s in(2,5):R['sb']=v4(g('g_vSprayBlend',[1,1]),2)
    if lig('F_ROUGHNESS_TEXTURE','g_bUseRoughness'):
        T['ro']=g('g_tPaintRoughness')
        if not g('g_bRoughnessUsesPatternUVs',1 if s!=6 else 0):R['ru']=0
    if g('F_METALNESS_TEXTURE') and (not N or g('g_bUseMetalness')):T['me']=g('g_tPaintMetalness');R['mu']=1 if g('g_bMetalnessUsesPatternUVs') else 0
    if lig('F_PEARLESCENCE_MASK','g_bUsePearlescenceMask'):T['pm']=g('g_tPearlescenceMask');R['pu']=1 if g('g_bPearlescenceMaskUsesPatternUVs') else 0
    if (N and g('g_bUseNormalMap')) or (not N and g('F_OVERRIDE_NORMAL')):T['nm']=g('g_tNormal')
    if g('g_bOverrideAmbientOcclusion'):T['ao']=g('g_tFinalAmbientOcclusion')
    if o['_ov'].get('ambient_occlusion'):T['ao']=o['_ov']['ambient_occlusion']
    if N and g('g_bOverrideDefaultMasks'):T['mk']=g('g_tPaintByNumberMasks')
    if o['_ov'].get('g_bOverrideMasks') or o['_ov'].get('g_bOverridemasks'):T['mk']=g('g_tMasks')
    if s==2 and N and g('g_bUsePaintByNumberMasks') :R['am']=1
    if g('F_SPRAYPAINT_HALFTONE') or 'halftone' in o['_mat']:
        R['ht']=[r4(g('g_flHalftoneRotationOffset'+c,d)) for c,d in(('A',0),('B',4),('C',-4))];hl=v4(g('g_vHalftonePatternLevels',[0,.5,1]),3);R['hl']=[r4(-hl[0]),r4(-math.log2(max(1e-4,1-hl[1]))),r4(2-hl[2])];R['hk']=v4(g('g_vHalftoneThresholds',[0,1]),2);R['hc']=[1 if g('g_bHalftoneInCavity',1) else 0,r4(g('g_fHalftoneCavityCutoff',1))]
    if g('F_OVERLAY_TEXTURE') and g('g_bUseOverlay'):
        T['ov']=g('g_tOverlay');mm=g('F_OVERLAY_MASK',0)
        if g('g_bUseOverlayMask') is False or (s==8 and not g('g_bUseOverlayMask')):mm=0
        if mm==8 and g('g_tOverlayMask'):T['om']=g('g_tOverlayMask')
        R['o']=[g('F_OVERLAY_BLEND_MODE',0),mm,*[r4(g('g_fOverlay'+n,d)) for n,d in(('Brightness',1),('Strength',1),('Durability',0),('MaterialStrength',1),('Metalness',0),('Roughness',.6),('PearlescentMask',0))],1 if g('g_bOverlayUsesPatternUVs') else 0]
        R['o'][4]=r4(1-R['o'][4])
        if g('g_bOverlayUsesUniqueUVs'):R['ox']=[r4(g('g_flOverlayTexCoordScale',1)),r4(g('g_flOverlayTexCoordRotation',0)),*v4(g('g_vOverlayTexCoordOffset',[0,0]),2)]
    if g('F_CASE_HARDENING'):T['cr']=g('g_tCaseHardeningColorRamp');R['h']=[r4(g('g_flCaseHardeningGeometricInfluence',1)),r4(g('g_flCaseHardeningPatternInfluence',.5)),r4(g('g_flCaseHardeningRampOffset',0)),*v4(g('g_vCaseHardening',[0,1,0,0]))]
    if g('F_PATINA_AGE') and not g('g_bLegacyPatina'):R['pa']=1
    if g('g_fGlitterIntensity'):R['gl']=[r4(g('g_fGlitterIntensity')),r4(g('g_fGlitterScale',25)),r4(g('g_fGlitterRainbowBalance',.25)),r4(g('g_fGlitterRainbowSpread',1))]
    if g('g_flIridescentStrength'):R['ir']=[r4(g('g_flIridescentStrength')),r4(g('g_flIridescentScale',2)),r4(g('g_flIridescentHueShift',.5))]
    for q,n,d in(('wt','g_tWear','shared/paint_wear_psd'),('gt','g_tGrunge','shared/gun_grunge_psd')):
        t=g(n)
        if isinstance(t,str) and d not in t:T[q]=t
    w=o['_wear']
    if w:
        rg=[w.get('g_flWearTexCoordScale#',[[1.6,1.8]])[0],w.get('g_flWearTexCoordRotation#',[[0,360]])[0],w.get('g_flGrungeTexCoordScale#',[[1.6,1.8]])[0],w.get('g_flGrungeTexCoordRotation#',[[0,360]])[0]]
        if rg!=[[1.6,1.8],[0,360],[1.6,1.8],[0,360]]:R['wr']=[[r4(x) for x in q] for q in rg]
    R['t']={a:b for a,b in T.items() if isinstance(b,str)};return R
if __name__=='__main__':
    A={i:receita(i) for i in P if int(i) not in(0,9001)};A={i:r for i,r in A.items() if r}
    U=collections.Counter((q,t) for r in A.values() for q,t in r['t'].items());print(len(A),len(U),collections.Counter(q for q,_ in U))
    print(sum(1 for r in A.values() if 'pat' in r['t']),'com padrao');print('sem arquivo',[t for q,t in U if not os.path.exists('/root/w/gx/'+t+'_c')][:10])
    c=collections.Counter(k for r in A.values() for k in r);print(c)
    for n in('am_doppler_phase1','cu_ak47_asiimov','hy_webs','aq_case_hardened','aa_fade'):
        for i,k in P.items():
            if k.get('name')==n:print(i,n,A[i])
