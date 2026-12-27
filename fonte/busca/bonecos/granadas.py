# granadas do CS2: malha e texturas originais (cor com sombra própria, relevo e aspereza) num arquivo só
import re,sys,io,json,gzip,struct,numpy as np;sys.path.insert(0,'/root/g3d')
from bon_pose import *
R='/tmp/bon/out/weapons/models/grenade/';D=[];off=0;H={}
def poe(b):
    global off
    b=b if isinstance(b,bytes) else b.tobytes();n=len(b);b+=b'\0'*(-n%4);o=off;D.append(b);off+=len(b);return[o,n]
def webp(a,q,lado=512):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype('u1'));f=io.BytesIO();im.resize((lado,lado),Image.LANCZOS).save(f,'WEBP',quality=q,method=6);return f.getvalue()
def abre(g,q,s=1024):
    if not q:return None
    p=g.d+g.j['images'][g.j['textures'][q['index']]['source']]['uri'];im=Image.open(p)
    im=im.convert('RGB');return np.asarray(im.resize((s,s),Image.BOX)).astype('f4')/255
COR={'smoke':'/tmp/bon/out/smoke_grenade_t_color_png_a415eeed.png','smokeCT':'/tmp/bon/out/smoke_grenade_ct_color_png_8aa15e8a.png'}
for k,f in(('smoke','smokegrenade/weapon_smokegrenade'),('smokeCT','smokegrenade/weapon_smokegrenade'),('flash','flashbang/weapon_flashbang'),('he','hegrenade/weapon_hegrenade'),('fire','molotov/weapon_molotov'),('inc','incendiary/weapon_incendiarygrenade'),('decoy','decoy/weapon_decoy')):
    g=Glb(R+f+'.glb');H[k]=[]
    for me in g.j['meshes']:
        for p in me['primitives']:
            ma=g.j['materials'][p['material']];nm=ma['name'].split('/')[-1]
            if 'flame' in nm:continue
            a=p['attributes'];v=g.a(a['POSITION'])/.0254;n=g.a(a['NORMAL']);uv=g.a(a['TEXCOORD_0']);I=g.a(p['indices']).ravel()
            # no ar não vai o que fica na mão: pino, argola, alavanca e isqueiro
            nj=[g.j['nodes'][i]['name'] for i in g.j['skins'][0]['joints']];jo=g.a(a['JOINTS_0']).astype(int)[np.arange(len(v)),g.a(a['WEIGHTS_0']).argmax(1)];fora=np.array([bool(re.match('pin|ring|handle|lighter|wheel|lid|cap',x)) for x in nj]);print(k,sorted(set(np.array(nj)[jo])));I=I.reshape(-1,3);I=I[~fora[jo[I]].any(1)].ravel();us,I=np.unique(I,return_inverse=True);I=I.ravel();v,n,uv=v[us],n[us],uv[us]
            pb=ma.get('pbrMetallicRoughness',{});c=abre(g,pb.get('baseColorTexture'));o=abre(g,ma.get('occlusionTexture'));z=abre(g,ma.get('normalTexture'));r=abre(g,pb.get('metallicRoughnessTexture'));fa=np.array(pb.get('baseColorFactor',[1,1,1,1])[:3])
            if k in COR:c=np.asarray(Image.open(COR[k]).convert('RGB').resize((1024,1024),Image.BOX)).astype('f4')/255
            if o is not None:c=c*(.35+.65*o[...,:1])
            c=c*fa;t=np.dstack([z[...,0],z[...,1],r[...,1] if r is not None else np.full(z.shape[:2],.12)])
            H[k].append(dict(n=len(I),p=poe(np.c_[v*1000,np.zeros(len(v))].round().astype('<i2')),no=poe(np.c_[n*127,np.zeros(len(n))].round().astype('i1')),uv=poe(uv.astype('<f4')),i=poe(I.astype('<u2')),c=poe(webp(c,88)),t=poe(webp(t,90)),m=nm))
            print(k,nm,len(v),len(I)//3,'metal' ,r[...,2].mean().round(2) if r is not None else None,'cor',c.mean((0,1)).round(2))
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);x=struct.pack('<I',len(j))+j+b''.join(D);z=gzip.compress(x,9);open('/root/v18site/busca/granadas.bin','wb').write(z);print(len(x),len(z))
