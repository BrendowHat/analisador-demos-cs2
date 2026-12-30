# leva a conta das luvas do jogo (glsl do shader csgo_customglove) para o WebGL2, só para gerar as imagens aqui
import re
W='/root/w/sh/'
def conv(f):
    t=open(W+f).read();b=t[t.index('#version'):]
    st=re.search(r'struct \w+\s*\{(.*?)\n\};\s*',b,re.S)
    structs=re.findall(r'struct (\w+)\s*\{(.*?)\n\};',b,re.S)
    g=re.search(r'uniform (\w+) _Globals_;',b).group(1);corpo=dict(structs)[g]
    U=[x.strip() for x in corpo.split(';') if x.strip()]
    U=[re.sub(r'layout\([^)]*\)\s*','',x) for x in U]
    tx=re.findall(r'uniform texture2D (\w+);',b)
    cst='\n'.join(re.findall(r'^const .*?;$',b,re.M))
    m=b[b.index('void main()'):]
    m=m.replace('_Globals_.','')
    m=m.replace('textureGrad(sampler2D(','TG(').replace('textureSize(g_tTintId, 0)','textureSize(g_tTintId, 0)')
    m=re.sub(r'texture\(sampler2D\((\w+), g_s\w+\), ',r'TX(\1, ',m);m=re.sub(r'TG\((\w+), g_s\w+\), ',r'TG(\1, ',m)
    m=m.replace('dFdxFine','dFdx').replace('dFdyFine','dFdy');m=re.sub(r'SPIRV_CROSS_\w+','',m)
    # matriz de números inteiros não existe aqui: vira lista
    for n,a,c in re.findall(r'int (_\d+)\[(\d+)\]\[(\d+)\];',m):
        m=m.replace(f'int {n}[{a}][{c}];',f'int {n}[{int(a)*int(c)}];');m=re.sub(re.escape(n)+r'\[(\w+)\]\[(\w+)\]',lambda q:f'{n}[({q[1]})*{c}+({q[2]})]',m)
    cst+=''.join('\n'+x for x in re.findall(r'^(?:vec\d|float|int|bool|uint) _\d+;$',b[:b.index('void main()')],re.M))
    return U,tx,cst,m
if __name__=='__main__':
    for f in('gl000.glsl','gl101.glsl'):
        U,tx,c,m=conv(f);print(f,len(U),U[:4],len(tx),c[-200:]);print(sorted(set(re.findall(r'\b(texture\w*|TX|TG|\w*[Mm]atrix\w*|bitfield\w+|uint\w*|row_major)\(?',m))))
        print([x for x in U if not re.match(r'(float|vec\d|int|mat4|bool) \w+$',x)])
