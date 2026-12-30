# mats.py da pasta de trabalho do man.py
import sys,struct,json,gzip,collections
sys.path.insert(0,'/mnt/project-files/demos-3d/conversao');import pak
b=gzip.decompress(open('/home/user/brendowhat/analisador-demos-cs2-mapas/de_inferno.vis','rb').read());n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n])
VM=collections.defaultdict(list)
for f in pak.F:
  if f.endswith('.vmat_c'):VM[f.rsplit('/',1)[-1][:-7]].append(f)
L=[p for t in H['mat'] for p in VM[t['n']]]
if __name__=='__main__':
  print(len(L),pak.paks(L).most_common(40),[t['n'] for t in H['mat'] if not VM[t['n']]][:10])
  print([ (f,pak.F[f][0],pak.F[f][2]) for f in pak.F if 'overlay/inferno_wall' in f or 'wall_overlay' in f])
