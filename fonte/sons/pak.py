# leitor simples do pak01 (só o que estiver copiado)
import struct,os,re,collections
U='/mnt/user-data/uploads/csgo/'
def ler():
    b=open(U+'pak01_dir.vpk','rb').read();s,v,t=struct.unpack_from('<III',b);o=28 if v==2 else 12;base=o+t;F={}
    def z():
        nonlocal o
        e=b.index(b'\0',o);r=b[o:e].decode('utf8','replace');o=e+1;return r
    while(e:=z()):
        while(d:=z()):
            while(n:=z()):
                c,p,a,of,l,_=struct.unpack_from('<IHHIIH',b,o);o+=18;F[(d+'/' if d!=' ' else '')+n+'.'+e]=(a,of,l,b[o:o+p]);o+=p
    return F,b,base
F,B,BASE=ler()
arq=lambda a:U+f'pak01_{a:03d}.vpk'
def le(p):
    a,o,l,pre=F[p]
    if a==0x7fff:return pre+B[BASE+o:BASE+o+l]
    if l==0:return pre
    with open(arq(a),'rb') as f:f.seek(o);return pre+f.read(l)
def tem(p):return F[p][0]==0x7fff or F[p][2]==0 or os.path.exists(arq(F[p][0]))
def paks(L):
    c=collections.Counter()
    for p in L:
        if not tem(p):c[F[p][0]]+=F[p][2]
    return c
