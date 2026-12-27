# texturas dos efeitos do CS2 -> busca/efeitos.bin : folhas de 2048 (quadros de 128, uma fila por sequência, 16 quadros) já com o degradê de cor do jogo, mais os vetores de movimento
import json,struct,io,gzip,numpy as np
from PIL import Image
S=json.load(open('folhas.json'));lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);gam=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def qd(n,s,f):
    import os
    f0=f'png/{n}_seq{s}_{f}.png'
    if not os.path.exists(f0):
        u=S[n]['seq'][s][f];im=Image.open(f'png/{n}.png') if os.path.exists(f'png/{n}.png') else None
        if im is None:return np.dstack([np.full((64,64),.5 if '_mv' in n else 0,'f4')]*4)
        w,h=im.size;return np.asarray(im.crop([round(u[0]*w),round(u[1]*h),round(u[2]*w),round(u[3]*h)]).convert('RGBA'),'f4')/255
    return np.asarray(Image.open(f0).convert('RGBA'),'f4')/255
def rampa(g):
    p=[a for a,_ in g];c=lin(np.array([x for _,x in g])/255.);return lambda l:np.stack([np.interp(l,p,c[:,k]) for k in range(3)],-1)
MO=[(0,(0,0,0)),(.0646,(128,10,10)),(.1705,(167,55,46)),(.2584,(210,92,29)),(.8398,(210,146,97)),(.9457,(255,235,201)),(.9535,(255,241,218)),(1,(255,255,255))]
BO=[(.0361,(0,0,0)),(.4,(21,21,199)),(.5,(108,10,128)),(.64,(167,55,46)),(.7,(210,92,29)),(.8,(210,146,97)),(.93,(255,235,201)),(.95,(255,241,218)),(1,(255,255,255))]
IN=[(0,(0,0,0)),(.4,(32,203,183)),(.75,(222,199,109)),(1,(255,255,189))];IC=[(0,(0,0,0)),(.33,(128,10,10)),(.51,(167,55,46)),(.67,(210,92,29)),(.84,(210,146,97)),(.95,(255,235,201)),(.97,(255,255,255)),(1,(255,250,240))]
IO=[(0,(0,0,0)),(.4,(0,255,255)),(.75,(222,199,109)),(1,(255,255,189))]
L601=np.array([.299,.587,.114])
def comp(a,g=None,mix=.5,rep=False,lumA=False):
    c=lin(a[...,:3]);al=a[...,3]
    if lumA:al=(c@L601)
    if g is not None:
        r=rampa(g)(np.clip(gam(c*al[...,None])@L601 if not lumA else gam(c)@L601,0,1));c=c*(1-mix)+(r if rep else c*r)*mix if not rep else r
    return c,al
def cel(c,al,z=128):
    # cor linear vezes cobertura, guardada em raiz; a cobertura vai no alfa
    p=np.dstack([c*al[...,None],al]).astype('f4');h=p.shape[0];im=np.dstack([np.asarray(Image.fromarray(p[...,k]).resize((z,z),Image.BOX if h>=2*z else Image.LANCZOS)) for k in range(4)]);im=np.clip(im,0,None)
    im[...,:3]=np.sqrt(np.clip(im[...,:3],0,1));return np.round(np.clip(im,0,1)*255).astype('u1')
FL=[];NM={}
def fila(nome,tex,seqs,f,mv=None,mm=0,laco=False):
    for i,s in enumerate(seqs):
        n=len(S[tex]['seq'][s]);ix=[int(round(k*n/16)) if laco else int(round(k*(n-1)/15)) for k in range(16)];w0=S[tex]['w']*(S[tex]['seq'][s][0][2]-S[tex]['seq'][s][0][0])
        NM.setdefault(nome,[len(FL),0])[1]+=1;FL.append((tex,s,ix,f,mv,abs(mm)/w0*(n-1)/15 if mv else 0))
