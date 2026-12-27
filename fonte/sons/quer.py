import re
from pak import *
M=[p for p in F if p.startswith('weapons/models/') and p.endswith('.vmdl_c') and not re.search(r'broken|_mag\.|healthshot|defuse|eholster|/shared/',p)]
M+=['agents/models/ctm_sas/ctm_sas.vmdl_c','agents/models/tm_phoenix/tm_phoenix.vmdl_c','weapons/models/shared/arms/weapon_arms.vmdl_c']
S=[p for p in F if p.endswith('.vnmskel_c')]
A=[]
for p in F:
    if not p.endswith('.vnmclip_c') or 'silent' in p:continue
    if re.search(r'world/(pistol|knife|rifle)/_default_\w+/(run|walk|crouch)_(n|ne|e|se|s|sw|w|nw)_\w+?\.',p) or re.search(r'world/(pistol|knife|rifle)/_default_\w+/(idle|idle_crouch|inair_stand|inair_crouch_stand|jump_stand|jump_n|turn_left_45|turn_right_45)_(pistol|knife|rifle)\.',p):A.append(p)
    elif re.search(r'world/.*/(idle|shoot|draw|reload)[^/]*$',p) and '/_default_' not in p:A.append(p)
    elif 'world/grenade' in p or 'world/equipment/c4/plant' in p:A.append(p)
    elif 'anims/viewmodel' in p and re.search(r'/(idle|draw|shoot|reload|light_miss1|pullpin|throw_over|plant)[^/]*$',p) and 'chicken' not in p and 'egg' not in p:A.append(p)
if __name__=='__main__':
    print(len(M),len(A))
    for L in(M,S,A):print(len(L),{k:round(v/1e6,2) for k,v in paks(L).most_common()})
