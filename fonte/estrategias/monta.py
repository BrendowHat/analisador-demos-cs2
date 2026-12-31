# monta estrategias.html na raiz do site. Rode dentro desta pasta: python3 monta.py
import json,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,'..');import menu
R=lambda p:open(p,encoding='utf8').read();J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
I=json.loads(R('../icones2.json'));h=menu.poe(R('estrategias.html'))
# o desenho do mapa vem de mapas/ na hora; daqui só a escala, a altura do andar de baixo e se há desenho novo (nv)
M={m:{**{k:v[k] for k in('x','y','s','z','nv') if k in v},**({'low':1} if 'low' in v else {})} for m,v in json.loads(R('../radares.json')).items()}
S={m:{'T':v['T'],'C':v['CT']} for m,v in json.loads(R('../busca/mapa_fiel/spawns.json')).items()}
v=I['smokegrenade'];smk=f'<svg class="ig" aria-hidden="true" height="21" viewBox="0 0 {v[0]} 32"><path d="{v[1]}"/></svg>'
for a,b in(('FONTES',R('../fontes.css')),('MAPAS',J(M)),('SPAWN',J(S)),('ICONES',J({k:I[k] for k in('smokegrenade','flashbang','molotov','hegrenade')})),('SMOKE',smk),('QUADRO',R('../teclas.js')+R('quadro.js'))):
    assert h.count(f'@@{a}@@')==1,a;h=h.replace(f'@@{a}@@',b)
open('../../estrategias.html','w',encoding='utf8').write(h);print(len(h)/1e3,'KB')
