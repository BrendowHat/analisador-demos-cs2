# junta quadro.html e quadro.js em busca/quadro.js, que o lineups.html baixa quando o mapa 2D abre, e acerta o ?v= em busca.js e lineups.html. Rode: python3 fonte/estrategias/monta.py
import hashlib,json,os,re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=lambda p:open(p,encoding='utf8').read()
def G(p,t):open(p,'w',encoding='utf8').write(t)
v=json.loads(R('../icones2.json'))['smokegrenade'];h=R('quadro.html');assert h.count('@@SMOKE@@')==1
h=h.replace('@@SMOKE@@',f'<svg class="ig" aria-hidden="true" height="21" viewBox="0 0 {v[0]} 32"><path d="{v[1]}"/></svg>')
st,h=h.split('<!-- no mapa -->');mp,sd=h.split('<!-- painel -->');J=lambda t:json.dumps(t.strip(),ensure_ascii=False)
s=f"'use strict';window.QUADRO=(QB,QS)=>{{const ST={J(st)};QB.attachShadow({{mode:'open'}}).innerHTML=ST+{J(mp)};QS.attachShadow({{mode:'open'}}).innerHTML=ST+{J(sd)};\n"+R('quadro.js')+'};\n'
G('../../busca/quadro.js',s);n=hashlib.sha256(s.encode()).hexdigest()[:8]
for p in('../busca/busca.js','../../lineups.html'):
    t,k=re.subn(r"busca/quadro\.js\?v=\w+",'busca/quadro.js?v='+n,R(p));assert k==1,(p,k);G(p,t)
# os links da primeira versão, que era uma página separada, continuam valendo
G('../../estrategias.html','<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><title>Estratégias</title><script>{const q=new URLSearchParams(location.search);location.replace("lineups.html?"+q+location.hash.replace(/^#e=/,"#q="))}</script><p><a href="lineups.html">Abrir Estratégias</a></p></html>\n')
print(len(s)/1e3,'KB',n)
