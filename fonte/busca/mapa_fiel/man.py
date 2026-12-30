# manchas das paredes (.man), passo 2: texturas, máscaras, parâmetros e o arquivo final (depois do man_uv2.py). uso: python3 man.py saida.man. Rodado para a Inferno em 30/12/2026
# pasta de trabalho (fixa nos caminhos abaixo): /root/inf com wn/ (worldnodes do mapa em gltf, pelo Source2Viewer-CLI), vm/ (vmat descompilados),
# V.npy e I.npy (pontos e índices do .vis publicado), mats.py (cabeçalho do .vis e lista dos vmat). Os paks do jogo com as texturas de altura e de sujeira ficam em /mnt/user-data/uploads/csgo
# gera busca/<mapa>.man: manchas (textura de sujeira do material), borda do reboco e máscara de tinta por ponto
import sys,re,glob,io,os,gzip,struct,json,collections,numpy as np,meshoptimizer as mo
from PIL import Image
sys.path[:0]=['/root/inf','/home/user/analisador-demos-cs2/fonte/busca/mapa_fiel'];import mats,vt
SAI=sys.argv[1];H=mats.H;MT=H['mat'];U2=np.load('/root/inf/man/U2.npy')
src=open('/home/user/analisador-demos-cs2/fonte/busca/mapa_fiel/ajuste.py').read();exec(src[src.index('LW='):src.index("D=vpk.open")].replace(';LW=','\nLW='))
fs=collections.defaultdict(list)
for f in glob.glob('/root/inf/vm/**/*.vmat',recursive=True):fs[f.rsplit('/',1)[1][:-5]].append(f)
raw=lambda f:open(f).read()
def textura(f,k): # nome da textura compilada
  m=re.search(r'"%s"\s+"([^"]*)"'%k,raw(f))
  if not m:return None
  s=m[1]
  if s[0]=='[':return [float(x) for x in s.strip('[]').split()]
  return re.sub(r'_[A-Za-z]+\d?\.png$','.vtex',s)
lin=lambda v:[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in v]
V=np.load('/root/inf/V.npy',mmap_mode='r');mv=np.asarray(V['m'])&511;us=np.bincount(mv,minlength=512)
MK={};MI=[];OV={};OI=[];falta=collections.Counter();R=[None]*len(MT)
def masc(t):
  if t in MK:return MK[t]
  x=vt.ler(t,512)
  if x is None:
    n=t.rsplit('/',1)[-1]+'_c';p=vt.S.get(n);falta[(vt.D.get_file_meta(p)['archive_index'] if p else None,n[:50])]+=1;MK[t]=None;return None
  g=x[...,1];g=np.asarray(Image.fromarray(g).resize((512,512),Image.LANCZOS)) if g.shape!=(512,512) else g
  if g.std()<4:MK[t]=(-1,float(g.mean()/255));return MK[t]
  MI.append(g);MK[t]=(len(MI)-1,float(g.mean()/255));return MK[t]
