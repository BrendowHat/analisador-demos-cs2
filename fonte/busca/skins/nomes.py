# nome, raridade, desgaste possível e foto de cada skin e luva, para o menu "Meu personagem" -> busca/skins/nomes.json
# uso: python3 -I nomes.py <skins.json do ByMykel/CSGO-API, public/api/en> <pasta busca do site>
import json,os,sys
S=json.load(open(sys.argv[1]));B=sys.argv[2]+'/';BASE='https://community.akamai.steamstatic.com/economy/image/'
P=json.load(open(B+'skins/lista.json'))['k'];L={f[1:].split('_')[0] for f in os.listdir(B+'skins/l') if f[0]=='p'}
K=dict(glock='glock18',m4a1='m4a4',bayonet='knife_bayonet',knife_m9_bayonet='knife_m9',knife_survival_bowie='knife_bowie',knife_gypsy_jackknife='knife_navaja',knife_widowmaker='knife_talon')
A={};R=[];V={}
for x in S:
    p=x.get('paint_index');w=x['weapon'];luva=str(p) in L
    if p is None and w['id'].startswith('sfui_wpnhud_knife'):V[w['weapon_id']]=x['image'][len(BASE):]
    if not p or not luva and p not in P:continue
    k='l'+str(w['weapon_id']) if luva else K.get(w['id'][7:],w['id'][7:])
    assert os.path.exists(f'{B}skins/l/{k[1:]}.bin' if luva else f'{B}skins/w/{k}.n.bin'),k
    n=x['pattern']['name']+(' · '+x['phase'] if x.get('phase') else '');c=x['rarity']['color']
    if c not in R:R.append(c)
    assert x['image'].startswith(BASE)
    A.setdefault(k,[]).append([int(p),n,R.index(c),x['min_float'],x['max_float'],x['image'][len(BASE):]])
# faca sem pintura
I={x['weapon']['weapon_id']:K.get(x['weapon']['id'][7:],x['weapon']['id'][7:]) for x in S if x['weapon']['id'].startswith('weapon_')}
O={}
for k,l in sorted(A.items()):
    # seis acabamentos de faca existem duas vezes com o mesmo nome: fica o que sai das caixas, o de número menor
    l=list({s[1]:s for s in sorted(l,key=lambda s:-s[0])}.values())
    assert len({s[0] for s in l})==len(l),k
    f=os.path.commonprefix([s[5] for s in l]);O[k]={'f':f,'s':[s[:5]+[s[5][len(f):]] for s in sorted(l,key=lambda s:s[1].lower())]}
json.dump(dict(b=BASE,r=R,v={I[i]:u for i,u in V.items()},k=O),open(B+'skins/nomes.json','w'),ensure_ascii=False,separators=(',',':'));print(len(O),sum(len(v['s']) for v in O.values()),os.path.getsize(B+'skins/nomes.json'),R)
