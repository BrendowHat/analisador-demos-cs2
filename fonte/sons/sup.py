# propriedade física de cada material -> passo do jogo
import re,json;from pak import *;import kv
fs=le('scripts/surfaceproperties_footsteps.txt').decode('utf8','replace')
i=fs.index('t_player') if 't_player' in fs[fs.index('ct_player')+5:] else 0
ct=fs[fs.index('ct_player'):];corte=re.search(r'\n\t(\w+) = ',ct[12:]);print('listas',re.findall(r'\n\t(\w+) = ',fs))
ct=ct[:12+corte.start()] if corte else ct
PASSO={}
for b in re.findall(r'\{([^{}]*)\}',ct):
    n=re.search(r'surfacePropertyName = "([^"]+)"',b);w=re.search(r'walkleft = "([^"]+)"',b)
    if n:PASSO[n[1].lower()]=w and w[1]
V=kv.dados(le('surfaceproperties/surfaceproperties.vsurf_c'));V=V.get('SurfacePropertiesList') or V
BASE={v['surfacePropertyName'].lower():(v.get('base') or v.get('basesurface') or v.get('m_baseSurface') or '').lower() for v in V}
def passo(s):
    s=s.lower();n=0
    while s and n<9:
        if PASSO.get(s):return PASSO[s].split('_',1)[1].split('.')[0]
        s=BASE.get(s,'');n+=1
    return None
if __name__=='__main__':
    print(V[3]);print(len(PASSO),len(BASE));
    from pre import al,VM,tot;import collections
    c=collections.Counter();u=collections.Counter();R={};fora=0
    for n,q in al.items():
        p=VM[n.lower()]
        if not tem(p):fora+=q;continue
        d=kv.dados(le(p));A={a['m_name']:a['m_value'] for a in d['m_stringAttributes']}
        s=next((A[k] for k in('PhysicsSurfaceProperties','PhysicsSurfaceProperties1') if A.get(k)),'default');
        if 'wet' in n.lower() and A.get('PhysicsSurfacePropertiesWet'):s=A['PhysicsSurfacePropertiesWet']
        t=passo(s);R[n]=t;c[(s,t)]+=q
    json.dump(R,open('chaomat.json','w'));print('fora',fora,tot);print(c.most_common(80))
