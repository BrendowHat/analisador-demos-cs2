# decompila os materiais do mapa -> /root/ref/vm/<caminho>.json
import sys,subprocess,shutil
sys.path.insert(0,'/root/ref')
from base import *
def cand(m,n):
    P=VM[n]
    if len(P)>1 and m!='de_anubis':P=[p for p in P if 'anubis/' not in p] or P
    if m=='de_anubis' and len(P)>1:P=[p for p in P if p.startswith('de_anubis/')] or P
    return P
if __name__=='__main__':
    m=sys.argv[1];I='/root/ref/raw_'+m;os.makedirs(I,exist_ok=True);n=0
    for t in mats(m):
        for p in cand(m,t['n']):
            q=I+'/'+p
            if not pak.tem(p):print('falta',p);continue
            os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(pak.le(p));n+=1
    print(n);print(subprocess.run(['/tmp/s2v/Source2Viewer-CLI','-i',I,'-o','/root/ref/vm','-d','--recursive'],capture_output=True,text=True).stdout[-600:])
