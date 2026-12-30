import sys;sys.path.insert(0,'/root/w/s')
from itens import I
from kv3 import *
import os,collections
P=I['paint_kits']
def alias(m):
    A={};inc=[]
    for pr in doc(m)['m_Points'][0]['m_vecCompositeMaterialAssemblyProcedures']:
        inc+=pr.get('m_vecCompMatIncludes') or []
        for c in pr['m_vecCompositeInputContainers']:A.setdefault(c['m_strAlias'],c)
    return A,inc
def solto(c):
    o={}
    for v in c.get('m_vecLooseVariables') or []:
        t=v['m_nVariableType'].rsplit('_TYPE_')[-1] if 'm_nVariableType' in v else ''
        n=v['m_strName']
        if t.startswith('FLOAT'):
            k='XYZW'[:int(t[5:] or 1)];x=[v.get('m_flValueFloat'+a,0) for a in k]
            o[n]=x if len(x)>1 else x[0]
            if v.get('m_bHasFloatBounds'):o[n+'#']=[[v.get(f'm_flValueFloat{a}_Min',0),v.get(f'm_flValueFloat{a}_Max',0)] for a in k]
        elif t.startswith('COLOR'):o[n]=v.get('m_cValueColor4') or v.get('m_cValueColor')
        elif t=='BOOLEAN':o[n]=v.get('m_bValueBoolean',False)
        elif t.startswith('INTEGER'):o[n]=v.get('m_nValueIntX',0)
        elif 'TEXTURE' in t:o[n]=v.get('m_strTextureRuntimeResourcePath')
        else:o[n]=(t,{a:b for a,b in v.items() if a.startswith('m_') and 'Expos' not in a})
    return o
def bruto(i):
    k=P[i];m=k.get('composite_material_path') or 'weapons/paints/legacy/'+k['name']+'.vcompmat'
    if not os.path.exists(KV+m+'_c.txt'):return None
    A,inc=alias(m)
    if 'm_strSpecificContainerMaterial' not in A['paint']:return None
    pm=A['paint']['m_strSpecificContainerMaterial'];o=vmat(pm);nv='exposed_params' in A
    for a in('exposed_params','econ_instance'):
        if a in A:o.update(solto(A[a]))
    o['_novo']=nv;o['_mat']=pm;o['_ov']=solto(A['override_vars']) if 'override_vars' in A else {}
    o['_wear']=solto(A['grunge_wear']) if 'grunge_wear' in A else {}
    o['_al']=list(A);return o
