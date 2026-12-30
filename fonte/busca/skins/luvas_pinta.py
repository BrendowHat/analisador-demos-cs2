# prepara os números de cada pintura de luva para o shader convertido -> /root/w/lv/jobs.json e os dois shaders
import sys;sys.path.insert(0,'/root/w/s')
from luvas_shader import conv
import json,math,os,re,numpy as np
from PIL import Image
T='/root/w/lv/t/';K=json.load(open('/root/w/lv/kits.json'));SRGB=re.compile(r'g_t(Surface|Substrate|Grime)\d$|g_tPattern$')
lin=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def var(f):
    D={}
    for l in open('/root/w/sh/'+f+'.var'):
        q=l.rstrip('\n').split('\t');t=q[2].split(':')[0]
        if q[1] not in D or q[5]:D[q[1]]=(t,[float(x) for x in q[3].split(',')] if t.startswith('Float') else [int(x) for x in q[4].split(',')],q[5])
    return D
_m={}
def media(t):
    if t not in _m:
        a=np.asarray(Image.open(T+t[:-5]+'.png').convert('RGB').resize((64,64),Image.BOX)).astype(float)/255;_m[t]=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean((0,1))
    return _m[t]
def gira(r,s,o,f=1):
    v=f*r*math.pi/180;c,n=math.cos(v),math.sin(v);q=.5/(s or 1);c2,n2=math.cos(-v),math.sin(-v);a=q*c2-q*n2;b=a*n2+q*c2
    return[c*s,-n*s,0,s*c*a-s*n*b+o[0]-.5],[n*s,c*s,0,s*n*a+s*c*b+o[1]-.5]
def centro(r,s,o,ct=(.5,.5)):
    v=r*math.pi/180;c,n=math.cos(v),math.sin(v)
    return[c*s[0],-n*s[1],0,ct[0]+o[0]+n*ct[1]-c*ct[0]],[n*s[0],c*s[1],0,ct[1]+o[1]-(n*ct[0]+c*ct[1])]
def cores(tint,con,sat,bri,med):
    L=np.array([.2126,.7152,.0722]);S=sat*np.eye(3)+(1-sat)*np.outer(np.ones(3),L);M=np.eye(4);M[:3,:3]=con*bri*S;M[:3,3]=(1-con)*bri*np.asarray(med)
    return np.diag([lin(x) for x in tint[:3]]+[1])@M
def faz(i,k):
    f='gl101' if k['novo'] else 'gl000';D=var(f);U,tx,_,_=conv(f+'.glsl');v=k['v'];VV=var_vs if k['novo'] else {}
    def g(n,q=4):
        x=v.get(n)
        if x is None:x=(D.get(n) or VV.get(n))[1]
        return x if isinstance(x,list) else [x,0,0,0]
    g1=lambda n:float(g(n)[0]);u={}
    for l in U:
        t,n=l.split();x=g(n) if n in D else [0]*4
        if n=='g_nOutputMode' or n=='g_fWearProgress':continue
        if n=='g_bPattern':x=[int(bool(v.get('F_PATTERN')))]
        elif n=='g_bPatternPaintLayer':x=[int(bool(v.get('F_PATTERN_PAINT')))]
        elif n=='g_bPatternPaintEmboss':x=[int(bool(v.get('F_PUFFY_PAINT')))]
        elif n=='g_nPatternReplaceIndex':x=[int(g1(n))-1]
        elif n=='g_fFlipFixup':x=[1]
        elif n=='g_fPaintShadowPower':x=[max(.01,g1('g_fPaintThickness')*.15)]
        elif 'BlackPointCompensation' in n:x=[1-g1(n.replace('Compensation',''))]
        elif 'TextileAlbedoLevels' in n:a=(-.08,.6,1.08) if 'Metallic' in n else(-.045,.6,1);x=[-a[0],-1.4427*math.log(max(1e-4,1-a[1])),2-a[2]]
        elif n.startswith('g_vGrungeTex'):o='CoordX' in n;x=gira(g1('g_fGrungeTexCoordRotation'),g1('g_fGrungeTexCoordScale') if o else 1,g('g_fGrungeTexCoordOffset') if o else (0,0),1 if o else -1)[int(n[-1])]
        elif n.startswith('g_vPatternTex') and 'Xform' in n:o='CoordX' in n;x=gira(g1('g_fPatternTexCoordRotation'),g1('g_fPatternTexCoordScale') if o else 1,g('g_fPatternTexCoordOffset') if o else (0,0),1 if o else -1)[int(n[-1])]
        elif re.match(r'g_vId\dColor',n):x=[lin(c) for c in g(n)[:3]]+[1]
        elif 'HeightBlendSoftness' in n:x=[max(g1(n),.001)]
        elif 'BevelBlendSoftness' in n:x=[max(g1(n)+g1(n.replace('BevelBlend','HeightBlend')),.001)]
        elif t=='mat4':
            q=n[-1];S='g_tSubstrate' if 'mSubstrate' in n else 'g_tSurface';p='Burnishing' if 'Burnishing' in n else 'DamageBevel' if 'Damage' in n else S[3:]
            x=cores(g(f'g_v{p}ColorTint{q}'),*[g1(f'g_f{p}Color{z}{q}') for z in('Contrast','Saturation','Brightness')],media(k['t'][S+q])).ravel().tolist()
        u[n]=[t,x]
    r=dict(id=i,n=k['n'],novo=k['novo'],u=u,ex=g1('g_fWearExponent') if not k['novo'] else 0,t={n:k['t'][n] for n in tx if n in k['t']})
    if k['novo']:
        p=[*centro(g1('g_fPatternTexCoordRotation'),g('g_vPatternTexCoordScale'),g('g_vPatternTexCoordOffset'),g('g_vPatternTexCoordCenter')),*centro(g1('g_fDamageTexCoordRotation'),(1,1),g('g_vDamageTexCoordOffset')),*centro(g1('g_fGrimeTexCoordRotation'),(1,1),g('g_vGrimeTexCoordOffset'))]
        r['vs']=dict(X=[y for x in p for y in(x[0],x[1],x[3])],uv=[y for q in'1234' for y in(*g('g_vUvScale'+q)[:2],*g('g_vUvOffset'+q)[:2])],pd=[g1('g_fPatternNormalDistortion')*.1*x for x in g('g_vPatternTexCoordScale')[:2]])
    falta=[n for n in tx if n not in k['t']]
    if falta:print(i,k['n'],'sem',falta)
    return r
