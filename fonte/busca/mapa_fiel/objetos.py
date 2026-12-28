# objetos do mapa que não estão na malha fixa (tábuas, portas, vagões, latas): lista com modelo, matriz e tinta
import re,os,numpy as np
CL={'func_brush','func_breakable','func_door','func_door_rotating','prop_dynamic','prop_dynamic_override','prop_physics_multiplayer','prop_physics','prop_physics_override','prop_door_rotating','func_movelinear','func_rotating','func_illusionary','func_wall','func_physbox','func_physbox_multiplayer','func_tracktrain'}
def lista(m):
    E=open(f'/root/g3d/m/{m}.ents').read();R=[];fora={}
    for x in re.split(r'\n\t*values = ',E)[1:]:
        g=lambda k,d='':(lambda q:q[1].strip() if q else d)(re.search(r'(?i)\n\s*'+k+r' = (?:resource_name:|resource:)?"?\[?([^"\]\n]*)',x))
        c=g('classname');mo=g('model')
        if not mo or c not in CL:continue
        nm=(g('targetname')+' '+mo).lower();mot=None
        if re.search('2v2|blocker|retake|wingman|deathmatch|cooperative|coop_|guardian|training|intro',nm):mot='modo'
        elif g('startdisabled').lower() in('true','1') or g('startenabled').lower()=='false' or g('starthidden').lower()=='true':mot='desligado'
        elif g('rendermode') in('kRenderNone','10') or g('renderamt','255') in('0','0.0'):mot='invisível'
        v=lambda k,d:[float(q) for q in (g(k) or d).split(',')[:3]]
        if mot:fora[mot]=fora.get(mot,0)+1;continue
        p,y,r=np.radians(v('angles','0,0,0'));cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
        A=np.array([[cp*cy,sp*sr*cy-cr*sy,sp*cr*cy+sr*sy],[cp*sy,sp*sr*sy+cr*cy,sp*cr*sy-sr*cy],[-sp,sr*cp,cr*cp]])@np.diag(v('scales','1,1,1') if g('scales') else [1,1,1])
        R.append(dict(c=c,m=mo,A=A,o=np.array(v('origin','0,0,0')),cor=np.array(v('rendercolor','255,255,255'))/255.,skin=g('skin'),nome=g('targetname')))
    return R,fora
if __name__=='__main__':
    import collections,vpk
    D=vpk.open('/mnt/user-data/uploads/csgo/pak01_dir.vpk')
    for m in 'mirage dust2 ancient anubis nuke overpass train vertigo cache inferno'.split():
        R,f=lista('de_'+m);v=set(vpk.open(f'/mnt/user-data/uploads/csgo/maps/de_{m}.vpk'));S={r['m'] for r in R};mis=[]
        for s in S:
            q=s+'_c'
            if q in v:continue
            try:a=D.get_file_meta(q)['archive_index']
            except KeyError:mis.append('?'+s[-40:]);continue
            if a!=0x7fff and not os.path.exists(f'/mnt/user-data/uploads/csgo/pak01_{a:03d}.vpk'):mis.append((a,s[-30:]))
        print(m,len(R),dict(collections.Counter(r['c'] for r in R).most_common(5)),f,'modelos',len(S),'faltam',len(mis),mis[:4])
