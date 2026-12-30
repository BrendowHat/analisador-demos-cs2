// pinta a skin de cada arma no navegador, com o padrão (semente) e o desgaste que vieram na demo.
// A conta segue a do CS2: nove estilos de pintura, gasto nas quinas, sujeira nos fundos, padrão sorteado pela semente.
// g: WebGL2, prog: compila (corpo do vértice, corpo do fragmento), sobe: comprime a textura pronta, abre: abre um webp do pacote
const PINTURA=(g,prog,ab)=>{
 const D2=g.TEXTURE_2D,BASE='busca/skins/';
 // sorteio igual ao do jogo (o gerador da Source): a mesma semente dá sempre o mesmo lugar do padrão
 const sorte=s=>{let id=s<0?s:-s,iy=0;const v=new Int32Array(32),anda=()=>{const k=Math.trunc(id/127773);id=16807*(id-k*127773)-2836*k;if(id<0)id+=2147483647};
  return(a,b)=>{if(id<=0||!iy){id=-id<1?1:-id;for(let j=39;j>=0;j--){anda();if(j<32)v[j]=id}iy=v[0]}anda();const j=Math.trunc(iy/67108864);iy=v[j];v[j]=id;return Math.min(iy/2147483647,1-1.2e-7)*(b-a)+a}};
 const arr=x=>Math.floor((x+.005)*100)/100;
 // escala, giro e deslocamento em volta do meio da imagem
 const xf=(esc,gr,ox,oy)=>{const r=arr(gr)*Math.PI/180,s=arr(esc),x=arr(ox),y=arr(oy),c=Math.cos(r),k=Math.sin(r),h=.5/(s||1),a=h*c+h*k,b=-a*k+h*c;return[c*s,-k*s,0,s*c*a-s*k*b+x-.5,k*s,c*s,0,s*k*a+s*c*b+y-.5]};
 function sorteia(r,sem,en){const R=sorte(sem|0),q=(p,d)=>{const z=p||d;return R(z[0],z[1])},w=r.wr||[[1.6,1.8],[0,360],[1.6,1.8],[0,360]],po=r.po||[[0,0],[0,0]],pos=r.s===2||r.s===5,f=r.ig?1:pos?en.co/36:en.uv;
  const ox=q(po[0]),oy=q(po[1]),pr=q(r.pr,[0,0]),ws=q(w[0]),wx=R(0,1),wy=R(0,1),wr=q(w[1]),gs=q(w[2]),gx=R(0,1),gy=R(0,1),gr=q(w[3]),e=(r.ps||1)*f;
  return{Xp:xf(e,pr,ox,oy),Xw:xf(ws*f,wr,wx,wy),Xg:xf(gs*f,gr,gx,gy),Xh:(r.ht||[]).map(d=>xf(e,pr+d,ox,oy)),Xo:r.ox?xf(r.ox[0],r.ox[1],r.ox[2],r.ox[3]):null}}
 const VS=`void main(){vec2 u=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(u*2.-1.,0.,1.);}`;
 const FS=S=>`
#define S ${S}
precision highp float;uniform sampler2D C,T,M,A,K,Sf,Ps,W,G,P,Ro,Me,Ov,Om,Pm,Cr;uniform vec2 z;uniform int md,sep,am,ca,rc,tro,tme,tch,thv,hcv,oB,oM,ouv;uniform float w,sf,bri,r1,m1,hct;uniform vec4 c0,c1,c2,c3,du,mt,rg,Xp[2],Xw[2],Xg[2],Xh[6],Xo[2],o1,o2,ch0,ch1;uniform vec3 sb,hl;uniform vec2 hk;layout(location=0)out vec4 c;
const vec3 LU=vec3(.2125,.7154,.0721);
float ss(float a,float b,float x){float t=clamp((x-a)/(abs(b-a)<1e-6?1e-6:b-a),0.,1.);return t*t*(3.-2.*t);}
vec3 ss3(float a,float b,vec3 x){return vec3(ss(a,b,x.x),ss(a,b,x.y),ss(a,b,x.z));}
vec3 li(vec3 x){return mix(x/12.92,pow((max(x,0.)+.055)/1.055,vec3(2.4)),step(vec3(.04045),x));}
vec2 tf(vec2 u,vec4 a,vec4 b){return vec2(dot(u,a.xy)+a.w,dot(u,b.xy)+b.w);}
float st(float x){return clamp(x,0.,1.);}float ed(float a){return ss(.5,.6,a)*ss(1.,.9,a);}float mx3(vec3 a){return max(a.x,max(a.y,a.z));}
float tres(float i,vec2 u){float h=.5/float(textureSize(A,0).y/3);return texture(A,vec2(u.x,(clamp(u.y,h,1.-h)+i)/3.)).r;}
vec3 niv(vec3 q,vec3 L,float e){vec3 n=normalize(max(vec3(3e-4),q))*1.06;return max(n*L.x*1.7321/length(n)/dot(n,LU),n*mix(L.x,L.z,st(pow(max(0.,e),L.y))));}
#if S==2||S==5
const vec2 BL[17]=vec2[](vec2(-.00107234,-.00400203),vec2(.00195312,-.00338291),vec2(.00400203,-.00107234),vec2(-.000714896,-.00266802),vec2(.000976565,-.00169146),vec2(.00266802,-.000714896),vec2(-.00338291,-.00195312),vec2(-.00169146,-.000976565),vec2(0.),vec2(.00169146,.000976565),vec2(.00338291,.00195312),vec2(-.00266802,.000714896),vec2(-.000976565,.00169146),vec2(.000714896,.00266802),vec2(-.00400203,.00107234),vec2(-.00195312,.00338291),vec2(.00107234,.00400203));
vec4 tri(vec3 q,vec3 n,vec4 a,vec4 b){return mix(mix(texture(P,tf(q.yz,a,b)),texture(P,tf(q.xz,a,b)),sb.y*pow(abs(n.y),7.)),texture(P,tf(q.yx,a,b)),sb.z*pow(abs(n.z),7.));}
#endif
void main(){vec2 u=gl_FragCoord.xy/z;vec3 k=texture(K,u).rgb;vec4 tb=texture(T,u);float ax=tres(0.,u),cav=tres(1.,u),wm=tres(2.,u),bm=texture(M,u).g,br=tb.b,a15=pow(ax,1.5),ao=sep==1?a15*.96:ax;
 vec3 base=li(texture(C,u).rgb);vec2 up=tf(u,Xp[0],Xp[1]);float Wx=texture(W,tf(u,Xw[0],Xw[1])).r;vec4 Gt=texture(G,tf(u,Xg[0],Xg[1]));
 float wt=sep==0?Wx*ao:S==2?Wx*mix(ss(0.,.68,pow(ao,1.1)),ss(0.,.51,pow(ao,.8)),pow(w,.3)):Wx*mix(ss(0.,.72,pow(ao,1.3)),ss(0.,.4,ao),pow(w,1.2)),ga=6.*w+1.;
 bool fx=sep==1&&S<7;float lo=fx?.56:.58,hi=fx?.74:.68;vec4 g4=mix(vec4(1.),Gt,pow(1.-ao,4.)*.25+.75*w);
 vec4 p=vec4(0.,0.,0.,1.);float chm=0.;
#if S==2||S==5
 vec3 q=vec3(0.);for(int i=0;i<17;i++)q+=texture(Ps,u+BL[i]*.2).xyz;q*=2./17.;if(thv==1)q.z=-q.z;
 vec3 sn=texture(Sf,u).rgb;if(sep==1&&sb.x>.5)sn=mix(sn*12.92,pow(sn,vec3(.41667))*1.055-.055,step(vec3(.0031308),sn));sn=normalize(sn*2.-1.);p=tri(q,sn,Xp[0],Xp[1]);
 if(thv==1){float f=ss(hl.x,hl.z,pow((hcv==1?min(ax,hct):ax)*cav*2.,hl.y));bool iv=hk.x>hk.y;p.rgb*=(hcv==1)==iv?f:1.-f;vec3 h=p.rgb*vec3(tri(q,sn,Xh[0],Xh[1]).a,tri(q,sn,Xh[2],Xh[3]).a,tri(q,sn,Xh[4],Xh[5]).a);p.rgb=ss3(hk.x,hk.y,h);}
#elif S==0
#elif S==3
#else
 p=texture(P,up);
#if S>=6
 p.rgb=li(p.rgb);
#endif
#endif
#if S==0||S==7||S==8
 vec3 rp=vec3(0.);float ra=1.;if(tch==1){vec2 nn=tb.xy;nn=min(nn,1.-nn);float gi=ch0.x,pi=ch0.y,q0=mix(.5,pow(ao,.85),gi)*mix(1.,cav*min(ss(.85,.2,nn.x),ss(.85,.2,nn.y))*2.,gi);vec4 s=vec4(0.);const vec2 of[5]=vec2[](vec2(0.),vec2(4e-4),vec2(-4e-4),vec2(-4e-4,4e-4),vec2(4e-4,-4e-4));vec3 pc=li(texture(P,up).rgb);float y=max(pc.y*pi,(1.-cav)*.2*gi)+ch0.z;
  for(int i=0;i<5;i++){float x=li(texture(P,up+of[i]).rgb).x;s+=texture(Cr,vec2(mix(q0*2.,q0+x,pi),y));}s*=.2;s.rgb=li(s.rgb);rp=s.rgb;ra=s.a;chm=S==8?k.y:1.;
#if S>=7
  p=mix(p,s,chm);
#endif
 }
#endif
#if S==2
 float my=am==1?k.y:0.,mz=am==1?k.z:0.;
#else
 float my=k.y,mz=k.z;
#endif
#if S==0
 vec3 pm=k;my=0.;mz=0.;
#elif S==3
 vec3 pm=vec3(0.);my=0.;mz=0.;
#else
 vec3 pm=p.rgb;
#endif
 vec4 ov=vec4(0.);if(oB>=0){ov=texture(Ov,ouv==2?tf(u,Xo[0],Xo[1]):ouv==1?up:u);ov.rgb=li(ov.rgb);float n1=1.-max(my,mz),f=1.;if(oM==1)f=(1.-mx3(pm))*n1;else if(oM==2)f=pm.x*(1.-max(pm.y,pm.z))*n1;else if(oM==3)f=max(pm.y*(1.-pm.z),my)*(1.-mz);else if(oM==4)f=max(pm.z*(1.-my),mz);else if(oM==5)f=max(mx3(pm),max(my,mz));else if(oM==7)f=n1;else if(oM==8)f=texture(Om,u).r;ov.a*=f;}
 float od=mix(1.,o1.z,ov.a),oa=ov.a*o1.y,ea=ed(p.a);
#if S<6
 float dr=mix(mix(mix(mix(mix(du.x,du.y,pm.x),du.z,pm.y),du.w,pm.z),du.z,my),du.w,mz);
#endif
 float v=(wm+wt)*ga,wr=0.,pe=0.,so=sf;
#if S==0||S==2||S==5
 v*=od*dr;so*=dr;
#elif S==1
 v=(v+ea)*max(st(my+mz),ss(0.,.5,p.a))*od*dr;so*=dr;
#elif S==3||S==4
 v=(v+ea)*od*dr;so*=dr;
#elif S==6
 float pa=ss(0.,.5,p.a)*od;so*=pa;v=(v+ea)*pa;
#elif S==8
 float pa=ss(0.,.5,p.a)*od;so*=pa;v=((min(wm,1.-k.x)+wt)*ga+ea)*pa;
#endif
 wr=ss(lo-so,hi+so,v);float w2=ss(lo-so,hi+so,wt*ga*o1.z);
#if S==8
 if(k.x>.99)wr=v;
#endif
 if(oB>=0&&oM==0)wr=max(0.,mix(wr,min(wr,w2),oa));if(oB==4)oa*=st(1.-w2);
 pe=sep==1?ss(.53-so,.72+so,v):ss(0.,.01,wr);
#if S==1||S==2
 pm*=vec3(ss(.58+so,.56-.06*w-so,v),ss(.56-.06*w+so,.54-.12*w-so,v),ss(.54-.12*w+so,.52-.18*w-so,v));
#endif
 float gl,ga4,gi,oil=0.,di=0.,mv=m1,mask;vec3 col,ref;
#if S>=7
 float ggg=st(Gt.x*Gt.y*Gt.z);if(sep==1){oil=ss(.2,.6,Wx*cav*Wx*ss(.2,.3,ao)*w);di=ss(.5*w,0.,st(a15*11.52*cav-w*ggg*2.))*w;g4=max(g4,vec4(st(oil*2.)));}else{oil=ss(.1,.2,Wx*cav*ao*ao*w);di=1.-ss(0.,.15,st(ao*cav-.1*w)-ggg*.23+.08);}
#endif
 gl=dot(g4.rgb,LU);ga4=g4.a;gi=(1.-ga4)*w;
 // cor
#if S<=5
#if S==0
 vec3 a0=c0.rgb,a1=c1.rgb,a2=c2.rgb,a3=c3.rgb;if(tch==1){a0=mix(a0,rp,ch0.w);a1=mix(a1,rp,ch1.x);a2=mix(a2,rp,ch1.y);a3=mix(a3,rp,ch1.z);}
#else
 vec3 a0=c0.rgb,a1=c1.rgb,a2=c2.rgb,a3=c3.rgb;
#endif
 vec3 pn=pm;
#if S==4
 pn*=k.x;
#endif
 col=mix(mix(mix(mix(mix(a0,a1,pn.x),a2,pn.y),a3,pn.z),a2,my),a3,mz);
 mv=mix(mix(mix(mix(mix(mt.x,mt.y,pm.x),mt.z,pm.y),mt.w,pm.z),mt.z,my),mt.w,mz);
#if S==3||S==4||S==5
 pe*=(1.-ea)*k.x;float b1=mix(bri,1.,pe);col=mix(base,col,k.x);col=mix(col,vec3(.38,.37,.35),pe);col=clamp(clamp(col*b1,0.,1.)*b1,0.,1.);wr=max(1.-k.x,wr);g4.rgb=mix(g4.rgb,vec3(1.),pe);mv=k.x;
#elif S==1||S==2
 col=clamp(col*mix(bri,1.,pe*(1.-ea)),0.,1.);
#endif
 ref=col;
#elif S==6
 col=clamp(p.rgb*bri,0.,1.);ref=col;if(tme>0)mv=texture(Me,tme==2?up:u).r;
#else
 vec3 pc=mix(p.rgb,p.rgb*bri,max(k.x,float(ca)));col=mix(mix(mix(c1.rgb,c3.rgb,sqrt(w)),mix(c1.rgb,c2.rgb,w),1.-di)*pc,c0.rgb*dot(pc,LU),oil);ref=pc*c1.rgb;
 float me=mix(mix(1.,ra,chm)*mix(1.,sqrt(max(0.,(1.-di)*ga4*gl)),w),1.,oil);if(tme>0)mv=texture(Me,tme==2?up:u).r;
#if S==8
 col=mix(pc,col,k.x);ref=mix(pc,ref,k.x);mv=mix(mv,me,k.x);
#else
 mv=me;
#endif
#endif
 float om=(1.-w2)*(oB>=0?oa:0.)*o1.w;
 if(md==0){
  if(oB>=0){vec3 L=vec3(.045,1.3219,.85),B=col,O=ov.rgb*o1.x,r=O;L.y=-log2(1.-.4);if(oB==1){vec3 y=B*O;r=mix(vec3(L.x),niv(y,L,mx3(B)),sqrt(ss(0.,L.x,dot(clamp(B,0.,1.),LU))));}else if(oB==2){vec3 y=B*O;r=mix(vec3(L.x),niv(y,L,mx3(y)),sqrt(ss(0.,L.x,dot(clamp(y,0.,1.),LU))));}else if(oB==3){vec3 y=B+O;float e=dot(clamp(y*2.,0.,1.),LU);r=mix(vec3(L.x),niv(y,L,mx3(y)*2.),sqrt(ss(0.,L.x,e)));}col=mix(B,r,oa);ref=mix(ref,col,oa);}
  vec3 q1=col*g4.rgb,n=normalize(max(vec3(3e-4),q1)),L=mix(vec3(.045,1.32193,1.),vec3(.08,1.32193,1.),mv);
#if S==3||S==4||S==5
  L.x=.08;
#endif
  q1=mix(q1,n*mix(min(L.x,dot(ref,LU)),L.z,st(pow(mx3(q1),L.y)))/mx3(n),w);
#if S==7
  q1=mix(q1,base,1.-k.x);
#elif S==8
  q1=mix(q1,base,wr*(1.-k.x));
#else
  q1=mix(q1,base,wr);
#endif
  float r=r1;
#if S<=2
  if(rc==1)r=mix(mix(mix(mix(mix(rg.x,rg.y,pm.x),rg.z,pm.y),rg.w,pm.z),rg.z,my),rg.w,mz);
#endif
#if S!=0&&S!=7
  if(tro>0)r=texture(Ro,tro==2?up:u).r;
#elif S==0
  if(tro>0)r=texture(Ro,tro==2?up:u).r;
#endif
#if S==4||S==8
  float qa=1.-min(1.,2.*p.a),r4=p.a>=.5?r:qa*qa*.85+.15;
#endif
#if S<=2||S==6
  r=mix(min(1.,mix(r,o2.y,om)+gi*w*.5),br,wr);
#elif S==3||S==4||S==5
#if S==4
  r=mix(r4,r,max(max(my,mz),wr));
#endif
  r=mix(br,min(1.,mix(r,.35,pe)+(1.-dot(mix(vec4(1.),Gt,pow(1.-ao,4.)*.25+.75*w).rgb,LU))*.2),max(0.,1.-wr));
#else
#if S==8
  if(tro==0)r=mix(r,r4,k.x);if(tch==1)r*=mix(1.,1.-.25*dot(p.rgb,LU),chm);
#endif
  float r0=st(r*mix(1.,.9,oil)+(1.-gl)*w*.05+di*.15*w+gi*.15);r=mix(br,mix(min(1.,r0+gi*w*.5),r0,k.x),
#if S==8
  k.x>.99?1.:max(0.,1.-wr));r=mix(r,o2.y,om);
#else
  step(wm,.995)*k.x);
#endif
#endif
  c=vec4(pow(clamp(q1,0.,1.),vec3(.45455)),clamp(r,0.,1.));return;}
 // sombra e metal
#if S==7
 mask=1.-wm;mv=mix(bm,mv,k.x);
#elif S==8
 mask=1.-wr;mv=mix(mix(tme>0?texture(Me,tme==2?up:u).r:m1,bm,wr),me,k.x);
#else
 mask=1.-wr;mv=mix(mix(mv,o2.x,om),bm,wr);
#endif
 if(oB>=0&&S==8)mv=mix(mv,o2.x,om);
 c=vec4(texture(M,u).r,clamp(mv,0.,1.),mask,1.);}`;
 // as imagens entram na ordem deste vetor; as que o estilo não usa somem do programa sozinhas
 const UN='CTMAK'.split('').concat(['Sf','Ps','W','G','P','Ro','Me','Ov','Om','Pm','Cr']),PR={};let fb,va,s1,s2,s3;
 const prepara=S=>{if(!fb){fb=g.createFramebuffer();va=g.createVertexArray();s1=[g.REPEAT,g.MIRRORED_REPEAT,g.CLAMP_TO_EDGE,g.CLAMP_TO_EDGE]}return PR[S]||(PR[S]=prog(VS,FS(S)))};
 const vazia=(()=>{let x;return()=>{if(!x){x=g.createTexture();g.bindTexture(D2,x);g.texImage2D(D2,0,g.RGBA8,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]))}return x}})();
 // a máscara que o jogo guarda na transparência vem numa imagem cinza à parte
 let pA=null;function poeA(x,W,H,al){if(!pA)pA=prog(VS,`precision highp float;uniform sampler2D A;uniform vec2 z;out vec4 c;void main(){c=vec4(texture(A,gl_FragCoord.xy/z).r);}`);const y=g.createTexture();prepara(0);g.activeTexture(g.TEXTURE0);g.bindTexture(D2,y);g.texImage2D(D2,0,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,al);g.texParameteri(D2,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(D2,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(D2,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  g.disable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);g.disable(g.SCISSOR_TEST);g.bindVertexArray(va);g.useProgram(pA.p);g.uniform1i(pA.u.A,0);g.uniform2f(pA.u.z,W,H);g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,D2,x,0);g.drawBuffers([g.COLOR_ATTACHMENT0]);g.viewport(0,0,W,H);g.colorMask(false,false,false,true);g.drawArrays(g.TRIANGLES,0,3);g.colorMask(true,true,true,true);g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindVertexArray(null);g.deleteTexture(y);g.bindTexture(D2,x)}
 // imagem para uso na conta: com cópias menores quando se repete ou diminui
 function poeI(im,mip,h=0,v=0){const x=g.createTexture();g.bindTexture(D2,x);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.pixelStorei(g.UNPACK_ALIGNMENT,4);g.texImage2D(D2,0,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,im);if(im.alfa)poeA(x,im.width,im.height,im.alfa);if(mip)g.generateMipmap(D2);g.texParameteri(D2,g.TEXTURE_MIN_FILTER,mip?g.LINEAR_MIPMAP_LINEAR:g.LINEAR);g.texParameteri(D2,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(D2,g.TEXTURE_WRAP_S,s1?s1[h]:g.REPEAT);g.texParameteri(D2,g.TEXTURE_WRAP_T,s1?s1[v]:g.REPEAT);return x}
 function lugar(P,p){const q=new Int16Array(P.b,P.o+p.d[0],p.n*p.n*3),n=p.n,o=new Float32Array(n*n*4);for(let c=0;c<3;c++){let a0=0;for(let y=0;y<n;y++){let v=0;for(let x=0;x<n;x++){const i=y*n+x,d=q[c*n*n+i];if(!x){a0=y?a0+d:d;v=a0}else v+=d;o[i*4+c]=v/4095*p.hi[c]+p.lo[c]}}}
  const x=g.createTexture();g.bindTexture(D2,x);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.texImage2D(D2,0,g.RGBA16F,n,n,0,g.RGBA,g.FLOAT,o);g.texParameteri(D2,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(D2,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(D2,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(D2,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);return x}
 // uma pintura: devolve a cor (com a aspereza no alfa) e a sombra com metal, prontas para comprimir
 // feita em faixas (fx de 0 a FX), uma por quadro: a conta inteira de uma vez trava a placa por uns 40 ms
 const FX=4;function pinta(r,des,X,en,TX,W,H,fx,O){const S=r.s,p=prepara(S),u=p.u,f1=(n,v)=>u[n]&&g.uniform1f(u[n],v),i1=(n,v)=>u[n]&&g.uniform1i(u[n],v),f4=(n,v)=>u[n]&&g.uniform4fv(u[n],v),q4=(v,d)=>{const z=v||d;return[z[0],z[1],z[2],z[3]??0]};
  g.disable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);g.disable(g.SCISSOR_TEST);g.colorMask(true,true,true,true);g.bindVertexArray(va);g.useProgram(p.p);
  const AT=UN.map((_,i)=>(g.activeTexture(g.TEXTURE0+i),g.getParameter(g.TEXTURE_BINDING_2D)));// quem desenha o mapa conta com o que deixou ligado
  UN.forEach((n,i)=>{if(!u[n])return;g.activeTexture(g.TEXTURE0+i);g.bindTexture(D2,TX[n]||vazia());g.uniform1i(u[n],i)});
  const C=r.c||[[.5,.5,.5],[.5,.5,.5],[.5,.5,.5],[.5,.5,.5]],o=r.o,ht=r.ht,sv=(n,v)=>u[n]&&g.uniform4fv(u[n],new Float32Array(v));
  C.forEach((v,i)=>f4('c'+i,q4(v)));f4('du',q4(r.d,[1,1,1,1]));f4('mt',q4(r.m,[0,0,0,0]));f4('rg',q4(r.r,[0,0,0,0]));sv('Xp',X.Xp);sv('Xw',X.Xw);sv('Xg',X.Xg);if(X.Xo)sv('Xo',X.Xo);if(ht){sv('Xh',X.Xh.flat());u.hl&&g.uniform3fv(u.hl,r.hl);u.hk&&g.uniform2fv(u.hk,r.hk);i1('hcv',r.hc[0]);f1('hct',r.hc[1])}
  i1('thv',ht?1:0);i1('sep',en.sep?1:0);i1('am',r.am||0);i1('ca',r.ca===0?0:1);i1('rc',r.r?1:0);i1('tro',TX.Ro?(r.ru===0?1:2):0);i1('tme',TX.Me?(r.mu?2:1):0);i1('tch',r.h&&TX.Cr?1:0);i1('oB',o&&TX.Ov?o[0]:-1);i1('oM',o?o[1]:0);i1('ouv',r.ox?2:o&&o[9]?1:0);
  if(o){f4('o1',[o[2],o[3],o[4],o[5]]);f4('o2',[o[6],o[7],o[8],0])}else f4('o1',[1,0,1,0]);if(r.h){f4('ch0',r.h.slice(0,4));f4('ch1',[...r.h.slice(4),0])}
  f1('w',des);f1('sf',r.ws||0);f1('bri',r.b??1);f1('r1',r.r1);f1('m1',r.m1||0);if(u.sb)g.uniform3f(u.sb,r.bs?1:0,(r.sb||[1,1])[0],(r.sb||[1,1])[1]);
  {const md=fx<FX?0:1,a=md?Math.min(512,W):W,b=md?Math.round(a*H/W):H;if(!O[md]){const x=g.createTexture();g.activeTexture(g.TEXTURE0+15);g.bindTexture(D2,x);g.texStorage2D(D2,Math.floor(Math.log2(Math.max(a,b)))+1,g.RGBA8,a,b);g.bindTexture(D2,TX.Cr||vazia());O[md]={tex:x,width:a,height:b}}const x=O[md].tex;g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,D2,x,0);g.drawBuffers([g.COLOR_ATTACHMENT0]);g.viewport(0,0,a,b);g.uniform2f(u.z,a,b);i1('md',md);if(!md){const y0=(fx*b/FX)&~1,y1=fx===FX-1?b:((fx+1)*b/FX)&~1;g.enable(g.SCISSOR_TEST);g.scissor(0,y0,a,y1-y0)}g.drawArrays(g.TRIANGLES,0,3);g.disable(g.SCISSOR_TEST)}
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindVertexArray(null);UN.forEach((n,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(D2,AT[i])});g.activeTexture(g.TEXTURE0)}
 return{FX,sorteia,pinta,poeI,lugar,prepara,BASE};
};
