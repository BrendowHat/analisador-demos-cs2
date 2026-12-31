import gzip,base64
R=lambda p:open(p,encoding='utf8').read()
import re,sys;sys.path.insert(0,'/root/v18');import menu
h=menu.poe(R('modelo.html'))
w=R('leitor/demoparser2.js')+'\n'+R('motor.js')+'\n'+R('trab.js');assert '</script' not in w
h=h.replace('@@WORKER@@',w).replace('@@MAPAS@@',R('radares.json')).replace('@@FONTES@@',R('fontes.css')).replace('@@ICONES@@',R('icones2.json')).replace('@@TATICA@@',R('tatica.js')).replace('@@ESTAT@@',R('estat.js')).replace('@@GUIA@@',R('guia.js')+R('liga.js')+R('teclas.js')).replace('@@TELA@@',R('som.js')+R('hud.js')+R('miras.js')+R('janelas.js')+R('tela.js'))
h=re.sub(r'@@CAPA:(\w+)@@',lambda m:'data:image/webp;base64,'+base64.b64encode(open(f'capas/{m[1]}.webp','rb').read()).decode(),h)
# mudou o leitor? suba o ?v= de leitor.bin em tela.js
open('../v18site/leitor.bin','wb').write(gzip.compress(open('leitor/demoparser2_bg.wasm','rb').read(),9,mtime=0))
open('../v18site/index.html','w',encoding='utf8').write(h);print(len(h)/1e6,'MB')
