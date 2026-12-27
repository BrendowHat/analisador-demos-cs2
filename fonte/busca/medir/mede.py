import pandas as pd,numpy as np,pickle
from demoparser2 import DemoParser
D='/mnt/user-data/uploads/Documentos/Demos CS2/natus-vincere-vs-furia-';O={}
for m,f in(('dust2','m1-dust2'),('ancient','m2-ancient'),('cache','m4-cache')):
    p=DemoParser(D+f+'.dem');o={}
    for e in('hegrenade_detonate','flashbang_detonate','smokegrenade_detonate','smokegrenade_expired','inferno_startburn','inferno_expire','decoy_started','decoy_detonate','grenade_thrown'):
        d=p.parse_event(e);o[e]=d if isinstance(d,pd.DataFrame) else None
    o['hurt']=p.parse_event('player_hurt',player=['X','Y','Z','armor_value','duck_amount','team_num'])
    g=p.parse_grenades();g=g[g.grenade_type.str.contains('Projectile')&g.x.notna()];o['voo']=g.copy();del g;O[m]=o;del p
pickle.dump(O,open('/root/gr/o.pk','wb'))
