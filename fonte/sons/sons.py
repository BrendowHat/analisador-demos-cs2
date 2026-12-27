# junta os sons do CS2, os eventos (volume, alcance, instante) e o chão dos mapas em busca/sons.bin
import kv,pickle,struct,json,subprocess,os,sys,gzip,io,re,collections
from concurrent.futures import ThreadPoolExecutor
from sel import *
T,CH=pickle.load(open('chao.pk','rb'));T=[t for t in T];Q=lambda s:s.replace('.vsnd','').replace('/','_')
def info(b):
    s,bl=kv.blocos(b)
    if bl.get('DATA'):r,f,c,lo,n,du=struct.unpack_from('<HBBiIf',bl['DATA']);return s,r,{0:'PCM16',1:'PCM8',2:'MP3',3:'ADPCM'}[f],c,lo,n,du
    v=kv.K.read(io.BytesIO(bl['CTRL'])).value['m_vSound'];return s,v['m_nRate'],str(v['m_nFormat']),v['m_nChannels'],v['m_nLoopStart'],v['m_nSampleCount'],v['m_flDuration']
def extrai(a):
    b=le(a+'_c');s,r,f,c,lo,n,du=info(b);d=b[s:];o='wav/'+Q(a)+('.mp3' if f=='MP3' else '.wav')
    if f=='PCM16':d=struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',36+len(d),b'WAVE',b'fmt ',16,1,c,r,r*c*2,c*2,16,b'data',len(d))+d
    elif f!='MP3':raise Exception(f)
    open(o,'wb').write(d);return o,du,c,lo
N=fecha(AV+list(usados(ARMA))+passos(T));esc={}
for n in N:
    v=[a for a in arqs(n) if tem(a+'_c')];k=(6 if re.search('_(Concrete|SolidMetal|Default|Wood|Sand|Gravel)\\.',n) else 4) if 'StepLeft' in n and not n.startswith('Land') else 3;esc[n]=v[:k]
A=sorted({a for v in esc.values() for a in v});print(len(N),len(A))
tiros={a for o in ARMA.values() if 'tiro' in o for a in esc[o['tiro']]}
def cod(a):
    o,du,c,lo=extrai(a);m='mp3/'+Q(a)+'.mp3';est=a in tiros and c==2
    lim=6 if re.search('explode|smoke|hegren|flash|c4|fire|molotov|inferno',a) else 1.8 if 'distant' in a or a in tiros else 2.5
    if lo>=0:lim=12
    br='64k' if est else '32k' if 'footsteps' in a or re.search('foley|gear|suit',a) else '40k';t=min(du,lim)
    if not os.path.exists(m):subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-t',str(t),'-af',(f'afade=t=out:st={t-.35:.3f}:d=0.35' if du>lim else 'anull'),'-ac','2' if est else '1','-ar','44100' if est else '24000' if br=='32k' else '32000','-c:a','libmp3lame','-b:a',br,'-map_metadata','-1',m],check=True)
    return a,open(m,'rb').read(),t,lo
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e:R=list(e.map(cod,A))
    ix={};bl=b'';arq=[]
    for a,b,t,lo in R:ix[a]=len(arq);arq.append([len(bl),len(b),round(t,3)]);bl+=b
    EV={}
    for n in N:
        e=E[n];o={'v':round(e.get('volume',1),3),'f':[ix[a] for a in esc[n]]}
        if e.get('use_distance_volume_mapping_curve'):o['c']=[[round(x[0]),round(x[1],3)] for x in e['distance_volume_mapping_curve']]
        if e.get('use_distance_unfiltered_stereo_mapping_curve'):o['s']=[[round(x[0]),round(x[1],3)] for x in e.get('distance_unfiltered_stereo_mapping_curve') or []]
        for k,q in(('pitch','p'),('delay','a'),('occlusion_intensity','o')):
            if e.get(k) not in(None,0,0.0) and not(q=='p' and e[k]==1):o[q]=round(e[k],3)
        z=e.get('position_offset');
        if z and z[2]:o['z']=z[2]
        r=[e.get('pitch_random_min',0) or 0,e.get('pitch_random_max',0) or 0]
        if any(r):o['r']=[round(x,3) for x in r]
        if e.get('enable_child_events'):
            f=e.get('soundevent_01');f=[f] if isinstance(f,str) else f or [];f=[L[x.lower()] for x in f if x and x.lower() in L]
            if f:o['h']=f
        EV[n]=o
    chb=b'';ch={}
    for m,(h,b) in CH.items():ch[m]=[*h,len(chb)];chb+=b
    cg=gzip.compress(chb,9);ar=re.search(r'const ARMK=\{(.*?)\}',open('/home/user/analisador-demos-cs2/fonte/busca/corpos3d.js',encoding='utf8').read(),re.S)[1];NOME=dict(re.findall(r"(\w+):'(\w+)'",ar));print({v for v in NOME.values()}-set(ARMA))
    H=json.dumps({'nome':NOME,'ev':EV,'arma':ARMA,'arq':arq,'chao':T,'mapas':ch,'gz':len(cg)},separators=(',',':')).encode();H=gzip.compress(H,9)
    O=struct.pack('<II',1,len(H))+H+cg+bl;open('/home/user/analisador-demos-cs2/busca/sons.bin','wb').write(O);print('sons.bin',len(O)/1e6,'cab',len(H),'chao',len(cg),'mp3',len(bl)/1e6);print('laço',[a for a,_,_,lo in R if lo>=0])
    g=collections.Counter()
    for a,b,_,_ in R:g['/'.join(a.split('/')[1:3])]+=len(b)
    print(g.most_common(25))
