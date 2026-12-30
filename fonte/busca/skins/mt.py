# lista de texturas por material de arma (com composite_inputs) e conversao para png
import sys;sys.path.insert(0,'/root/w/s')
from kv3 import *;from pak import *
import glob,os
G='/root/w/gx/';PN='/root/w/png/'
ms={}
for f in glob.glob(KV+'weapons/models/**/weapon_*.vmdl_c.txt',recursive=True):
    k=f.split('/')[-2]
    if f.endswith('_mag.vmdl_c.txt'):continue
    ms[k]=[(int(a)//3,b) for a,b in re.findall(r'm_nIndexCount = (\d+).*?m_material = resource:"([^"]+\.vmat)"',open(f).read(),re.S)]
def mat(b):
    try:v=vmat(b)
    except Exception:return None
    ci=v['_attr'].get('composite_inputs')
    return v,(vmat(ci) if ci and os.path.exists(KV+ci+'_c.txt') else None)
def png(t):return PN+t[:-5]+'.png'
