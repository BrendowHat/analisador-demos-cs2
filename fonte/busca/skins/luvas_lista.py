# lista das pinturas de luva: textura e números de cada uma -> /root/w/lv/kits.json
import sys;sys.path.insert(0,'/root/w/s')
from kv3 import *
from luvas_shader import conv
import json,os,math,re
from rec import *
exec(open('/root/w/s/vcomp.py').read().split('S={}')[0])
GX='/root/w/gx/'
TPL=vmat('workshop/paintkits/templates/glove_compositor.vmat')
def defs(var):
    D={}
    for l in open('/root/w/sh/'+var):
        q=l.rstrip('\n').split('\t');D[q[1]]=(q[2].split(':')[0],[float(x) for x in q[3].split(',')],[int(x) for x in q[4].split(',')],q[5])
    return D
def main():
    out={};tx=set()
    for i in sorted(P,key=int):
        m=P[i].get('composite_material_path') or ''
        if '/paints_gloves/' in P[i].get('vmt_path',''):m='gloves/paints/'+P[i]['name']+'.vcompmat'
        if not m.startswith('gloves/'):continue
        novo='volatile' in m;b=os.path.basename(m)[:-9]
        if novo:v={**{k:x for k,x in TPL.items() if not k.startswith('F_')},**{k:x for k,x in vmat(re.search(r'"(items/assets/paintkits/[^"]+\.vmat)"',open('/root/w/kv/'+m+'_c.txt').read())[1]).items()}}
        else:v=vmat('gloves/textiles/sporty_jaguar.vmat' if b=='sporty_jaguar' else m.replace('.vcompmat','.vmat'))
        A,_=alias(m);ip=solto(A['instance_params']) if 'instance_params' in A else {}
        for k in ip:
            if k.endswith('#') or k not in ip or k+'#' not in ip:continue
            r=[(a+c)/2 for a,c in ip[k+'#']];v[k]=(r+[0,0,0,0])[:4] if isinstance(ip[k],list) else r[0]
        t={k:x for k,x in v.items() if k.startswith('g_t')}
        tx|=set(t.values());out[i]=dict(n=b,novo=int(novo),v={k:x for k,x in v.items() if not k.startswith(('g_t','_'))},t=t)
    json.dump(out,open('/root/w/lv/kits.json','w'))
    f=[x for x in tx if not os.path.exists(GX+x+'_c')];print(len(out),len(tx),'faltam',f[:8],len(f))
    open('/tmp/lt.tsv','w').write(''.join(f'{GX}{x}_c\t/root/w/lv/t/{x[:-5]}.png\n' for x in sorted(tx) if x not in f and not os.path.exists('/root/w/lv/t/'+x[:-5]+'.png')))
main()