os.system('cd /root/w/sh;../vt/bin2/vt sh csgo_customglove_vulkan_50_vs.vcs S_BACKWARDS_COMPATIBILITY=1 vs1.glsl | grep "^VAR" > vs1.var');var_vs=var('vs1')
J=[faz(i,k) for i,k in K.items()]
SH={}
for q,f in((0,'gl000'),(1,'gl101')):
    U,tx,c,m=conv(f+'.glsl');srgb=[n for n in tx if q and SRGB.match(n)]
    H='#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2D;\n#define saturate(x) clamp(x,0.,1.)\n#define mad(a,b,c) ((a)*(b)+(c))\n'
    H+='uniform sampler2DArray Z;uniform sampler2D g_tTintId;in vec2 uv;out vec4 saida;vec4 output_0;'+''.join(f'uniform {x};' for x in U)
    H+=''.join(f'uniform float L_{n};' for n in tx if n!='g_tTintId')
    H+='\nvec4 lin(vec4 c){return vec4(mix(c.rgb/12.92,pow((c.rgb+.055)/1.055,vec3(2.4)),step(.04045,c.rgb)),c.a);}\n'
    if q:H+='uniform vec3 X[6];uniform vec4 Uv[4];uniform vec2 Pd;vec4 input_0,input_1,input_2,input_3,input_4,input_6;vec3 input_5;\n'
    else:H+='vec4 input_0;\n'
    def t1(z):
        n,r=z[1],z[2]
        if n=='g_tTintId':return f'texture({n},{r}'
        return f'S{int(n in srgb)}(L_{n},{r}'
    # as leituras viram funções com a camada de cada imagem
    H+='vec4 S0(float l,vec2 u){return texture(Z,vec3(u,l));}vec4 S0(float l,vec2 u,float b){return texture(Z,vec3(u,l),b);}vec4 S1(float l,vec2 u){return lin(S0(l,u));}vec4 S1(float l,vec2 u,float b){return lin(S0(l,u,b));}\nvec4 G0(float l,vec2 u,vec2 x,vec2 y){return textureGrad(Z,vec3(u,l),x,y);}vec4 G1(float l,vec2 u,vec2 x,vec2 y){return lin(G0(l,u,x,y));}\n'
    m=re.sub(r'TX\((\w+), ()',t1,m);m=re.sub(r'TG\((\w+), ()',lambda z:f'G{int(z[1] in srgb)}(L_{z[1]},',m)
    m=m.replace('void main()','void conta()')
    ini='input_0=vec4(uv,uv);'
    if q:ini+='vec3 h=vec3(uv,1.);input_1=vec4(dot(h,X[0]),dot(h,X[1]),Pd);input_2=vec4(uv*Uv[0].xy+Uv[0].zw,uv*Uv[1].xy+Uv[1].zw);input_3=vec4(uv*Uv[2].xy+Uv[2].zw,uv*Uv[3].xy+Uv[3].zw);input_4=vec4(dot(h,X[2]),dot(h,X[3]),dot(h,X[4]),dot(h,X[5]));input_5=vec3(0,0,1);input_6=vec4(1,0,0,1);'
    SH[q]=H+c+'\n'+m+'\nvoid main(){'+ini+'conta();vec4 o=output_0;saida=vec4(mix(o.rgb*12.92,1.055*pow(max(o.rgb,1e-6),vec3(1./2.4))-.055,step(.0031308,o.rgb)),o.a);}'
json.dump(dict(J=J,S=SH),open('/root/w/lv/jobs.json','w'));print(len(J))
for q in SH:open(f'/tmp/s{q}.glsl','w').write(SH[q])
