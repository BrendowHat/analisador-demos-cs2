import re,json
O={}
for m in 'dust2 mirage ancient anubis nuke overpass train vertigo cache inferno'.split():
    E=open(f'm/de_{m}.ents').read();R={'T':[],'CT':[]}
    for b in re.split(r'\n\t*values = ',E)[1:]:
        c=re.search(r'classname = "(info_player_(?:counter)?terrorist)"',b)
        if not c:continue
        v=lambda k,d=None:(re.search(r'\n\s*'+k+r' = (.*)',b) or [0,d])[1]
        f=lambda k:[float(x) for x in v(k,'[0,0,0]').strip('[] ').split(',')]
        R['CT' if 'counter' in c[1] else 'T'].append((int(float((v('priority','0') or '0').strip('"'))),v('enabled','"1"'),[round(x,2) for x in f('origin')],round(f('angles')[1])))
    print(m,{k:sorted({(x[0],x[1]) for x in v},key=str) for k,v in R.items()},{k:[sum(x[0]==p for x in v) for p in sorted({x[0] for x in v})] for k,v in R.items()})
    O['de_'+m]={k:[[*x[2],x[3]] for x in sorted(v,key=lambda x:x[0]) if x[0]==min(q[0] for q in v) and x[1].strip('"') not in('0','false','False')] for k,v in R.items()}
json.dump(O,open('spawns.json','w'),separators=(',',':'));print({k:(len(v['T']),len(v['CT'])) for k,v in O.items()});print(O['de_dust2']['T'])
