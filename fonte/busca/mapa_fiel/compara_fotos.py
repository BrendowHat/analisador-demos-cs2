import asyncio,sys,base64,json,cv2,numpy as np,time
from playwright.async_api import async_playwright as P
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
C=json.load(open('/tmp/cams.json'));tag=sys.argv[2];W,H=640,360
async def m():
  async with P() as p:
    for mp in sys.argv[1].split(','):
      b=await p.chromium.launch(args=A);g=await b.new_page(viewport=dict(width=900,height=600));g.set_default_timeout(200000);await g.add_init_script("localStorage.semajuda='1'");g.on('pageerror',lambda e:print('ERR',e))
      g.on('console',lambda c:print(c.text[:300]) if c.type=='error' else None)
      await g.goto(f'http://localhost:8270/lineups.html?mapa={mp}');await g.wait_for_selector('#carga',state='hidden');await g.click('#v3');await g.wait_for_function('G3.fiel()&&G3.fiel().texturas')
      R=[]
      for k,c in sorted(C[mp].items(),key=lambda q:int(q[0])):
        r=cv2.imread(f'/root/ref/jogo/{mp}'+(f'_{k}' if int(k) else '')+'.jpg')
        if r is None:continue
        a=await g.evaluate("""([c,W,H])=>G3.foto({p:c.p,yaw:c.a[1],pit:c.a[0],fov:73.74},{linhas:[]},W,H).toDataURL('image/jpeg',.95)""",[c,W,H])
        i=cv2.imdecode(np.frombuffer(base64.b64decode(a.split(',')[1]),np.uint8),1);r=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)
        d=lambda q:tuple(cv2.cvtColor(q,cv2.COLOR_BGR2RGB).mean((0,1)).round().astype(int).tolist());bl=lambda q:cv2.GaussianBlur(q,(0,0),8).astype(int)
        print(mp,k,'jogo',d(r),'site',d(i),'dif',abs(bl(r)-bl(i)).mean().round(1),flush=True);R.append(np.hstack([r,i]))
      if R:cv2.imwrite(f'/tmp/{tag}_{mp}.jpg',np.vstack(R[:5]),[1,90])
      await b.close()
asyncio.run(m())
