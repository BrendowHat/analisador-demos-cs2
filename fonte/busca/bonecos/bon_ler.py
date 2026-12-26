import sys,os,struct
sys.path.insert(0,'/root')
import importlib.util
s=importlib.util.spec_from_file_location('v','/root/vpk.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
F,b,base=v.ler();U='/mnt/user-data/uploads/csgo/pak01_%03d.vpk'
tem=lambda a:a==0x7fff or os.path.exists(U%a)
def tira(p,out='/tmp/bon/g'):
    a,o,l,pre=F[p]
    if a==0x7fff:x=b[base+o:base+o+l]
    else:
        with open(U%a,'rb') as f:f.seek(o);x=f.read(l)
    q=os.path.join(out,p);os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(pre+x);return q
