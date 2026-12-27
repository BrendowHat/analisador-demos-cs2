import re,json
O={}
for m in 'dust2 mirage ancient anubis nuke overpass train vertigo cache inferno'.split():
    E=open(f'/root/g3d/m/de_{m}.ents').read()
    for x in re.split(r'\n\t*values = ',E)[1:]:
        t=re.search(r'targetname = "[^"]*screenshot_(\d+)"',x)
        if not t:continue
        v=lambda k:[float(q) for q in re.search(r'\n\s*'+k+r' = \[?([^\]\n]*)',x)[1].strip(' "').split(',')]
        f=re.search(r'\n\s*fov = "?([\d.]+)',x)
        O.setdefault('de_'+m,{})[int(t[1])]=dict(p=v('origin'),a=v('angles'),fov=float(f[1]) if f else 90)
json.dump(O,open('/tmp/cams.json','w'))
for m in O:print(m,{k:(v['fov'],v['p'],v['a']) for k,v in sorted(O[m].items())})
