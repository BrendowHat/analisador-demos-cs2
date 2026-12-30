# items_game.txt: junta os blocos repetidos
import re
def vdf(t):
    K=re.findall(r'"((?:[^"\\]|\\.)*)"|([{}])|//[^\n]*',t);p=0;r={}
    pil=[r];ch=None
    for s,b in K:
        if b=='{':
            d=pil[-1].setdefault(ch,{}) ;d=d if isinstance(d,dict) else {};pil.append(d);ch=None
        elif b=='}':pil.pop();ch=None
        elif s or (not s and not b):
            if ch is None:
                if s:ch=s
            else:pil[-1][ch]=s;ch=None
    return r
I=vdf(open('/root/w/s/items_game.txt',encoding='utf-8',errors='replace').read())['items_game']
