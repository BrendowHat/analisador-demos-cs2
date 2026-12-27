from tx import *;import subprocess,sys,glob
from concurrent.futures import ThreadPoolExecutor
C='/tmp/s2v/Source2Viewer-CLI';os.makedirs('png',exist_ok=True)
def f(kv):
    k,p=kv
    if os.path.exists(f'png/{k}.png'):return
    if not tem(p):return k,'sem pak'
    r=f'vt/{k}.vtex_c';os.makedirs('vt',exist_ok=True);open(r,'wb').write(le(p))
    x=subprocess.run([C,'-i',r,'-o',f'png/{k}.png','-d'],capture_output=True,text=True)
    if not os.path.exists(f'png/{k}.png'):return k,(x.stdout+x.stderr)[-300:]
with ThreadPoolExecutor(4) as e:print([r for r in e.map(f,[(k,v[0]) for k,v in Q.items()]) if r])
