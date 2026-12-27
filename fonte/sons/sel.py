# escolhe os eventos de som do CS2 que o replay usa: por arma (sacar, recarregar, atirar), por chão e os avulsos
import json,re,collections
from pak import *
w,f,p=[json.load(open(n+'.json')) for n in('weapons','footsteps','player')];E={};[E.update(x) for x in(w,f,p)];L={k.lower():k for k in E if isinstance(E[k],dict)}
cl=json.load(open('clipes.json'))
RI='rifle/rifle_';PI='pistol/pistol_'
AR={'ak47':RI+'ak/{}_ak','m4a4':RI+'m4a4/{}_m4a4','m4a1_silencer':'rifle/_default_rifle/{}_rifle','awp':RI+'awp/{}_awp','usp_silencer':'pistol/_default_pistol/{}_pistol','glock18':PI+'glock18/{}_glock','hkp2000':PI+'hkp2000/{}_hkp','deagle':PI+'deagle/{}_deagle','cz75a':PI+'cz75a/{}_cz75a','elite':PI+'elite/{}_elite','fiveseven':PI+'fiveseven/{}_fiveseven','p250':PI+'p250/{}_p250','revolver':PI+'revolver/{}_revolver','taser':PI+'taser/{}_taser','tec9':PI+'tec9/{}_tec9'}
for a in'aug bizon famas g3sg1 galilar m249 mac10 mag7 mp5sd mp7 mp9 negev nova p90 sawedoff scar20 sg556 ssg08 ump45 xm1014'.split():AR[a]=RI+a+'/{}_'+a
GR={'flashbang':'flashbang','hegrenade':'hegrenade','incendiarygrenade':'incendiary','molotov':'molotov','smokegrenade':'smokegrenade/{}_smoke','decoy':'_default_grenade/{}_grenade'}
G=lambda k:'grenade/'+(GR[k] if '/' in GR[k] and GR[k][0]=='_' else 'grenade_'+(GR[k] if '/' in GR[k] else GR[k]+'/{}_'+GR[k]))
TI={'ak47':'AK47','m4a4':'M4A4','m4a1_silencer':'M4A1.Silenced','usp_silencer':'USP.SilencedShot','glock18':'Glock','mp5sd':'MP5','cz75a':'CZ75A'}
def ev(c):
    k=next((q for q in cl if q.endswith('viewmodel/'+c+'.vnmclip_c')),None)
    if not k:return None
    d,e=cl[k];r=[[round(x['m_flStartTime']['m_flValue']*d,3),L[x['m_name'].lower()],1 if x['m_relevance']=='ClientOnly' else 0] for x in e if x['_class']=='CNmSoundEvent'];ids={x['m_ID'][11:]:round(x['m_flStartTime']['m_flValue']*d,3) for x in e if x.get('m_ID','').startswith('WPN_RELOAD_')}
    o={'d':round(d,3),'e':sorted(r)}
    if 'LOOP' in ids:o['l']=[ids['LOOP'],ids['OUTRO']]
    return o
ARMA={}
for a,c in AR.items():
    o={'saca':ev(c.format('draw'))}
    if a!='taser':o['rec']=ev(c.format('reload'))
    s=ev(c.format('shoot1'))
    if s and s['e']:o['fer']=s['e']
    t='Weapon_'+TI.get(a,a);t=t if '.' in t else t+'.Single';o['tiro']=L[t.lower()]
    for z in('Zoom','ZoomIn'):
        q=f'weapon_{a}.{z}'.lower()
        if q in L:o['zoom']=[L[q],L[f'weapon_{a}.zoomout'.lower()]]
    ARMA[a]=o
for g in GR:ARMA[g]={'saca':ev(G(g).format('draw')),'pino':ev(G(g).format('pullpin')),'joga':ev(G(g).format('throw_overhand'))}
ARMA['c4']={'saca':ev('equipment/c4/draw_c4'),'plant':ev('equipment/c4/plant_c4')};ARMA['knife']={'saca':ev('knife/_default_knife/draw_knife')}
for a,o in ARMA.items():
    for k,v in o.items():assert v,(a,k)
AV='''Weapon_Knife.Slash Weapon_Knife.Hit.Light.Flesh Weapon_Knife.Hit.Heavy.Flesh Flashbang.Explode Flashbang.Bounce SmokeGrenade.Bounce HEGrenade.Bounce IncGrenade.Bounce Molotov.Bounce BaseGrenade.Explode BaseSmokeEffect.Sound Molotov.Smash Molotov.Start IncGrenade.Pop IncGrenade.Start Inferno.Loop Inferno.FadeOut Molotov.Extinguish
C4.PlantSound C4.PlantSound_10sec C4.ExplodeWarning c4.plant c4.explode c4.disarmstart c4.disarmfinish Flashbang.Ring.Long Flashbang.Ring.Medium Flashbang.Ring.Short
Player.Death Player.DamageBody.Onlooker Player.DamageBody.AttackerFeedback Player.DamageBody.Victim Player.DamageBodyArmor.Onlooker Player.DamageBodyArmor.AttackerFeedback Player.DamageBodyArmor.Victim Player.DamageHeadShot.Onlooker Player.DamageHeadShot.AttackerFeedback Player.DamageHeadShot.Victim Player.DamageHeadShotArmor.Onlooker Player.DamageHeadShotArmor.AttackerFeedback Player.DamageHeadShotArmor.Victim
Player.DeathBody.Onlooker Player.DeathBody.AttackerFeedback Player.DeathBody.Victim Player.DeathBodyArmor.Onlooker Player.DeathBodyArmor.AttackerFeedback Player.DeathBodyArmor.Victim Player.DeathHeadShot.Onlooker Player.DeathHeadShot.AttackerFeedback Player.DeathHeadShot.Victim Player.DeathHeadShotArmor.Onlooker Player.DeathHeadShotArmor.AttackerFeedback Player.DeathHeadShotArmor.Victim
Default.WalkJump Gear.CT Gear.T Gear.JumpLand.CT Gear.JumpLand.T'''.split()
def passos(tp):return [L[k] for t in tp for q in('CT','T','Land') for k in[f'{q}_{t}.StepLeft'.lower()] if k in L]
def fecha(N):
    o=[];q=[L[n.lower()] for n in N]
    while q:
        n=q.pop()
        if n in o:continue
        o.append(n);c=E[n].get('soundevent_01');c=[c] if isinstance(c,str) else c or []
        if E[n].get('enable_child_events'):q+=[L[x.lower()] for x in c if x and x.lower() in L]
    return o
def usados(ob):
    r=set()
    def anda(x):
        if isinstance(x,str) and x in E:r.add(x)
        elif isinstance(x,dict):[anda(v) for v in x.values()]
        elif isinstance(x,list):[anda(v) for v in x]
    anda(ob);return r
def arqs(n):
    v=E[n].get('vsnd_files_track_01') or [];return [v] if isinstance(v,str) else v
if __name__=='__main__':
    N=fecha(AV+list(usados(ARMA)));print(len(N));A=[a+'_c' for n in N for a in arqs(n)];fal=[a for a in A if a not in F];print(len(set(A)),'fora do pak',fal[:20])
    print('sem arquivo',[n for n in N if not arqs(n)])
    print({k:round(v/1e6,1) for k,v in paks(set(a for a in A if a in F)).most_common()})
    for n in AV:
        e=E[L[n.lower()]];print(n,e.get('volume'),len(arqs(L[n.lower()])),[c[:2] for c in e.get('distance_volume_mapping_curve') or []],e.get('soundevent_01') if e.get('enable_child_events') else '')
