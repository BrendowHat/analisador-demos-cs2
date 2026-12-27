# material -> tipo de passo do CS2, e a grade de cada mapa compactada
import json,re,struct,gzip,collections
T=['Concrete','Tile','Wood','SolidMetal','MetalGrate','MetalVent','Carpet','Dirt','Grass','Sand','Gravel','Mud','Glass','Rubber','ChainLink','Cardboard','WetConcrete','MetalVehicle','Wade','Plastic_Box']
NAO=r'leaves|leaf|foliage|vine|branch|acacia|palm|cypress|hedge|sumac|barberry|(?<!in)fern|banyan|juniper|yucca|bush|wire|caustic|skybox|background|countryside|overlay|decal|scuff|beech|dogwood|trees|cable|rope|cloth_line|bougain'
R=[('Wade','river_water|water_0'),('ChainLink','chain_?link|fence_metal'),('MetalGrate','grate|scaffold|mesh_floor|catwalk'),('MetalVent','vent|duct|hvac'),('Carpet','carpet|\brug|_rug|rug_|cloth|tarp|fabric|awning'),('Cardboard','cardboard|box_paper'),('Glass','glass|window'),('MetalVehicle','car_|truck|vehicle|van_|trike|forklift'),
('Rubber','rubber|tire|mat_'),('Wood','wood|plywood|pallet|plank|crate(?!.*metal)|spool|log_|bark|trunk|timber|cabinet|door(?!.*metal)|shelf|table|bench|osb|haybal'),('SolidMetal','metal|steel|iron|girder|ibeam|train_|railcar|container|machinery|pipe|corrugat|diamondplate|crane|barrel|silo|copper|locker|web_joist|rail|gutter|generator|transformer|ac0|plate|construction|dumpster|propane|cargo'),
('Mud','mud|moss.*wet'),('Gravel','gravel|ballast|rubble|debris'),('Grass','^(?!.*(asphalt|concrete|gravel|plaster|metal|sidewalk|panel)).*grass|moss|mulch'),('Sand','sand(?!stone)|beach|dune'),('Dirt','(?<!stonefloor07_)(?<!herringbone-)dirt(?!y|_ov)|soil|clay|woodchip|groundrough|ground0|trail'),
('Tile','tile|marble|mosaic|ceramic|vinyl|linoleum|epoxy|polished'),('Plastic_Box','plastic|foam')]
def tipo(n):
    n=n.lower()
    if re.search(NAO,n):return None
    if re.search('concrete.*dirt|asphalt|pave|sidewalk|curb',n):t='Concrete'
    else:t=next((k for k,r in R if re.search(r,n)),'Concrete')
    return 'WetConcrete' if t=='Concrete' and 'wet' in n else t
if __name__=='__main__':
    D=json.load(open('chao_bruto.json'));H=open('/home/user/analisador-demos-cs2/lineups.html',encoding='utf8').read();i=H.index('"lug":');k=H.rfind('{"de_',0,i);LUG=json.JSONDecoder().raw_decode(H[k:])[0]
    X=json.load(open('chaomat.json'));cl=lambda n:None if re.search(NAO,n.lower()) else X[n] or 'Default' if n in X else tipo(n)
    c=collections.Counter(cl(n) for d in D.values() for q,v in d['cel'] for z,mt in v for n in[d['mat'][mt]]);T=[k for k,_ in c.most_common() if k];S={};A=collections.defaultdict(collections.Counter)
    for m,d in D.items():
        L=[l[1:7] for l in LUG['de_'+m]['lug']]+[[*n[:3],*n[:3]] for n in LUG['de_'+m]['nasc']];lo=[min(b[a] for b in L)-96 for a in(0,1,2)];hi=[max(b[a+3] for b in L)+96 for a in(0,1,2)];tp=[cl(n) for n in d['mat']];G={}
        for q,v in d['cel']:
            x,y=map(int,q.split(','))
            if not(lo[0]<x*32+16<hi[0] and lo[1]<y*32+16<hi[1]):continue
            g={}
            for z,mt in v:
                if tp[mt] and lo[2]<z<hi[2]:g[round(z/8)]=T.index(tp[mt])
            z=[a for a in sorted(g,reverse=True)];f=[]
            # superfície a menos de 40 unidades por baixo de outra do mesmo tipo não muda nada
            for a in z:
                if not f or f[-1][1]!=g[a] or f[-1][0]-a>24:f.append((a,g[a]))
            if f:G[y,x]=f
            for a,t in f:A[m][T[t]]+=1
        x0=min(x for _,x in G);y0=min(y for y,_ in G);w=max(x for _,x in G)-x0+1;h=max(y for y,_ in G)-y0+1;n=bytearray();zs=[];ts=bytearray()
        for yy in range(h):
            for xx in range(w):
                g=G.get((yy+y0,xx+x0),[])[:255];n.append(len(g))
                for a,t in g:zs.append(a);ts.append(t)
        b=bytes(n)+bytes(ts)+struct.pack('<%dh'%len(zs),*zs);S['de_'+m]=([x0,y0,w,h,len(zs)],b);print(m,w,h,len(zs),len(gzip.compress(b)),A[m].most_common(8))
    import pickle;pickle.dump((T,S),open('chao.pk','wb'));print(T)