for i,t in enumerate(MT):
  if t.get('e') or not fs[t['n']] or not us[i]:continue
  f=fs[t['n']][0];k=dict(re.findall(r'^\t"([^"]+)"\t+"([^"]*)"$',raw(f),re.M))
  if 'csgo_environment' not in k.get('shader',''):continue
  bl='blend' in k['shader'];F=lambda a,d=1.:float(k.get(a,d));vec=lambda a,d:[float(x) for x in k[a].strip('[]').split()] if a in k else d
  c=np.asarray(V['t'][mv==i][:,:3]);tint=(c.min(1)<250).mean()>.01
  r={'k':[],'a':[],'b':[]};util=False
  for L in(('1','2') if bl else ('1',)):
    h=textura(f,'TextureHeight'+L);C,B=F('g_fTintMaskContrast'+L),F('g_fTintMaskBrightness'+L)
    q=(-1,h[1]) if isinstance(h,list) else masc(h) if h else (-1,1.)
    if q is None:
      if k.get('F_SHARED_COLOR_OVERLAY')!='1':r=None;break
      q=(-1,.5)
    o=(np.array(t['c'] if L=='1' else t.get('d') or t['c'])/255.)**2.2
    kk=csb(F('g_fTextureColorContrast'+L),F('g_fTextureColorSaturation'+L),F('g_fTextureColorBrightness'+L),o)
    cor=kk if k.get('g_nColorCorrectionMode'+L)=='1' else np.eye(4);tin=kk@tinta(vec('g_vTextureColorTint'+L,[1,1,1])[:3]) if bl or 'F_MATERIAL_REFERENCE' in k else np.eye(4)
    va=q[0]>=0 and C*B!=0;a,b=(C*B,(.5-.5*C)*B) if va else (0,float(np.clip((C*(q[1]-.5)+.5)*B,0,1)))
    m3=lambda A:[round(float(x),4) for x in A[:,:3].T.reshape(-1)]
    r['k'].append([q[0] if va else -1,round(a,4),round(b,4)]);r['a'].append(m3(cor));r['b'].append(m3(tin))
    util|=va and ((tint and k.get('g_bModelTint'+L)!='0') or abs(cor-tin).max()>.02)
  if r is None:continue
  if k.get('F_SHARED_COLOR_OVERLAY')=='1':
    n=textura(f,'TextureSharedColorOverlay')
    if n not in OV:OV[n]=len(OI);OI.append(vt.ler(n,1024))
    md,tm=int(k.get('g_nColorOverlayMode',0)),int(k.get('g_nColorOverlayTintMask',0))
    r['o']=[OV[n],F('g_flOverlayBrightnessContrast'),F('g_flOverlayDarknessContrast'),(md in(0,1))*1+(md in(0,2))*2+(tm in(0,1))*4+(tm in(0,2))*8];util=True
  if k.get('F_BLEND_EFFECTS_2')=='1' and k.get('F_USE_NEW_BLENDING')!='1':
    bt=vec('g_vBorderTint2',[1,1,1])[:3]
    if min(bt)<.995:
      s,o=F('g_flBorderSpread2',.1),F('g_flBorderOffset2',0);r['t']=[round(x,4) for x in lin(bt)]+[k.get('g_bBorderTintMask2','0')=='1' and 1 or 0];r['s']=[round(s+o,4),round(s-o,4),F('g_flBorderSoftness2',.1),vec('g_vBorderLayerAmount2',[1,0])[0]];util=True
  if util:R[i]=r;print(t['n'],r['k'],r.get('o'),r.get('t'),r.get('s'),'tinta' if tint else '')
print('faltam',falta)
# só ficam as máscaras usadas
ud=sorted({q[0] for r in R if r for q in r['k'] if q[0]>=0});nv={a:j for j,a in enumerate(ud)}
for r in R:
  if r:
    for q in r['k']:q[0]=nv.get(q[0],-1)
P=[]
def web(x,q):b=io.BytesIO();Image.fromarray(x).save(b,'WEBP',quality=q,method=6);return b.getvalue()
for j in range(0,len(ud),2):
  p=np.full((512,1024),128,'u1');p[:,:512]=MI[ud[j]]
  if j+1<len(ud):p[:,512:]=MI[ud[j+1]]
  P.append(web(p,82))
O=[web(x[...,:3],88) for x in OI]
# segunda coordenada de textura, só dos pontos que a usam: faixas de pontos seguidos. Onde duas paredes dividem o ponto mas não a mancha, o ponto é repetido (x) e o triângulo refeito (t: antes e depois)
X=np.load('/root/inf/man/ex.npz');ov=[i for i,r in enumerate(R) if r and 'o' in r];s=np.flatnonzero(np.isin(mv,ov));q=np.clip(np.round(np.r_[U2[s],X['u']]*2048),-32767,32767).astype('<i2')
cu=np.flatnonzero(np.diff(s)!=1)+1;ini=np.r_[0,cu];fx=[[int(s[a]),int(b-a)] for a,b in zip(ini,np.r_[cu,len(s)])]+[[H['nv'],len(X['v'])]]
ev=lambda a,z:bytes(mo.encode_vertex_buffer(np.ascontiguousarray(a).view('u1').reshape(len(a),z),len(a),z))
T_=X['t'][np.argsort(X['t'][:,0],kind='stable')].astype('<u4');z3=[ev(q,4),ev(V[X['v']],24),ev(T_,24)];print('partes',[len(x) for x in z3],len(T_))
E=gzip.compress(b''.join(z3),9,mtime=0)
print('mascaras',len(ud),'faixas',len(fx),'fora',float((np.abs(U2[s])>15.9).any(1).mean()))
b=[E,*O,*P];h=json.dumps(dict(v=1,nv=H['nv'],nu=len(q),nx=len(X['v']),nt=len(T_),ez=[len(x) for x in z3],fx=fx,no=len(O),nk=len(P),mat=R,tam=[len(x) for x in b]),separators=(',',':')).encode();h+=b' '*(-len(h)%4)
open(SAI,'wb').write(b'VIS1'+struct.pack('<I',len(h))+h+b''.join(b));print([len(x) for x in b],len(h),os.path.getsize(SAI))
