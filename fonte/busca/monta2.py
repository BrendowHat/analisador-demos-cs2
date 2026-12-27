import json,re,os,shutil,subprocess
R=lambda p:open(p,encoding='utf8').read();O='/root/v18site';G='/root/g3d/m/'
os.makedirs(O+'/busca',exist_ok=True);L={}
for m in 'de_dust2 de_mirage de_ancient de_anubis de_nuke de_overpass de_train de_vertigo de_cache de_inferno'.split():
    j=json.load(open(G+m+'.json'));L[m]={'sp':json.load(open('/root/g3d/spawns.json'))[m],'lug':[l for l in j['lug'] if l[0]],'nasc':[[round(v,1) for v in p] for p in j['nasc'][:4]]}
    if os.path.exists(G+m+'.c3d.gz'):shutil.copy(G+m+'.c3d.gz',f'{O}/busca/{m}.c3d')
shutil.copy('/tmp/wt/wasm32-unknown-unknown/release/sim.wasm',O+'/busca/sim.wasm')
M={k:v for k,v in json.loads(R('radares.json')).items() if k in L};I=json.loads(R('icones2.json'));t=R('tela.js');i=t.index("const N={BombsiteC");nm=t[i:t.index('toLowerCase();',i)+14]
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
import sys;sys.path.insert(0,'/root/v18');import menu
h=menu.poe(R('busca.html'))
for a,b in(('FONTES',R('fontes.css')),('TRAB',J(R('busca_w.js'))),('MAPAS',J(M)),('LUG',J(L)),('ICONES',J({k:I[k] for k in('smokegrenade','flashbang','molotov','incgrenade','hegrenade')})),('NM',nm),('GUIA',R('guia.js')),('LIGA',R('liga.js')),('3D',re.sub(r'\nexport[^\n]*','',open('/root/vis/nm/node_modules/meshoptimizer/meshopt_decoder.mjs').read())+'\n'+R('busca3l.js')+R('busca3v.js')+R('corpos3d.js')+R('busca3d.js')),('BUSCA',R('busca.js').replace("(async()=>{$('mp').innerHTML=",R('som.js')+R('ver3d.js')+R('grupo.js')+"(async()=>{$('mp').innerHTML=",1).replace('// ---------- granadas salvas neste navegador',R('bonecos.js')+'// ---------- granadas salvas neste navegador',1))):assert h.count('@@'+a+'@@')==1;h=h.replace('@@'+a+'@@',b)
open(O+'/lineups.html','w',encoding='utf8').write(h);open(O+'/granada.html','w',encoding='utf8').write('<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><title>Lineups</title><script>location.replace("lineups.html"+location.search+location.hash)</script><p><a href="lineups.html">Abrir Lineups</a></p></html>');print(len(h)/1e6,'MB')
