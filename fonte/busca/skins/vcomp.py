import sys;sys.path.insert(0,'/root/w/s')
from rec import *
def conds(L):return ' & '.join(('' if c.get('m_bPassWhenTrue',True) else '!')+c.get('m_strMutatorConditionContainerVarName','')+'='+str(c.get('m_strMutatorConditionContainerVarValue'))+('' if 'exposed' in c.get('m_strMutatorConditionContainerName','') else '@'+c.get('m_strMutatorConditionContainerName','')) for c in L or [])
def anda(M,pre=''):
    for m in M:
        t=m['m_nMutatorCommandType'].replace('COMP_MAT_PROPERTY_MUTATOR_','');q=conds(m.get('m_vecConditions'))
        if t=='SET_VALUE':
            v=m['m_nSetValue_Value'];yield f"{pre}{v['m_strName']}={v.get('m_nValueIntX',v.get('m_bValueBoolean',v.get('m_flValueFloatX')))} IF {q}"
        elif t=='COPY_PROPERTY':yield f"{pre}{m.get('m_strCopyProperty_TargetProperty')}<-{m['m_strCopyProperty_InputContainerSrc']}.{m.get('m_strCopyProperty_InputContainerProperty','?')} IF {q}"
        elif t=='COPY_MATCHING_KEYS':yield f"{pre}KEYS {m['m_strCopyMatchingKeys_InputContainerSrc']} IF {q}"
        elif t=='GENERATE_TEXTURE':yield from anda(m['m_vecTexGenInstructions'],pre+m['m_strGenerateTexture_TargetParam']+':')
        elif t=='CONDITIONAL_MUTATORS':yield from anda(m['m_vecConditionalMutators'],pre+'('+q+')')
        else:yield pre+t+' IF '+q
S={}
for i,k in P.items():
    m=k.get('composite_material_path')
    if not m or 'glove' in m or not os.path.exists(KV+m+'_c.txt'):continue
    s=vmat(alias(m)[0]['paint']['m_strSpecificContainerMaterial']).get('F_PAINT_STYLE',0)
    for pr in doc(m)['m_Points'][0]['m_vecCompositeMaterialAssemblyProcedures']:
        for x in anda(pr['m_vecPropertyMutators']):S.setdefault(x.replace('g_tColor:','C:').replace('g_tMetalness:','M:'),set()).add(s)
for x in sorted(S,key=lambda x:x[2:]):print(x,'' if len(S[x])>6 else sorted(S[x]))
