# fios entre postes e paredes: no jogo são cordas simuladas (path_particle_rope), fora da malha do mapa. Saída: busca/cabos.json, uma lista de vãos por mapa:
# [grossura na ponta 1, na ponta 2, comprimento do fio / distância entre as pontas, tinta, x1,y1,z1, x2,y2,z2]. A curva entre as pontas é feita no site (cabos, em busca3v.js)
# uso: python3 cabos.py saida.json mapa=arquivo.txt ...   (arquivo: Source2Viewer-CLI -i default_ents.vents_c -b DATA)
import re,json,sys,numpy as np
J=lambda s:json.loads(re.sub(r',(\s*\])',r'\1',s.strip('"')))
# medido: fios da Inferno em prints do CS2 (slack 1: 1,21) e o suporte de parede da Dust2 onde três fios se apoiam (slack 0,5: 1,05)
def folga(s): # slack do jogo -> comprimento do fio em relação à reta. A queda no meio cresce em proporção ao slack
    return 1+.21*s*s
def vaos(arq):
    S=[]
    for x in re.split(r'\n\t*values = ',open(arq).read())[1:]:
        if 'path_particle_rope' not in x:continue
        x=x.split('attributes =')[0]
        def g(k,d):
            q=re.search(r'\n\s*'+k+r' = """\n(.*?)\n"""',x,re.S) or re.search(r'\n\s*'+k+r' = ([^\n]+)',x);return J(q[1]) if q else d
        N=np.array(g('pathNodes',[]),float).reshape(-1,9)
        if len(N)<2 or not g('start_active',True):continue
        p,y,r=np.radians(g('angles',[0,0,0]));cp,sp,cy,sy,cr,sr=np.cos(p),np.sin(p),np.cos(y),np.sin(y),np.cos(r),np.sin(r)
        A=np.array([[cp*cy,sp*sr*cy-cr*sy,sp*cr*cy+sr*sy],[cp*sy,sp*sr*sy+cr*cy,sp*cr*sy-sr*cy],[-sp,sr*cp,cr*cp]])@np.diag(g('scales',[1,1,1]))
        P=N[:,:3]@A.T+np.array(g('origin',None));n=len(P);en=lambda v,d:list(v)+[d]*(n-len(v))
        R=[g('radius',.5)*v for v in en(g('pathNodeRadiusScales',[]),1.)];pin=en(g('pathNodePinsEnabled',[]),True);pin[0]=pin[-1]=True
        t=np.array(g('color_tint',[255]*3));t='%02x%02x%02x'%tuple(int(v) for v in t);f=folga(g('slack',0));i=0
        for j in range(1,n):
            if not pin[j]:continue
            L=np.linalg.norm(np.diff(P[i:j+1],axis=0),axis=1).sum();D=np.linalg.norm(P[j]-P[i])
            if D>1:S.append([round(R[i],2),round(R[j],2),round(L*f/D,4),t,*P[i].round(1).tolist(),*P[j].round(1).tolist()])
            i=j
    return S
if __name__=='__main__':
    T={}
    for a in sys.argv[2:]:
        m,f=a.split('=',1);v=vaos(f);print(m,len(v))
        if v:T[m]=v
    json.dump(T,open(sys.argv[1],'w'),separators=(',',':'))
