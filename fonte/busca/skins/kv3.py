# le o texto kv3 que o vt grava
import re
T=re.compile(r'\s+|(?P<s>"(?:[^"\\]|\\.)*")|(?P<n>[-+]?[0-9][-+0-9.eE]*)|(?P<w>[A-Za-z_][\w.]*)|(?P<p>[{}\[\]=,:])')
def le(t):
    i=t.find('=== DATA')
    if i>=0:
        t=t[i:];j=t.find('\n=== ',5);t=t[:j] if j>0 else t
    t=t[t.index('-->')+3:]
    K=[(m.lastgroup,m.group()) for m in T.finditer(t) if m.lastgroup]
    p=0
    def val():
        nonlocal p
        k,v=K[p];p+=1
        if k=='s':return v[1:-1].replace('\\\\','\\')
        if k=='n':
            try:return int(v)
            except:return float(v)
        if k=='w':
            if v in('true','false','null'):return {'true':True,'false':False,'null':None}[v]
            assert K[p][1]==':',(v,K[p-3:p+3]);p+=1;return val()
        if v=='{':
            o={}
            while K[p][1]!='}':
                a=K[p][1].strip('"');p+=1;assert K[p][1]=='=',K[p-4:p+3];p+=1;o[a]=val()
                if K[p][1]==',':p+=1
            p+=1;return o
        if v=='[':
            o=[]
            while K[p][1]!=']':
                o.append(val())
                if K[p][1]==',':p+=1
            p+=1;return o
        raise Exception(K[p-3:p+3])
    return val()
KV='/root/w/kv/'
import functools
@functools.lru_cache(None)
def doc(p):return le(open(KV+p+'_c.txt').read())
def vmat(p):
    d=doc(p);o={}
    for k in('m_intParams','m_floatParams','m_vectorParams','m_textureParams'):
        for e in d.get(k) or []:o[e['m_name']]=e.get('m_nValue',e.get('m_flValue',e.get('m_value',e.get('m_pValue'))))
    o['_shader']=d['m_shaderName'];o['_attr']={e['m_name']:e['m_value'] for e in d.get('m_stringAttributes') or []}
    return o
