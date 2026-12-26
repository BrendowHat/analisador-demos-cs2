# traz as texturas da segunda camada (csgo_environment_blend) que o exportador não gravou
import pickle,vpk,subprocess,os,sys
M=sys.argv[1];D0="d2m/maps/de_dust2/worldnodes/" if M=="de_dust2" else f"{M}x/maps/{M}/worldnodes/";U='/mnt/user-data/uploads/csgo/';D=vpk.open(U+'pak01_dir.vpk');S={f.rsplit('/',1)[-1]:f for f in D if f.endswith('vtex_c')};mats,G=pickle.load(open(f'{M}.pk','rb'));fa={};n=0
for k,(i,mt,v) in mats.items():
    if v.get('ShaderName')!='csgo_environment_blend.vfx':continue
    t=v.get('TextureParams',{}).get('g_tColor2')
    if not t:continue
    b=t.rsplit('/',1)[-1].rsplit('.',1)[0]
    if any(os.path.exists(D0+x+'.png') for x in(b,b.lower())):continue
    p=S.get(b+'.vtex_c')
    if not p:print('sem',b);continue
    m=D.get_file_meta(p);a=m['archive_index'];q=U+f'pak01_{a:03d}.vpk'
    if a!=0x7fff and not os.path.exists(q):fa.setdefault(a,set()).add(b);continue
    h=open(q,'rb');h.seek(m['archive_offset']);open('/tmp/c2.vtex_c','wb').write(m['preload']+h.read(m['file_length']));subprocess.run(['/root/g3d/cli/Source2Viewer-CLI','-i','/tmp/c2.vtex_c','-d','-o',D0+b.lower()+'.png'],capture_output=True);n+=os.path.exists(D0+b.lower()+'.png')
print('trouxe',n,'faltam',fa)
