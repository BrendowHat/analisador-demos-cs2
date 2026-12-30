# soma a busca/sons.bin os sons de bala na parede e de cápsula no chão, sem refazer o resto. physics.json sai do eventos.py com 'physics' na lista
import kv,json,struct,gzip,subprocess,os,io,sys
from pak import *
B='/home/user/analisador-demos-cs2/busca/sons.bin';E=json.load(open('physics.json'))
N='Concrete.BulletImpact SolidMetal.BulletImpact Wood_Solid.BulletImpact Dirt.BulletImpact Tile.BulletImpact Glass.BulletImpact Carpet.BulletImpact Flesh.BulletImpact Bounce.Shell Bounce.ShotgunShell'.split()
b=open(B,'rb').read();v,n=struct.unpack_from('<II',b);H=json.loads(gzip.decompress(b[8:8+n]));ch=b[8+n:8+n+H['gz']];bl=b[8+n+H['gz']:];assert 'Concrete.BulletImpact' not in H['ev']
Q=lambda s:s.replace('.vsnd','').replace('/','_');os.makedirs('wav',exist_ok=True);os.makedirs('mp3',exist_ok=True)
def extrai(a):
    b=le(a+'_c');s,bk=kv.blocos(b)
    if bk.get('DATA'):r,f,c,lo,n,du=struct.unpack_from('<HBBiIf',bk['DATA']);f={0:'PCM16',2:'MP3'}[f]
    else:x=kv.K.read(io.BytesIO(bk['CTRL'])).value['m_vSound'];r,f,c,du=x['m_nRate'],str(x['m_nFormat']),x['m_nChannels'],x['m_flDuration']
    d=b[s:];o='wav/'+Q(a)+('.mp3' if 'MP3' in f else '.wav')
    if 'PCM16' in f:d=struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',36+len(d),b'WAVE',b'fmt ',16,1,c,r,r*c*2,c*2,16,b'data',len(d))+d
    elif 'MP3' not in f:raise Exception(f)
    open(o,'wb').write(d);return o,du
for n in N:
    e=E[n];F_=e.get('vsnd_files_track_01');F_=[F_] if isinstance(F_,str) else F_;o={'v':round(e.get('volume',1),3),'f':[],'c':[[round(x[0]),round(x[1],3)] for x in e['distance_volume_mapping_curve']]}
    for a in F_[:4]:
        w,du=extrai(a);m='mp3/'+Q(a)+'.mp3';t=min(du,1.2);subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-t',str(t),'-ac','1','-ar','32000','-c:a','libmp3lame','-b:a','56k','-map_metadata','-1',m],check=True);x=open(m,'rb').read();o['f'].append(len(H['arq']));H['arq'].append([len(bl),len(x),round(t,3)]);bl+=x
    if e.get('pitch',1)!=1:o['p']=round(e['pitch'],3)
    if e.get('occlusion_intensity'):o['o']=round(e['occlusion_intensity'],3)
    r=[e.get('pitch_random_min',0) or 0,e.get('pitch_random_max',0) or 0]
    if any(r):o['r']=[round(x,3) for x in r]
    H['ev'][n]=o;print(n,o)
h=gzip.compress(json.dumps(H,separators=(',',':')).encode(),9);open(B,'wb').write(struct.pack('<II',v,len(h))+h+ch+bl);print(len(b),os.path.getsize(B))
