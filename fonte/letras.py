# letras A e B nos desenhos do setpos.gg, no meio da zona vermelha de cada bomb; refaz também as miniaturas embutidas
import re,json,subprocess,io,base64
from PIL import Image
S='/home/claude/setposgg/cs2-minimaps/maps/';O='/root/v18site/mapas/svg/';r=json.load(open('radares.json'))
L={'A':'M-9 11L0 -11L9 11M-5.6 4H5.6','B':'M-7 -11H1.5A5.4 5.4 0 0 1 1.5 0H-7M1.5 0A5.5 5.5 0 0 1 1.5 11H-7V-11'}
for m in 'mirage dust2 anubis inferno ancient nuke cache'.split():
    q=r['de_'+m];al={'A':(q['bombA_x'],q['bombA_y']),'B':(q['bombB_x'],q['bombB_y'])}
    if m=='anubis':al={'A':(.77,.27),'B':(.33,.49)}
    for a,k in((m,'img'),)+(((m+'-lower','low'),) if m=='nuke' else ()):
        s=open(f'{S}{m}/{a}.svg').read();Z=[]
        for d in re.findall(r'<path d="([^"]*)" stroke="#e0555f"',s):
            X=[];Y=[]
            for c,v in re.findall(r'([MLHVAZ])([^MLHVAZ]*)',d):
                n=[float(t) for t in re.findall(r'-?[\d.]+',v)]
                if c in'ML':X+=n[::2];Y+=n[1::2]
                if c=='H':X+=n
                if c=='V':Y+=n
                if c=='A':X.append(n[5]);Y.append(n[6])
            Z.append(((min(X)+max(X))/2,(min(Y)+max(Y))/2))
        g=''
        for x,y in Z:
            l='B' if a=='nuke-lower' else 'A' if a=='nuke' else min('AB',key=lambda l:(al[l][0]*1024-x)**2+(al[l][1]*1024-y)**2);p=f'<path transform="translate({x:.1f} {y:.1f})" d="{L[l]}" fill="none" stroke-linejoin="round" stroke-linecap="round" ';g+=p+'stroke="#14151a" stroke-opacity=".75" stroke-width="8"/>'+p+'stroke="#fff" stroke-width="3.6"/>';print(a,l,round(x),round(y))
        i=s.rindex('</svg>');s=s[:i]+g+s[i:];f=O+'de_'+a.replace('-lower','_lower')+'.svg';open(f,'w').write(s)
        subprocess.run(['rsvg-convert','-w','1024','-h','1024',f,'-o','/tmp/x.png'],check=True);o=io.BytesIO();Image.open('/tmp/x.png').save(o,'WEBP',quality=80,method=6);q[k]='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
json.dump(r,open('radares.json','w'),separators=(',',':'))
