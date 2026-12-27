from pak import *;import kv,json
for n in('weapons','footsteps','player'):
    b=le(f'soundevents/game_sounds_{n}.vsndevts_c');print(n,len(b),kv.blocos(b)[1].keys())
    d=kv.dados(b);json.dump(d,open(n+'.json','w'),default=str,indent=1);print(len(d),list(d)[:12])
