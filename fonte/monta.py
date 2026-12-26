import gzip,base64
R=lambda p:open(p,encoding='utf8').read()
import sys;sys.path.insert(0,'/root/v18');import menu
h=menu.poe(R('modelo.html'))
w=R('leitor/demoparser2.js')+'\n'+R('motor.js')+'\n'+R('trab.js');assert '</script' not in w
h=h.replace('@@WASM@@',base64.b64encode(gzip.compress(open('leitor/demoparser2_bg.wasm','rb').read(),9)).decode()).replace('@@WORKER@@',w).replace('@@MAPAS@@',R('radares.json')).replace('@@SONS@@',R('sons.json')).replace('@@FONTES@@',R('fontes.css')).replace('@@ICONES@@',R('icones2.json')).replace('@@TATICA@@',R('tatica.js')).replace('@@ESTAT@@',R('estat.js')).replace('@@GUIA@@',R('guia.js')+R('liga.js')).replace('@@TELA@@',R('tela.js'))
open('../v18site/index.html','w',encoding='utf8').write(h);print(len(h)/1e6,'MB')
