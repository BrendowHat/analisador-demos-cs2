import sys,os
from pak import *;from quer import M,S,A
def tira(p,o='/root/arm/raw/'):
    if not tem(p):return False
    q=o+p;os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(le(p));return True
if __name__=='__main__':
    print([p for p in M+S+A if not tira(p)])
