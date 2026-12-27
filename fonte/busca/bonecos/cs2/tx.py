import re,os,json
from pak import *
T=[p for p in F if p.endswith('.vtex_c')]
W={'ak47':'ak47_default','aug':'aug','awp':'awp_default','bizon':'bizon','cz75a':'cz75a','deagle':'deagle','elite':'beretta','famas':'famas','fiveseven':'fiveseven','g3sg1':'g3sg1_default','galilar':'galilar','glock18':'glock','hkp2000':'p2000','m249':'m249','m4a1_silencer':'m4a1','m4a4':'m4a4','mac10':'mac10','mag7':'mag7','mp5sd':'mp5sd','mp7':'mp7','mp9':'mp9','negev':'negev','nova':'nova','p250':'p250','p90':'p90','revolver':'revolver','sawedoff':'sawedoff','scar20':'scar20_default','sg556':'sg556','ssg08':'ssg08','taser':'taser','tec9':'tec9','ump45':'ump45','usp_silencer':'usp','xm1014':'xm1014','c4':'c4'}
Q={}
for w,pre in W.items():
    d=f'weapons/models/{w}/materials/'
    for k in('color','normal','rough','ao'):
        c=[t for t in T if t.startswith(d) and '/'.join(t.split('/')[:-1])+'/'==d and re.search(r'_'+k+r'_(psd|tga|png)_',t) and not re.search('substrate|numerals|scope',t)]
        # sem repetição, fica o maior
        c.sort(key=lambda t:-F[t][2]);
        if c:Q[f'{w}.{k}']=c
def acha(n,d,r):
    c=[t for t in T if t.startswith(d) and re.search(r,t)];c.sort(key=lambda t:-F[t][2]);assert c,(n,d,r);Q[n]=c
C='characters/models/'
for n,d,r in[('ct_body','ctm_sas/materials/','ctm_sas_body_%s_psd'),('ct_legs','ctm_sas/materials/','ctm_sas_legs_%s_psd'),('ct_head','ctm_sas/materials/','ctm_sas_head_gasmask_%s_psd'),('ct_sleeve','ctm_sas/sleeve/materials/','sleeve_sas_%s_psd'),('ct_glove','shared/arms/glove_hardknuckle/materials/','glove_hardknuckle_%s_'),('t_body','tm_phoenix/materials/','tm_phoenix_(v2_)?body_%s_psd'),('t_legs','tm_phoenix/materials/','tm_phoenix_(v2_)?legs_%s_psd'),('t_head','tm_phoenix/materials/','tm_phoenix_v2_balaclava_%s_psd'),('t_glove','shared/arms/glove_fullfinger/materials/','glove_fullfinger_%s_'),('arm','shared/arms/bare_arms/materials/','bare_arm(_133)?_%s_')]:
    for k in('color','normal','ao','metal'):
        x=k
        if k=='color' and n=='ct_glove':x='black_color'
        if n[0]=='t' and k=='color':x={'t_body':'variante_color','t_legs':'variantb_color','t_head':'varianta_color'}.get(n,k)
        if n=='t_head' and k=='ao':x='varianta_ao'
        try:acha(f'{n}.{k}',C+d,r%x)
        except AssertionError:print('sem',n,k)
if __name__=='__main__':
    for k,v in Q.items():
        if len(v)>1 or not k.split('.')[0] in W:print(k,[(os.path.basename(t)[:-7],F[t][0],F[t][2]//1000) for t in v])
    print('faltas',[w+'.'+k for w in W for k in('color','normal','rough','ao') if f'{w}.{k}' not in Q])
    P=paks([v[0] for v in Q.values()]);print(len(P),sorted(P))
    kn=[t for t in T if re.search('knife|bayonet|karambit',t) and re.search('color|normal|rough|_ao_|metal',t) and 'inventory' not in t and 'panorama' not in t and 'paints/' not in t];print(len(kn));print('\n'.join(f'{t} {F[t][0]} {F[t][2]//1000}' for t in kn[:110]))
KN={'bayonet':'knife_bayonet','bowie':'knife_survival_bowie','butterfly':'knife_butterfly','canis':'knife_canis','cord':'knife_cord','css':'knife_css','default_ct':'knife_ct','default_t':'knife_t','falchion':'knife_falchion_advanced','flip':'knife_flip','gut':'knife_gut','karambit':'knife_karam','kukri':'knife_kukri','m9':'knife_m9_bay','navaja':'knife_gypsy_jack','outdoor':'knife_outdoor','push':'knife_push','skeleton':'knife_skeleton','stiletto':'knife_stiletto','tactical':'knife_tactical','talon':'knife_widowmaker','ursus':'knife_ursus'}
for k,d in KN.items():
    for m in('color','rough','ao','normal'):
        c=[t for t in T if t.startswith(f'materials/models/weapons/v_models/{d}/') and re.search('_'+m+'_',t) and 'substrate' not in t]
        if c:Q[f'knife_{k}.{m}']=c