fila('ma','fire_small_sim_a',[0,1,2,3],lambda a:comp(a,MO),'fire_small_sim_a_mv',64)
fila('mb','fire_small_sim_b',[0,1,2,3],lambda a:comp(a,MO),'fire_small_sim_b_mv',16)
fila('mo','fire_small_sim_b_desat',[0,1,2],lambda a:comp(a,BO,1,True),'fire_small_sim_b_mv',16)
fila('ch','fire_onsurface',[0,1],lambda a:comp(a),None,0,True)
fila('ga','fire_gas_batch_a_v2',[0,2,5],lambda a:comp(a),'fire_gas_batch_a_mv_v2',22)
def v02(g,mix,rep=False):return lambda a:comp(a,g,mix,rep,True)
fila('ia','fire_small_sim_a_v02',[0,1,2,3,4],v02(IN,.5),'fire_small_sim_a_v02_mv',48)
fila('ic','fire_small_sim_a_v02',[5,6],v02(IC,.5),'fire_small_sim_a_v02_mv',48)
fila('io','fire_small_sim_a_v02',[1,3],v02(IO,1,True),'fire_small_sim_a_v02_mv',48)
fa=lambda a:(np.repeat(a[...,:1]*0+1,3,-1),a[...,0])
fila('fa','sparks_burst',[0,1,3],fa,'sparks_burst_mv',140)
fila('gb','fire_gas_batch_b_top_v2',[0,2,5],lambda a:comp(a),'fire_gas_batch_b_top_mv_v2',32)
FG=[(0,(28,27,27)),(.28,(50,39,33)),(.54,(81,74,63)),(.58,(116,42,42)),(.68,(238,119,52)),(.78,(229,105,38)),(.83,(249,135,69)),(.9,(243,185,154)),(1,(255,255,255))]
fila('fl','explosion_fireball_01',[0],lambda a:comp(a,FG,1),None)
print(len(FL),NM);B=[];H=dict(f={},p=[],mv=[],mm=[round(x[5],5) for x in FL],n=NM)
def guarda(im,q,exato=False):
    o=io.BytesIO();im.save(o,'WEBP',quality=q,method=6,alpha_quality=92,exact=exato);B.append(o.getvalue());return len(B)-1
for p in range((len(FL)+15)//16):
    A=np.zeros((2048,2048,4),'u1');V=np.full((2048,1024),128,'u1')
    for r,(tex,s,ix,f,mv,_) in enumerate(FL[p*16:p*16+16]):
        for k,i in enumerate(ix):
            A[r*128:r*128+128,k*128:k*128+128]=cel(*f(qd(tex,s,i)))
            if mv:
                m=qd(mv,s,min(i,len(S[mv]['seq'][s])-1));m=np.dstack([np.asarray(Image.fromarray(m[...,c]).resize((64,64),Image.BOX)) for c in(1,3)]);V[r*64:r*64+64,k*64:k*64+64]=np.round(m[...,0]*255);V[1024+r*64:1024+r*64+64,k*64:k*64+64]=np.round(m[...,1]*255)
    H['p'].append(guarda(Image.fromarray(A),84,True));H['mv'].append(guarda(Image.fromarray(V),80));Image.fromarray(A[...,:3]).save(f'/tmp/at{p}.png')
# explosão da HE: claridade da fumaça, brasa, chama e cobertura em quatro folhas cinza. 'he' em quadros de 256 (4 sequências), 'ra' (jatos) em 128x256
def cinza(tex,s,i,c):
    a=qd(tex,s,i);return a[...,c]
for nome,t,z,sq in(('he','explosion_fireball_01',(256,256),[0,1,2,4]),('ra','explosion_blast_01',(128,256),[0,1,2,3])):
    P=[np.zeros((2048,2048) if nome=='he' else (1024,2048),'u1') for _ in range(4)];c8=2048//z[0]
    for j,s in enumerate(sq):
        for k in range(16):
            i=k*2+1 if k<15 else 31;n=j*16+k;y,x=(n//c8)*256,(n%c8)*z[0]
            for q,(sf,ch,ii) in enumerate((('_smoke',0,i),('_heat',0,k),('_flame',0,k),('_smoke',3,i))):
                im=np.asarray(Image.fromarray(cinza(t+sf,s,ii,ch)).resize(z,Image.BOX));P[q][y:y+256,x:x+z[0]]=np.round(np.clip(im,0,1)*255)
    H[nome]=[guarda(Image.fromarray(q),82) for q in P];Image.fromarray(P[0]).save(f'/tmp/{nome}.png')
w=Image.open('png/smoke_wisp_breakup_01_tile.png').convert('RGBA');print('wisp',np.asarray(w).reshape(-1,4).mean(0),np.asarray(w).reshape(-1,4).std(0));H['wi']=guarda(w.getchannel('A').resize((512,512),Image.BOX),75)
fl=Image.open('png/particle_flare_001.png').convert('RGBA');H['fr']=guarda(Image.fromarray(np.asarray(fl)[...,3]).resize((256,256),Image.BOX),85);print('flare',np.asarray(fl).reshape(-1,4).mean(0))
o=0;H['t']=[]
for b in B:H['t'].append([o,len(b)]);o+=len(b)
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open('/root/v18site/busca/efeitos.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(B));print('MB',(len(j)+o)/1e6,[len(b)//1024 for b in B])
