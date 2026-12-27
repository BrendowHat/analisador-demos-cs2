from quer import *;import kv,json,os
B=[p for p in F if p.endswith('.vnmclip_c') and 'viewmodel' in p and re.search(r'/(draw|reload|pullpin|throw|plant|shoot)[^/]*$',p) and tem(p)]
o={}
for p in B:
    try:d=kv.dados(le(p))
    except Exception as e:print('X',p,repr(e)[:90]);continue
    n=p.split('/')[-1][:-10]
    ev=d.get('m_events') or [];o[p]=[d['m_flDuration'] if 'm_flDuration' in d else None,ev]
json.dump(o,open('clipes.json','w'),default=str,indent=0)
print(len(B),len(o))
for p in o:
    if re.search('/(reload|draw|shoot1|plant)_(ak47|awp|nova|c4)',p):print(p,json.dumps(o[p],default=str)[:2500])
