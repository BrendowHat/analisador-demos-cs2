# lê os parâmetros dos materiais compilados: {caminho:{sh,I,F,V,T}}
import re,subprocess
def le(d):
    s=subprocess.run(['/tmp/s2v/Source2Viewer-CLI','-i',d,'--recursive','-b','DATA'],capture_output=True,text=True).stdout;R={}
    for b in re.split(r'\n(?=\[\d+/\d+\] )',s):
        p=re.search(r'm_materialName = "([^"]*)"',b);h=re.match(r'\[\d+/\d+\] (\S.*)\n',b)
        if not p:continue
        x=dict(sh=re.search(r'm_shaderName = "([^"]*)"',b)[1],I={},F={},V={},T={},A={})
        for sec,k in(('m_intParams','I'),('m_floatParams','F'),('m_vectorParams','V'),('m_textureParams','T'),('m_intAttributes','A'),('m_floatAttributes','A'),('m_vectorAttributes','A')):
            m=re.search(r'\n\t'+sec+r' = *\n\t\[(.*?)\n\t\]',b,re.S)
            if not m:continue
            for n,v in re.findall(r'm_name = "([^"]*)"\s*\n\s*m_\w+ = *((?:\n\s*\[[^\]]*\])|[^\n]*)',m[1]):
                v=v.strip()
                if k=='T':v=v.split('"')[1] if '"' in v else v
                elif v[0]=='[':v=[float(q) for q in re.findall(r'-?[\d.]+(?:e-?\d+)?',v)]
                else:v=float(v)
                x[k][n]=v
        R[h[1].split('raw_',1)[1].split('/',1)[1][:-2]]=x
    return R
