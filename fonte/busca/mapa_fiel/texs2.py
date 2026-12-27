# refaz <mapa>.tex e a lista de materiais do .vis/.lev sem mexer na malha: objeto opaco não perde cor por causa da transparência, e as texturas que faltavam entram
import sys,io,json,struct,gzip,pickle,os,re,subprocess,numpy as np
from PIL import Image
from falta3 import D as PK,le,cores,C,cab
from concurrent.futures import ThreadPoolExecutor
ORIG='/home/claude/analisador-demos-cs2/busca';M=sys.argv[1];B='/root/v18site/busca/';D='d2m/maps/de_dust2/worldnodes/' if M=='de_dust2' else f'{M}x/maps/{M}/worldnodes/'
J=json.load(open(D+'n0.gltf'));mats=pickle.load(open(M+'.pk','rb'))[0];_b=gzip.decompress(open(f'{ORIG}/{M}.vis','rb').read());H=json.loads(_b[8:8+struct.unpack('<I',_b[4:8])[0]]);MT=H['mat'];nomes={im['uri'].rsplit('.',1)[0].lower():im['uri'] for im in J.get('images',[])}
arq=lambda t:(lambda b:nomes.get(b) or (b+'.png' if os.path.exists(D+b+'.png') else None))(t.rsplit('.',1)[0].lower()) if t else None
def cor(mt):
    t=mt.get('pbrMetallicRoughness',{}).get('baseColorTexture');return J['images'][J['textures'][t['index']]['source']]['uri'] if t else None
def baixa(v):
    s=v.rsplit('/',1)[-1][:-5];o='/tmp/tx2/';os.makedirs(o,exist_ok=True);p=o+s+'.png'
    if not os.path.exists(p):
        open(o+s+'.vtex_c','wb').write(le(v+'_c'));subprocess.run([C,'-i',o+s+'.vtex_c','-d','-o',o],capture_output=True)
    return p if os.path.exists(p) else None
Tx={};L={512:[],256:[]};med={};nota=[]
def poe(k,im,s,op):
    if k in Tx:return Tx[k]
    im=im.convert('RGB' if op else 'RGBA')
    f=Image.BOX if min(im.size)>=s else Image.BICUBIC
    if op:a=np.array(im.resize((s,s),f));w=1.
    else:
        # cor e transparência reduzidas separadas: a cor de baixo do transparente não some
        r=np.array(im.convert('RGB').resize((s,s),f));al=np.array(im.getchannel('A').resize((s,s),f));p=np.array(im.resize((s,s),f));m=al[...,None]/255.;r=np.where(m>.03,p[...,:3],r);a=np.dstack([r,al]).astype('u1');w=m
    lin=(a[...,:3]/255.)**2.2;c=((lin*w).sum((0,1))/(w.sum() if not op else s*s) if op or w.sum()>1 else lin.mean((0,1)))**(1/2.2)*255
    L[s].append((a,op));Tx[k]=(s,len(L[s])-1);med[k]=[int(x) for x in np.broadcast_to(c,3)];return Tx[k]
for (nm,(i,mt,v)),t in zip(mats.items(),MT):
    op=t['al']==0
    for q in 'abm':
        r=t[q]
        if r is None:continue
        tp=v.get('TextureParams',{});ip=v.get('IntParams',{});u=cor(mt) if q=='a' else (arq(tp.get('g_tLayer2Color')) if ip.get('F_LAYERS') else arq(tp.get('g_tColor2','').rsplit('/',1)[-1] or None)) if q=='b' else arq(tp.get('g_tBlendModulation'))
        assert u and os.path.exists(D+u),(nm,q,u)
        o=op or q!='a';k=(u,o,r[0]);t[q]=list(poe(k,Image.open(D+u),r[0],o))
        if q=='a':t['c']=med[k] if max(med[k])>2 or max(t['c'])<=2 else t['c']
        if q=='b':t['d']=med[k]
    if t['a'] is None and 'black' not in t['n']:
        c,tx=cores(nm);k=[x for q,x in c.items() if re.search('Color|Albedo',q) and 'default' not in x and not re.search('Mask|Tint|Dust',q)]
        ag='g_tFoam' in c or 'g_tDebris' in c;vi='g_tGlassTintColor' in c
        if k and not ag and not vi:
            p=baixa(k[0])
            if p:im=Image.open(p);z=512 if im.size[0]>=1024 else 256;q=(p,op,z);t['a']=list(poe(q,im,z,op));t['c']=med[q];continue
            nota.append('falhou '+nm)
        elif ag or vi:
            if ag:
                pc=lambda n:[float(x) for x in re.search(n+r'"\s*m_value = \[([^\]]+)\]',tx)[1].split(',')[:3]];rgba=[*[a*b*.62*255 for a,b in zip(pc('g_vWaterFogColor'),pc('g_vWaterDecayColor'))],205]
            else:rgba=[178,196,200,46] if t['al'] else [150,165,170,255]
            q=('cor',tuple(int(x) for x in rgba));t['a']=list(poe(q,Image.new('RGBA',(256,256),q[1]),256,False));t['c']=list(q[1][:3]);nota.append(('água ' if ag else 'vidro ')+t['n']+str(q[1]))
        else:nota.append('nada '+nm)
def web(x):
    a,op=x;o=io.BytesIO();Image.fromarray(a).save(o,'WEBP',quality=82,alpha_quality=80,method=4,exact=True);return o.getvalue()
with ThreadPoolExecutor(2) as ex:S=[list(ex.map(web,L[z])) for z in(512,256)]
def grava(h,b):
    h['tam']=[len(x) for x in b];j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);return struct.pack('<II',0x31534956,len(j))+j+b''.join(b)
open(B+M+'.tex','wb').write(grava(dict(m=M,n512=len(S[0]),n256=len(S[1])),S[0]+S[1]))
def troca(p):
    b=gzip.decompress(open(p,'rb').read());n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);r=b[8+n:]
    if p.endswith('.vis'):h['mat']=MT
    else:
        por={x['n']:x for x in MT};assert len(h['mat'])==len(MT) or all(x['n'] in por for x in h['mat']),p;h['mat']=MT if len(h['mat'])==len(MT) else [por[x['n']] for x in h['mat']]
    j=json.dumps(h,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(p,'wb').write(gzip.compress(b[:4]+struct.pack('<I',len(j))+j+r,9,mtime=0))
troca(B+M+'.vis');troca(B+M+'.lev');print(M,len(S[0]),len(S[1]),round(os.path.getsize(B+M+'.tex')/1e6,1),'MB',nota,flush=True)
