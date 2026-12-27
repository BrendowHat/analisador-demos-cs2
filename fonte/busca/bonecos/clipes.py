# clipes de animação do CS2 -> poses por quadro (posição + quaternion por osso)
import sys,re,os,subprocess,json,numpy as np
sys.path.insert(0,'/root/g3d');A0=sys.argv;sys.argv=['x']
import bon_ler as B
R='animation/anims/world/rifle/_default_rifle/';S='animation/anims/world/shared/'
D8=['n','ne','e','se','s','sw','w','nw']
L=[R+f'run_{d}_rifle' for d in D8]+[R+f'walk_{d}_rifle' for d in D8]+[R+f'crouch_{d}_rifle' for d in D8]+[R+n+'_rifle' for n in('idle','idle_crouch','inair_stand','inair_n','inair_e','inair_s','inair_w','inair_crouch_stand','jump_stand','jump_n','turn_left_45','turn_right_45')]+[S+n for n in('flashed','flashed_crouch','death_chest_a','death_gut_a','flinch_molotov','jump_additive_land_rifle','jump_additive_start_rifle')]
T={k.split('/',99)[-1]:k for k in B.F}
os.makedirs('raw',exist_ok=True);cli='/root/g3d/cli/Source2Viewer-CLI'
for n in L:
    p=n+'.vnmclip_c';
    if p not in B.F:print('falta',p);continue
    q=B.tira(p,'/root/anim/raw');print(n.rsplit('/',1)[1],os.path.getsize(q),end='; ')
