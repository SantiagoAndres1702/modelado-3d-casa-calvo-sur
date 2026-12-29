// Camara: sombras de contacto, rayos de sol, resplandor y revelado de color. Se dibuja despues de la casa.
export function posproceso(THREE,R,SOL,nivel){
  const ok=R.extensions.has('EXT_color_buffer_float')||R.extensions.has('EXT_color_buffer_half_float');
  const H=THREE.HalfFloatType,L=THREE.LinearFilter,rt=(o={})=>new THREE.WebGLRenderTarget(2,2,{type:H,depthBuffer:false,minFilter:L,magFilter:L,...o});
  const S=rt({depthBuffer:true,samples:4});S.depthTexture=new THREE.DepthTexture(2,2,THREE.UnsignedIntType);
  const A=rt({type:THREE.UnsignedByteType}),A2=rt({type:THREE.UnsignedByteType}),B=[0,1,2,3,4].map(()=>rt()),C=[0,1,2,3].map(()=>rt());
  const cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1),tri=new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3)));tri.frustumCulled=false;const esc=new THREE.Scene();esc.add(tri);
  const mat=(u,f)=>new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,toneMapped:false,vertexShader:'varying vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 q;\n'+f});
  const v=x=>({value:x}),NV=10,Z={tD:v(S.depthTexture),pI:v(new THREE.Matrix4()),pM:v(new THREE.Matrix4()),vI:v(new THREE.Matrix4()),px:v(new THREE.Vector2()),sol:v(SOL),va:v(Array.from({length:NV},()=>new THREE.Vector4())),vb:v(Array.from({length:NV},()=>new THREE.Vector4())),nv:v(0),nr:v(.06),fr:v(300)};
  const ao=mat(Z,`uniform sampler2D tD;uniform mat4 pI,pM,vI;uniform vec2 px;uniform vec3 sol;uniform vec4 va[${NV}],vb[${NV}];uniform int nv;
vec3 P(vec2 u){vec4 p=pI*vec4(vec3(u,texture2D(tD,u).x)*2.-1.,1.);return p.xyz/p.w;}
void main(){float d=texture2D(tD,q).x;vec3 p=P(q);float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float o=1.;
if(d<.99999&&-p.z<40.){vec3 r=P(q+vec2(px.x,0.))-p,l=p-P(q-vec2(px.x,0.)),t=P(q+vec2(0.,px.y))-p,b=p-P(q-vec2(0.,px.y));vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
float R=.38,s=0.;float k=min(R*pM[1][1]*.5/-p.z,.18);for(int i=0;i<12;i++){float f=(float(i)+ign)/12.,a=6.2832*(ign+float(i)*.618034);vec2 u=q+vec2(cos(a)*pM[0][0]/pM[1][1],sin(a))*k*f;vec3 w=P(u)-p;float e=dot(w,w);s+=max(0.,dot(w,n)-.004*-p.z-.006)/(e+.012)*smoothstep(R*R,0.,e)*sqrt(e);}
o=clamp(1.-s*.17,0.,1.);}
// rayos de sol: se recorre la mirada y se cuenta cuanto pasa por el haz de cada ventana
float g=0.;if(nv>0){vec3 c=vI[3].xyz,w=(vI*vec4(p,1.)).xyz-c;float D=min(length(w),12.);w=normalize(w);for(int i=0;i<12;i++){vec3 x=c+w*D*(float(i)+ign)/12.;for(int j=0;j<${NV};j++){if(j>=nv)break;vec4 a=va[j],b=vb[j];bool h=a.w>.5;float T=h?(a.y-x.y)/sol.y:(a.z-x.z)/sol.z;if(T<0.)continue;vec3 y=x+sol*T;vec2 u=h?y.xz:y.xy;vec2 e=smoothstep(vec2(0.),vec2(.10+.05*T),u-b.xy)*smoothstep(vec2(0.),vec2(.10+.05*T),b.zw-u);g+=e.x*e.y*exp(-T*.45);}}g*=D/12.;}
gl_FragColor=vec4(o,clamp(g*.25,0.,1.),0.,1.);}`);
  const Fz={t:v(null),tD:Z.tD,px:Z.px,nr:Z.nr,fr:Z.fr,e:v(new THREE.Vector2())},suave=mat(Fz,`uniform sampler2D t,tD;uniform vec2 px,e;uniform float nr,fr;float z(vec2 u){float d=texture2D(tD,u).x*2.-1.;return 2.*nr*fr/(fr+nr-d*(fr-nr));}
void main(){float c=z(q),w=0.;vec2 s=vec2(0.);for(int i=-3;i<=3;i++){vec2 u=q+e*px*float(i);float k=exp(-float(i*i)*.12)*max(0.,1.-abs(z(u)-c)/(.03*c+.02));k+=1e-4;s+=texture2D(t,u).rg*k;w+=k;}gl_FragColor=vec4(s/w,0.,1.);}`);
  const Bz={t:v(null),p:v(new THREE.Vector2()),u0:v(0)},baja=mat(Bz,`uniform sampler2D t;uniform vec2 p;uniform float u0;void main(){vec3 c=texture2D(t,q).rgb*4.+texture2D(t,q+p).rgb+texture2D(t,q-p).rgb+texture2D(t,q+vec2(p.x,-p.y)).rgb+texture2D(t,q-vec2(p.x,-p.y)).rgb;c=min(c/8.,vec3(12.));if(u0>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(u0*.7,u0*2.,l);}gl_FragColor=vec4(c,1.);}`);
  const Sz={t:v(null),b:v(null),p:v(new THREE.Vector2())},sube=mat(Sz,`uniform sampler2D t,b;uniform vec2 p;void main(){vec3 c=texture2D(t,q+p*vec2(-2,0)).rgb+texture2D(t,q+p*vec2(2,0)).rgb+texture2D(t,q+p*vec2(0,2)).rgb+texture2D(t,q-p*vec2(0,2)).rgb+2.*(texture2D(t,q+p).rgb+texture2D(t,q-p).rgb+texture2D(t,q+vec2(p.x,-p.y)).rgb+texture2D(t,q-vec2(p.x,-p.y)).rgb);gl_FragColor=vec4(texture2D(b,q).rgb+c/12.,1.);}`);
  const F={t:v(S.texture),a:v(A.texture),b:v(C[0].texture),ex:v(1),dn:v(0),fx:v(1),sem:v(0)},fin=mat(F,`uniform sampler2D t,a,b;uniform float ex,dn,fx,sem;
vec3 neutro(vec3 c){float s=.8-.04,d=.15,x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o;float p=max(c.r,max(c.g,c.b));if(p<s)return c;float k=1.-s,n=1.-k*k/(p+k-s);c*=n/p;float g=1.-1./(d*(p-n)+1.);return mix(c,vec3(n),g);}
void main(){vec3 c=texture2D(t,q).rgb;if(fx>.5){vec2 o=texture2D(a,q).rg;float l=dot(c,vec3(.3,.6,.1));c*=mix(vec3(1.),pow(vec3(o.x),vec3(.92,1.,1.06)),1.-.6*smoothstep(.7,2.5,l));c+=vec3(1.,.86,.66)*o.y*mix(.10,.16,dn);}
c+=texture2D(b,q).rgb*.045;c*=ex;
// revelado: contraste suave, sombras apenas frias y luces calidas
float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.06);c=max(c,0.);c*=mix(vec3(.985,.997,1.02),vec3(1.012,1.,.982),smoothstep(.05,.7,l));
c=neutro(c);c=mix(c,c*c*(3.-2.*c),.16);vec2 e=q-.5;c*=1.-.22*dot(e,e)*1.6;
c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));
float g=fract(sin(dot(gl_FragCoord.xy+sem,vec2(12.9898,78.233)))*43758.5453);c+=(g-.5)*(2.6/255.);gl_FragColor=vec4(c,1.);}`);
  const paso=(m,d)=>{tri.material=m;R.setRenderTarget(d);R.render(esc,cam)},tm=new THREE.Vector2();let w=0,h=0,todas=[];
  // prueba corta: si el celular no puede dibujar asi, se usa el dibujo directo
  const sirve=()=>{try{const c=new THREE.Color(),a=R.getClearAlpha();R.getClearColor(c);S.setSize(8,8);const T=new THREE.WebGLRenderTarget(4,4,{depthBuffer:false}),x=new Uint8Array(4);R.setClearColor(0xffffff,1);R.setRenderTarget(S);R.clear();R.setClearColor(c,a);Bz.t.value=S.texture;Bz.p.value.set(0,0);Bz.u0.value=0;paso(baja,T);R.readRenderTargetPixels(T,1,1,1,1,x);R.setRenderTarget(null);T.dispose();return x[0]>200}catch(e){return false}};
  const api={nivel:ok&&sirve()?nivel:0,ventanas:D=>{ // solo las que reciben sol: las del frente y las entradas de luz del techo
      todas=[];const mete=q=>{const x=q.map(p=>p[0]),y=q.map(p=>-p[1]),z=q.map(p=>p[2]),a=Math.min(...x),b=Math.max(...x),c=Math.min(...z),d=Math.max(...z),e=Math.min(...y),f=Math.max(...y);
        if(f-e<.05&&-e<1.2)todas.push([[0,0,e,0],[a,c,b,d]]);else if(d-c<.05&&c>4.7)todas.push([[0,c,0,1],[a,e,b,f]])};
      for(const[,q]of D.glass)mete(q);for(const[k,q]of D.opal||[])if(k!=='L1e')mete(q);todas=todas.slice(0,NV);todas.forEach(([a,b],i)=>{Z.va.value[i].set(...a);Z.vb.value[i].set(...b)});Z.nv.value=todas.length},
    render(sc,c,ex,dn){R.getDrawingBufferSize(tm);if(tm.x!==w||tm.y!==h){w=tm.x;h=tm.y;S.setSize(w,h);const m=(r,k)=>r.setSize(Math.max(1,w/k|0),Math.max(1,h/k|0));m(A,2);m(A2,2);B.forEach((r,i)=>m(r,4<<i));C.forEach((r,i)=>m(r,4<<i));Z.px.value.set(1/A.width,1/A.height)}
      const ac=R.autoClear;R.setRenderTarget(S);R.clear();R.render(sc,c);const fx=api.nivel>1&&c.far/c.near<1e4;
      if(fx){Z.pI.value.copy(c.projectionMatrixInverse);Z.pM.value.copy(c.projectionMatrix);Z.vI.value.copy(c.matrixWorld);Z.nr.value=c.near;Z.fr.value=c.far;const n=Z.nv.value;if(!dn)Z.nv.value=0;paso(ao,A);Z.nv.value=n;
        Fz.t.value=A.texture;Fz.e.value.set(1,0);paso(suave,A2);Fz.t.value=A2.texture;Fz.e.value.set(0,1);paso(suave,A)}
      let o=S;B.forEach((r,i)=>{Bz.t.value=o.texture;Bz.p.value.set(1/r.width/2,1/r.height/2);Bz.u0.value=i?0:.9/ex;paso(baja,r);o=r});
      for(let i=3;i>=0;i--){Sz.t.value=o.texture;Sz.b.value=B[i].texture;Sz.p.value.set(.5/o.width,.5/o.height);paso(sube,C[i]);o=C[i]}
      F.ex.value=ex;F.dn.value=dn;F.fx.value=fx?1:0;paso(fin,null);R.autoClear=ac}};
  return api}
