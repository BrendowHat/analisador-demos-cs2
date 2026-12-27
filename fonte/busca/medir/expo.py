import json,numpy as np,io,contextlib
src=open('/root/gr/giro4.py').read();src=src[:src.index("print('=====')")]
g={}
s3=open('/root/gr/giro3.py').read();i=s3.index("# taxa no corpo");j=s3.index("print('ângulos")
with contextlib.redirect_stdout(io.StringIO()):
    exec(s3[:i],g);exec(s3[i:j],g);exec(src,g)
md=g['md'];w=[[round(float(md[i][1]),1),round(float(md[i][2]),1)] for i in range(0,130,4)]
E=np.median(g['E'],0);u,_,v=np.linalg.svd(E);E=u@v
json.dump(dict(w=w,E=E.round(5).ravel().tolist()),open('/root/gr/giro.json','w'));print(len(w),w[-6:],E.round(3))
