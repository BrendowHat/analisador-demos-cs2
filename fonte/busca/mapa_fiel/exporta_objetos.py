import sys,subprocess,os,re,vpk,shutil
sys.path.insert(0,'/root/vis');import objetos
C='/root/g3d/cli/Source2Viewer-CLI';U='/mnt/user-data/uploads/csgo/';B='/root/vis/obj/';os.makedirs(B,exist_ok=True);F=set()
os.chdir('/tmp/ob')
for m in sys.argv[1:]:
    R,_=objetos.lista('de_'+m);S=sorted({r['m'] for r in R});v=set(vpk.open(U+f'maps/de_{m}.vpk'));nv=0
    for s in S:
        d=B+('mapa/' if s+'_c' in v else 'pak/')
        if os.path.exists(d+s[:-5]+'.gltf'):continue
        if os.path.exists('exceptions.txt'):os.remove('exceptions.txt')
        r=subprocess.run([C,'-i',U+(f'maps/de_{m}.vpk' if s+'_c' in v else 'pak01_dir.vpk'),'-f',s+'_c','-d','-o',d[:-1],'--gltf_export_format','gltf','--gltf_export_materials','--gltf_export_extras'],capture_output=True,text=True)
        if os.path.exists('exceptions.txt'):F|=set(re.findall(r'pak01_(\d+)\.vpk',open('exceptions.txt').read()))
        F|=set(re.findall(r"Could not find.*?pak01_(\d+)",r.stdout+r.stderr));ok=os.path.exists(d+s[:-5]+'.gltf');nv+=ok
        if not ok:print('sem',s[-60:])
    print(m,len(S),'novos',nv,flush=True)
print('faltam pacotes',sorted(F));os.system('du -sh '+B)
