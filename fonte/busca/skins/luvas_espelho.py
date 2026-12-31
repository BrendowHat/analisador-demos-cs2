# conserta a mão direita das luvas já prontas em l/<modelo>.bin: o u dela foi guardado com o sinal trocado (|u|), e o certo é u+1, porque a imagem se repete.
# A mão esquerda, espelhada, diz em cada ilha da textura se é o caso (na Hydra só uma parte é). Rodar de novo não muda nada.
# Exceções, conferidas com fotos do jogo: na 5034 (De especialista) a placa com o TORTUE só da direita já nasce no lugar;
# na 5032 (Faixas) o pano estampado (v>.45) e a etiqueta também, e por isso as letras saem direitas nas duas mãos.
# uso: python3 luvas_espelho.py <pasta busca do site> [--ver]
import gzip,struct,json,sys,glob,os,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
FICA={'5032.bin':.45,'5034.bin':9}
def faz(f,ver):
    x=gzip.open(f).read();t=struct.unpack_from('<I',x)[0];H=json.loads(x[4:4+t]);B=bytearray(x[4+t:]);r=[]
    for q in 'vw':
        h=H[q];n=h['p'][1]//4;P=np.frombuffer(B,'<i2',n*4,h['p'][0]).reshape(n,4)[:,:3]/h['e'];uo=h['uo'];C=np.frombuffer(B,'<u2',n*2,h['uv'][0]).reshape(n,2)/65535*np.array(uo[2:])+np.array(uo[:2]);U=C.copy()
        I=np.frombuffer(B,'<u2',h['i'][1],h['i'][0]);NT=[np.concatenate([I[a:a+c] for m,a,c in z if m=='luva']).reshape(-1,3).astype(int) for z in h['niv']];T=np.concatenate(NT)
        S=np.unique(T);E=S[P[S,0]>0];D=S[P[S,0]<0];L=cKDTree(P[E]*[-1,1,1])
        # ilhas pelo nível de detalhe mais fino: nos simplificados, um triângulo pode ligar duas ilhas
        il=np.full(n,-1)
        for t in NT:
            c=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),False)[1];v=np.unique(t);v=v[il[v]<0];il[v]=c[v]+il.max()+1
        # os vizinhos mais perto do outro lado: em emendas há mais de um, vale o que combina melhor
        d,k=L.query(P[D],min(6,len(E)));w=d<=d[:,:1]+.02;V=C[E[k]]
        er=lambda u:np.where(w,np.hypot(u[:,None]-V[...,0],C[D,1][:,None]-V[...,1]),9).min(1)
        a,b=er(C[D,0]),er(1-C[D,0]);G=[]
        for i in np.unique(il[D]):m=il[D]==i;G.append((m,np.median(a[m]),np.median(b[m])))
        # ilhas que só existem na mão direita (logotipos e letras, que não podem sair espelhados) seguem a maioria
        fa=lambda z:min(z[1:])>.05;M=sum((1 if z[2]<z[1] else -1)*z[0].sum() for z in G if not fa(z))>0;troca=ruim=0
        fi=FICA.get(os.path.basename(f));M=M and fi is None
        for z in G:
            m=z[0];ruim+=m.sum()*fa(z)
            if fi and C[D[m],1].min()>fi:continue
            if M if fa(z) else z[2]<z[1]:U[D[m],0]=1-C[D[m],0];troca+=m.sum()
        r.append(f'{q}: {troca} de {len(D)} pontos trocados, {ruim} sem par, erro {np.median(np.minimum(a,b)):.4f}')
        if troca:
            o=U.min(0);s=np.ptp(U,0)+1e-9;h['uo']=[*map(float,o),*map(float,s)];B[h['uv'][0]:h['uv'][0]+n*4]=np.round((U-o)/s*65535).astype('<u2').tobytes()
    print(os.path.basename(f),*r,sep='  ')
    if not ver:
        j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f,'wb').write(gzip.compress(struct.pack('<I',len(j))+j+bytes(B),9,mtime=0))
for f in sorted(glob.glob(sys.argv[1]+'/skins/l/[0-9]*.bin')):faz(f,'--ver' in sys.argv)
