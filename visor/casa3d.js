// Motor de la casa: carga el modelo, los materiales y el recorrido. Coordenadas del plano: x ancho, y fondo, z altura (m).
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export {THREE};
export const P=(x,y,z)=>new THREE.Vector3(x,z,-y);
const LMK=8;
const get=async(u,type,on)=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);if(!on||!r.body)return r[type]();
  const rd=r.body.getReader(),c=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;c.push(value);n+=value.length;on(n)}return type==="json"?JSON.parse(await new Blob(c).text()):new Blob(c)[type]()};
import {posproceso} from './luz3d.js';
export async function crear(canvas,{alConteo=()=>{},antialias=true,preserve=false,calidad=2}={}){
  const renderer=new THREE.WebGLRenderer({canvas,antialias,preserveDrawingBuffer:preserve});
  renderer.toneMapping=THREE.NeutralToneMapping;
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(70,16/9,.06,300);
  const [D,glb,lmB]=await Promise.all([get('datos.json','json'),get('casa.json','json',alConteo),get('luz.jpg','blob')]);
  let M;
  const tex=async(src)=>{const t=await new THREE.TextureLoader().loadAsync(src);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;return t};
  const luz=async b=>{const lm=await tex(URL.createObjectURL(b));lm.channel=1;lm.generateMipmaps=false;lm.minFilter=THREE.LinearFilter;return lm},lm=await luz(lmB);
  // cada acabado: relieve, fuerza del relieve, rugosidad (null = la de la foto), reflejo de frente
  const AC={muro:['pintura',.5,null,.03],murocrema:['pintura',.5,null,.03],cielo:['estuco',.5,null,.02],fachada:['rustico',1,null,.02],frente:['estuco',1,.85,.02],crema:['pintura',.25,.45],blanco:['pintura',.2,.4],marcob:[0,0,.32],marco:[0,0,.35],bronce:[0,0,.4],marfil:[0,0,.4],negro:[0,0,.35],zocalo:[0,0,.4],
    metal:[0,0,.22,.55],aluminio:['pintura',.12,.33,.055],acero:[0,0,.27,.55],carro:[0,0,.08,.06],autot:[0,0,.08,.06],vidrio_osc:[0,0,.05,.08],faro:[0,0,.05,.08],maceta:['rustico',.5,.6],liston:['caoba',1,.75,.02],alfombra:['felpa',1,.97,.0],calle:['asfalto',1.2,.9],techo:['estuco',1,.9],vecino:['rustico',1,.95],lampara:[0,0,1,0],corte:[0,0,1,0],planta:[0,0,.6],flor:[0,0,.6],llanta:[0,0,.7],linea:['asfalto',1,.9],arte:[0,0,.3],cesped:['cesped',1,1,0]},TX={alfombra:'felpa',calle:'asfalto'};
  const T={},rel=k=>`rel/${k}`,falla={},texturas=D=>Promise.all([...new Set(Object.entries(D.mat).flatMap(([k,m])=>{const t=TX[k]||m[1],r=k in AC?AC[k][0]:t;return[t,r&&r!=='auto'&&rel(r)]}).filter(k=>k&&!T[k]&&!falla[k]))].map(async k=>{const t=await tex(`tex/${k}.jpg`).catch(e=>{if(!k.startsWith('rel/'))throw e;falla[k]=1});if(!t)return;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(k.startsWith('rel/'))t.colorSpace=THREE.NoColorSpace;T[k]=t}));await texturas(D);
  // reflejo real en los pisos pulidos: se dibuja la casa en espejo bajo el piso donde está la cámara
  const RT=new THREE.WebGLRenderTarget(768,768,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
  const U={tR:{value:RT.texture},mR:{value:new THREE.Matrix4()},hR:{value:-99}},vc=new THREE.PerspectiveCamera(),clip=new THREE.Plane(new THREE.Vector3(0,1,0),0);
  const nada=new THREE.CubeTexture(),vacia=new THREE.Texture(),CR=new THREE.WebGLCubeRenderTarget(256,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter}),CC=new THREE.CubeCamera(.08,200,CR),E={eC:{value:nada},kE:{value:1},kP:{value:1}};let eK='',version=0;scene.add(CC);
  {const c=document.createElement('canvas');c.width=c.height=1;nada.images=Array(6).fill(c);nada.needsUpdate=true;vacia.image=c;vacia.needsUpdate=true}
  // superficie fisica: la luz calculada de la casa + relieve, rugosidad y reflejo segun el angulo
  const fisico=(m,k,tx,piso)=>{const a=AC[k]||[tx,1,null],rt=T[rel(a[0]||'')],f0=a[3]??.04,rg=a[2]??(rt?-1:.6),metal=f0>.3;
    m.onBeforeCompile=q=>{Object.assign(q.uniforms,U,E,{tN:{value:rt||null}});
    q.vertexShader=q.vertexShader.replace('#include <common>',`#include <common>
varying vec3 vW,vN,vL;varying vec2 vU;uniform samplerCube eC;`).replace('#include <project_vertex>',`#include <project_vertex>
{vec4 w=vec4(transformed,1.);vec3 n=normal;
#ifdef USE_INSTANCING
w=instanceMatrix*w;n=mat3(instanceMatrix)*n;
#endif
vW=(modelMatrix*w).xyz;vN=mat3(modelMatrix)*n;vU=uv;
// de donde viene la luz en este ambiente
vec3 a=vec3(0.);float s=1e-3;for(int i=0;i<3;i++){vec3 e=vec3(i==0,i==1,i==2);float p=min(dot(textureLod(eC,e,6.).rgb,vec3(.333)),6.),g=min(dot(textureLod(eC,-e,6.).rgb,vec3(.333)),6.);a+=e*(p-g);s+=p+g;}vL=a/s*2.2;}`);
    q.fragmentShader=q.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vW,vN,vL;varying vec2 vU;uniform samplerCube eC;uniform float kE,kP;uniform sampler2D tN,tR;uniform mat4 mR;uniform float hR;
float hh(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float nn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}`).replace('#include <opaque_fragment>',`if(kE>.5){vec3 N=normalize(vN),V=normalize(vW-cameraPosition);if(dot(N,V)>0.)N=-N;vec3 Q=N;float rg=${rg<0?'.6':rg.toFixed(3)};
float m1=nn(vW*1.3),m2=nn(vW*7.);
${rt?`{vec3 t=texture2D(tN,vU).rgb;vec2 s=(t.xy*2.-1.-.004)*${(a[1]*1.1).toFixed(2)};${rg<0?'rg=t.z;':''}vec3 dx=dFdx(vW),dy=dFdy(vW);vec2 ux=dFdx(vU),uy=dFdy(vU);float dt=ux.x*uy.y-uy.x*ux.y;vec3 A=(dx*uy.y-dy*ux.y)*sign(dt),B=(dy*ux.x-dx*uy.x)*sign(dt);float la=length(A),lb=length(B);if(la>0.&&lb>0.)Q=normalize(N+A/la*s.x+B/lb*s.y);}`:''}
rg=clamp(rg*(.88+.24*m2),.03,1.);
float lu=dot(outgoingLight,vec3(.3,.6,.1))/max(dot(diffuseColor.rgb,vec3(.3,.6,.1)),.02);
outgoingLight*=(1.+clamp(dot(Q-N,vL)*1.5,-.55,.9))*(.95+.07*m1+.03*m2);
vec3 R=reflect(V,Q);if(dot(R,N)<0.)R-=2.*dot(R,N)*N;float nv=clamp(-dot(Q,V),0.,1.),lod=clamp(8.*rg*(1.7-.7*rg)-.6,0.,7.);vec3 e=min(textureLod(eC,R,lod).rgb,vec3(6.));
float g=1.-rg,F=${f0.toFixed(3)}+max(g*g-${f0.toFixed(3)},0.)*pow(1.-nv,5.);
${piso?`if(abs(vW.y-hR)<.02){vec4 q=mR*vec4(vW,1.);vec2 z=q.xy/q.w+(Q-N).xz*.10;e=min(texture2D(tR,z,rg*5.5).rgb,vec3(3.));F=mix(F,.075+.6*pow(1.-nv,3.),${piso.toFixed(2)});}`:''}
F*=${metal?'1.':'mix(.25,1.,smoothstep(.02,.45,lu))'};
outgoingLight=mix(outgoingLight,e${metal?'*(diffuseColor.rgb*1.5)':''},F);}
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'f'+[a,!!rt,piso]};
  const entorno=()=>{const p=camera.position,d=p.x>-.1&&p.x<7.4&&-p.z>-3.4&&-p.z<14.9&&p.y<7.3,k=(d?[p.x,p.y,p.z].map(v=>Math.round(v/1.2)):'fuera')+'|'+version;
    if(k===eK)return;eK=k;if(d)CC.position.copy(p);else CC.position.set(3.3,1.8,8);E.eC.value=nada;U.tR.value=vacia;U.hR.value=-99;cielo.position.copy(CC.position);const kp=E.kP.value;E.kP.value=1;CC.update(renderer,scene);E.kP.value=kp;cielo.position.copy(camera.position);U.tR.value=RT.texture;E.eC.value=CR.texture};
  // hojas y pasto: se siembran sobre las copas y el césped, con la luz ya calculada de cada punto
  const siembra=(n,M)=>{const L=[];n.traverse(o=>{if(o.isMesh&&(o.material===M.planta||o.material===M.cesped))L.push(o)});
    for(const o of L){const pasto=o.material===M.cesped,g=o.geometry,x=g.index.array,A=g.attributes,T=[],v=[0,1,2].map(()=>new THREE.Vector3()),nn=new THREE.Vector3();let s=0,sd=7;const r=()=>(sd=(sd*16807)%2147483647)/2147483647;
      for(let i=0;i<x.length;i+=3){v.forEach((q,j)=>q.fromBufferAttribute(A.position,x[i+j]));const e=v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0]));if(pasto&&e.y<e.length()*.9)continue;s+=e.length()/2;T.push([s,i])}
      if(!s)continue;const N=Math.round(Math.min(pasto?14000:11000,s*(pasto?2600:1500))),lh=pasto?.055:Math.min(.13,Math.max(.07,Math.sqrt(s/N)*2.6)),h=new THREE.BufferGeometry();
      h.setAttribute('position',new THREE.Float32BufferAttribute(pasto?[-.05,0,0,.05,0,0,0,1,.25]:[0,0,0,.27,.09,.45,0,0,.5,-.27,.09,.45,0,0,1],3));h.setIndex(pasto?[0,1,2]:[0,1,2,1,4,2,0,2,3,2,4,3]);
      const uv=new Float32Array(N*2),m=new THREE.InstancedMesh(h,M[pasto?'brizna':'hoja'],N),w=new THREE.Matrix4(),d=new THREE.Vector3(),c=new THREE.Color(),q=new THREE.Quaternion(),z=new THREE.Vector3(0,0,1);
      for(let k=0;k<N;k++){const a=r()*s;let i0=0,i1=T.length-1;while(i0<i1){const i=i0+i1>>1;if(T[i][0]<a)i0=i+1;else i1=i}const i=T[i0][1];let b=r(),e=r();if(b+e>1){b=1-b;e=1-e}d.set(0,0,0);nn.set(0,0,0);
        [1-b-e,b,e].forEach((t,j)=>{const y=x[i+j];d.addScaledVector(v[0].fromBufferAttribute(A.position,y),t);nn.addScaledVector(v[0].fromBufferAttribute(A.normal,y),t);uv[2*k]+=t*A.uv1.getX(y);uv[2*k+1]+=t*A.uv1.getY(y)});
        const ta=lh*(.6+.8*r());if(pasto)q.setFromAxisAngle(v[0].set(0,1,0),r()*6.28);else{nn.normalize();d.addScaledVector(nn,-.35*lh*r());nn.add(v[0].set(r()-.5,r()-.35,r()-.5).multiplyScalar(1.9)).normalize();q.setFromUnitVectors(z,nn)}
        m.setMatrixAt(k,w.compose(d,q,v[1].set(ta,ta,ta)));const lu=(pasto?.6:.5+.3*nn.y)+.6*r();m.setColorAt(k,c.setRGB(lu*(.8+.5*r()),lu,lu*(.7+.3*r())))}
      h.setAttribute('uv1',new THREE.InstancedBufferAttribute(uv,2));m.frustumCulled=false;o.add(m)}
    if(L.length)M.hoja.color.setRGB(.075,.17,.04);M.planta.color.copy(M.hoja.color).multiplyScalar(.4)};
  const espejo=()=>{const c=camera,h=[0,2.4,4.8].find(h=>c.position.y-h>.3&&c.position.y-h<2.3);const p=c.position,dentro=p.x>-.1&&p.x<7.4&&-p.z>-3.4&&-p.z<14.9;
    if(h===undefined||!dentro){U.hR.value=-99;return}
    U.hR.value=-99;const f=new THREE.Vector3(0,0,-1).applyQuaternion(c.quaternion),u=new THREE.Vector3(0,1,0).applyQuaternion(c.quaternion);
    vc.fov=c.fov;vc.aspect=c.aspect;vc.near=c.near;vc.far=c.far;vc.updateProjectionMatrix();vc.position.set(p.x,2*h-p.y,p.z);vc.up.set(u.x,-u.y,u.z);vc.lookAt(p.x+f.x,2*h-p.y-f.y,p.z+f.z);vc.updateMatrixWorld();
    U.mR.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse);
    U.tR.value=vacia;clip.constant=-(h+.01);renderer.clippingPlanes=[clip];renderer.setRenderTarget(RT);renderer.clear();renderer.render(scene,vc);renderer.setRenderTarget(null);renderer.clippingPlanes=[];U.tR.value=RT.texture;U.hR.value=h};
  const mats=(D,lm)=>{const M={};for(const[k,[c,t0,,propio,brillo]]of Object.entries(D.mat)){const t=TX[k]||t0;
    const m=new THREE.MeshBasicMaterial({map:t?T[t]:null,lightMap:lm,lightMapIntensity:LMK*Math.PI});
    if(propio)m.color.setRGB(1,1,1);else m.color.setRGB(...c.map(v=>v*(t?1.2:1)));
    if(k==='lampara'){m.lightMap=null;m.color.setRGB(3,2.7,2.2)} if(k==='corte'){m.lightMap=null;m.color.setRGB(.03,.05,.07)}
    if(k==='cortina')m.side=THREE.DoubleSide;if(!['lampara','corte','cesped','planta'].includes(k))fisico(m,k,t,brillo);M[k]=m}for(const[a,b]of[['hoja','planta'],['brizna','cesped']])M[a]=new THREE.MeshBasicMaterial({color:new THREE.Color(...D.mat[b][0]).multiplyScalar(1.2),lightMap:lm,lightMapIntensity:LMK*Math.PI,side:THREE.DoubleSide});return M};M=mats(D,lm);
  const abre=async glb=>(await new GLTFLoader().parseAsync(await new Response(new Blob([Uint8Array.from(atob(glb.gz),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),'')).scene,G={},pinta=(n,M)=>n.traverse(o=>{if(o.isMesh)o.material=M[o.material.name]||M.muro});
  const sc0=await abre(glb);
  for(const n of[...sc0.children]){G[n.name]=new THREE.Group();G[n.name].add(n);scene.add(G[n.name]);pinta(n,M)}for(const k in G)siembra(G[k],M);
  const vid=new THREE.ShaderMaterial({uniforms:E,transparent:true,depthWrite:false,side:THREE.DoubleSide,
    vertexShader:'varying vec3 n,v;void main(){vec4 p=modelMatrix*vec4(position,1.);n=normal;v=p.xyz-cameraPosition;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader:'uniform samplerCube eC;varying vec3 n,v;void main(){vec3 N=normalize(n),V=normalize(v);if(dot(N,V)>0.)N=-N;float f=.08+.8*pow(1.-abs(dot(N,V)),4.);vec3 e=min(textureLod(eC,reflect(V,N),.5).rgb,vec3(3.));gl_FragColor=vec4(mix(vec3(.42,.56,.60),e,f/(f+.05)),f+.05);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'});
  const vidrios=(D,en)=>{for(const[l,q]of D.glass){if(!en(l))continue;const b=new THREE.BufferGeometry().setFromPoints(q.map(p=>P(...p)));b.setIndex([0,1,2,0,2,3]);b.computeVertexNormals();en(l).add(new THREE.Mesh(b,vid))}};
  // velos: tela blanca translúcida con pliegues
  const velo=new THREE.ShaderMaterial({uniforms:E,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float kP;varying vec2 q;void main(){float w=.5+.5*sin(q.x*52.+sin(q.x*9.)*2.);float b=smoothstep(.75,1.,sin(q.y*26.));gl_FragColor=vec4(vec3(.90+.08*w),.34+.2*w+.10*b);if(kP>.5)gl_FragColor.rgb=pow(gl_FragColor.rgb,vec3(2.2))*1.05;}'});
  const velos=(D,en)=>{for(const[l,a,b,c,z0,z1,eje]of D.velo){if(!en(l))continue;const g=new THREE.BufferGeometry(),v=[],uv=[],ix=[],n=Math.ceil((b-a)*24);for(let i=0;i<=n;i++){const u=a+(b-a)*i/n,o=c+.02*Math.sin((u-a)*52);for(const z of[z0,z1]){const p=eje==='x'?P(u,o,z):P(o,u,z);v.push(p.x,p.y,p.z);uv.push(u-a,z-z0)}if(i<n)ix.push(2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3)}
    g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);const m=new THREE.Mesh(g,velo);m.renderOrder=2;en(l).add(m)}};
  const pone=(D,en)=>{vidrios(D,en);velos(D,en)};pone(D,l=>G['L'+(l+1)]);G.TECHO=new THREE.Group();scene.add(G.TECHO);
  const tC=await tex('tex/cielo.jpg');tC.wrapS=THREE.RepeatWrapping;tC.generateMipmaps=false;tC.minFilter=THREE.LinearFilter;
  const SOL=new THREE.Vector3(.381,.695,.610).normalize(),UC={tC:{value:tC},sol:{value:SOL},kP:E.kP};
  const cielo=new THREE.Mesh(new THREE.SphereGeometry(100,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:UC,
    vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec3 p;uniform sampler2D tC;uniform vec3 sol;uniform float kP;void main(){vec3 d=normalize(p);float a=(atan(d.z,d.x)-atan(sol.z,sol.x))/6.28318+.5947,v=acos(clamp(max(d.y,.004),-1.,1.))/1.5708;
      vec3 c=textureLod(tC,vec2(a,v),0.).rgb;c=1.75*pow(c*3.,vec3(.62))*vec3(.74,.98,1.10);float s=max(dot(d,sol),0.);c+=vec3(1.,.9,.72)*(40.*smoothstep(.9993,.9997,s)+.8*pow(s,500.)+.18*pow(s,24.));
      c=mix(c,vec3(1.1,1.25,1.4),.45*(1.-smoothstep(0.,.18,d.y)));gl_FragColor=vec4(kP>.5?c:pow(min(c,1.),vec3(1./2.2)),1.);}`}));cielo.renderOrder=-1;scene.add(cielo);
  const ver=(...on)=>{for(const k in G)G[k].visible=on.length===0||on.includes(k)||(k==='TECHO'&&on.includes('L2'))};
  const mirar=(p,t,fov)=>{camera.position.copy(P(...p));camera.lookAt(P(...t));if(fov&&camera.fov!==fov){camera.fov=fov;camera.updateProjectionMatrix()}};
  const pos=posproceso(THREE,renderer,SOL,calidad);pos.ventanas(D);
  // propuesta: otra version de los pisos que cambian, se alterna con la original
  const Ga={},Gb={};let Db;const api={propuesta:async on=>{
    if(on&&!Db){const[d,g,l]=await Promise.all([get('propuesta/datos.json','json'),get('propuesta/casa.json','json'),get('propuesta/luz.jpg','blob')]);await texturas(d);const m=mats(d,await luz(l));
      for(const n of[...(await abre(g)).children]){const b=new THREE.Group();b.add(n);pinta(n,m);siembra(b,m);b.visible=false;scene.add(b);Gb[n.name]=b;Ga[n.name]=G[n.name]}
      pone(d,l=>Gb[l===3?'ROOF':'L'+(l+1)]);
      const opal=o=>new THREE.MeshBasicMaterial({color:new THREE.Color(.80,.84,.85),transparent:o<1,opacity:o,side:THREE.DoubleSide});
      const sat=new THREE.ShaderMaterial({vertexShader:'varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',fragmentShader:'varying vec3 p;void main(){vec3 d=normalize(p-cameraPosition);float s=smoothstep(.0,1.9,p.y),b=smoothstep(.25,.8,sin((p.x+p.y*.55-d.x*2.)*1.7)*.5+.5);gl_FragColor=vec4(mix(vec3(.50,.60,.62),vec3(.74,.84,.86),s)+.05*b,1.);}'});const op={L1:opal(1),L1e:new THREE.ShaderMaterial({side:THREE.DoubleSide,vertexShader:'varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',fragmentShader:'varying vec3 p;void main(){float q=p.z/.028,a=1.-smoothstep(.15,.6,fwidth(q)),r=cos(6.2832*q),d=normalize(p-cameraPosition).z;float s=smoothstep(.0,2.1,p.y),b=.5+.5*sin((p.z*1.6+p.y*.35+d*2.2)*2.);gl_FragColor=vec4(mix(vec3(.74,.73,.68),vec3(.90,.885,.83),s)+.045*b+a*(.05*r-.02+.05*pow(max(r,0.),12.)),1.);}'}),L2:opal(.93),ROOF:opal(.9),TECHO:opal(.88)};for(const[k,q]of d.opal){const b=new THREE.BufferGeometry().setFromPoints(q.map(p=>P(...p)));b.setIndex([0,1,2,0,2,3]);const m=new THREE.Mesh(b,op[k]);m.renderOrder=1;Gb[k.replace('e','')].add(m);if(k==='L1'){m.material=m.material.clone();m.material.side=THREE.BackSide;Gb[k].add(new THREE.Mesh(b,sat))}}Db=d}
    if(!Db)return;for(const k in Gb){const v=G[k].visible;G[k].visible=false;G[k]=on?Gb[k]:Ga[k];G[k].visible=v}version++;pos.ventanas(on?Db:D);api.solidos=on?Db.solid:D.solid}};
  return Object.assign(api,{reflejos:on=>{E.kE.value=on?1:0},renderer,scene,camera,G,ver,mirar,solidos:D.solid,pos,calidad:n=>{pos.nivel=n},render:()=>{cielo.position.copy(camera.position);const p=camera.position,h=p.x>-.1&&p.x<7.4&&p.y<7.2?Math.min(1,Math.max(0,(-p.z+1.6)/2.4))*(-p.z<15?1:0):0,ex=.64+.9*h,con=E.kE.value&&pos.nivel>0;renderer.toneMappingExposure=ex;E.kP.value=con?1:0;entorno();espejo();if(con)pos.render(scene,camera,ex,h);else renderer.render(scene,camera)}})
}
// ---- recorrido: cada tramo [titulo, piso, segundos, [ [t 0..1, posicion, punto que mira] ... ], opciones]
const A=2.4,B=4.8,e=1.5;
export const TOUR=[
['Casa Calvo Sur','Según los planos V3, con los materiales actuales',9,[[0,[-1.8,-11.6,5.2],[3.2,0,3.4]],[.5,[3.0,-11.8,2.6],[3.4,0,3.5]],[1,[8.2,-10.4,3.6],[3.4,0,3.4]]],{fov:58}],
['Piso 1','Sala, comedor, cocina y habitación independiente',7,[[0,[16,3,14.5],[3.3,6.3,.6]],[1,[13,14.5,14.5],[3.3,6.3,.6]]],{fov:42,ver:['L1','SITE']}],
['Piso 2','Alcobas, estudio y taller',7,[[0,[16,1.5,17],[3.3,6.6,2.8]],[1,[13.5,13.5,17],[3.3,6.6,2.8]]],{fov:42,ver:['L1','L2','SITE']}],
['Piso 3','Dos apartamentos',7,[[0,[16,1.5,19.5],[3.5,6.6,5.2]],[1,[13.5,13.5,19.5],[3.5,6.6,5.2]]],{fov:42,ver:['L1','L2','L3','SITE']}],
['Entrada y sala','Piso 1',13,[[0,[5.75,-.95,e],[3.0,.6,1.5]],[.2,[3.5,-.85,e],[3.0,1.5,1.3]],[.36,[3.08,.5,e],[2.3,3,1.0]],[.55,[2.95,1.7,e],[1.0,2.3,.8]],[.72,[2.95,3.4,e],[.9,2.0,.7]],[.85,[2.95,5.2,e],[2.4,8,1.0]],[1,[2.95,6.8,e],[1.6,9,.8]]]],
['Comedor y cocina','Piso 1',10,[[0,[2.95,6.8,e],[1.6,9,.8]],[.35,[2.85,9.2,e],[1.7,11.4,1.2]],[.65,[1.95,10.9,e],[1.5,13.6,1.1]],[.85,[1.9,12.0,e],[1.0,14.3,1.0]],[1,[1.9,12.4,e],[2.8,13.6,1.3]]]],
['Escalera y alcoba','Piso 2',14,[[0,[3.0,4.4,e],[1.4,5.6,1.5]],[.12,[2.45,5.72,e+.08],[.9,5.7,2.1]],[.26,[1.2,5.72,e+.72],[.5,5.0,2.4]],[.36,[.62,5.2,e+1.2],[2.2,4.5,3.1]],[.45,[1.2,4.72,e+1.65],[3.4,4.9,3.6]],[.58,[2.35,4.72,e+2.35],[3.3,4.3,3.8]],[.7,[2.9,4.4,A+e],[2.8,3,3.7]],[.84,[2.78,3.1,A+e],[2.0,.6,3.4]],[1,[2.9,1.95,A+e],[1.2,.3,3.1]]]],
['Estudio','Piso 2',7,[[0,[3.2,3.85,A+e],[5,3.4,3.6]],[.45,[4.5,3.6,A+e],[5.3,.6,3.4]],[1,[4.9,3.3,A+e],[5.2,-.6,3.4]]]],
['Alcoba principal','Piso 2',10,[[0,[3.05,5.9,A+e],[3.1,8,3.7]],[.35,[3.08,7.7,A+e],[4.2,9.8,3.2]],[.65,[3.2,8.8,A+e],[5.4,9.9,3.1]],[1,[3.25,10.4,A+e],[5.7,8.9,3.3]]]],
['Baño principal','Piso 2',5,[[0,[5.85,10.7,A+e],[5.7,13.4,3.3]],[1,[5.75,11.75,A+e],[5.4,13.5,3.0]]]],
['Taller','Piso 2',8,[[0,[3.0,7.05,A+e],[1.6,7.4,3.6]],[.35,[1.9,7.1,A+e],[1.3,9.4,3.3]],[1,[1.85,9.2,A+e],[1.35,14,3.4]]]],
['Acceso independiente','Escalera nueva a los pisos 2 y 3',19,[[0,[4.3,-1.0,e],[5.0,2,1.4]],[.1,[4.9,-.6,e],[5.0,3,1.3]],[.22,[5.0,2.4,e],[5.6,5,1.5]],[.27,[5.1,3.5,e],[5.8,6,1.7]],[.32,[5.86,4.4,e],[5.86,7.5,2.0]],[.38,[5.86,5.55,e+.12],[5.86,7.6,2.4]],[.46,[5.86,6.85,e+.85],[5.4,7.6,2.7]],[.52,[5.42,7.27,e+1.2],[5.0,6.5,3.0]],[.57,[5.04,6.8,e+1.6],[5.0,5,3.5]],[.65,[5.02,5.45,e+2.36],[5.3,4.6,3.8]],[.7,[5.42,5.05,A+e],[5.9,6.5,4.0]],[.75,[5.78,5.6,A+e+.15],[5.75,7.6,4.7]],[.82,[5.76,6.85,A+e+.9],[5.2,7.6,5.2]],[.87,[5.32,7.27,A+e+1.25],[4.9,6.5,5.4]],[.92,[4.95,6.75,A+e+1.7],[4.9,5.2,6.0]],[1,[4.92,5.75,B+e-.1],[4.1,4.9,6.1]]]],
['Apartamento del frente','Piso 3',15,[[0,[4.05,5.3,B+e],[4.05,3,6.1]],[.2,[4.05,4.1,B+e],[4.6,2,5.8]],[.42,[4.0,3.2,B+e],[6.4,2.0,5.6]],[.6,[3.6,3.0,B+e],[3.4,.0,5.9]],[.78,[2.75,2.6,B+e],[1.2,-.2,5.7]],[.88,[3.3,2.5,B+e],[4.8,.6,5.9]],[1,[4.7,2.1,B+e],[5.7,-3,5.7]]]],
['Habitaciones','Piso 3, apartamento del frente',9,[[0,[2.85,3.4,B+e],[2.85,7,6.1]],[.55,[2.88,7.4,B+e],[2.9,10,5.9]],[1,[3.05,9.1,B+e],[1.4,10.6,5.5]]]],
['Apartamento de atrás','Piso 3',14,[[0,[4.05,5.6,B+e],[4.05,8,6.1]],[.18,[4.07,7.2,B+e],[5.6,10,5.8]],[.42,[4.9,8.3,B+e],[6.5,10.4,5.7]],[.62,[5.1,9.6,B+e],[4.6,12,6.1]],[.78,[4.4,11.6,B+e],[2.6,12.0,6.0]],[1,[3.1,11.85,B+e],[1.2,13.4,5.4]]]],
['Baño del apartamento','Piso 3',5,[[0,[5.5,11.75,B+e],[5.7,14,5.9]],[1,[5.5,12.9,B+e],[6.15,14.3,5.5]]]],
['Casa Calvo Sur','Boceto con las medidas de los planos V3',8,[[0,[10.5,-8.5,10.5],[3.4,4,3]],[1,[-3.6,-10.2,8.2],[3.4,3,3]]],{fov:55}],
];
export const DUR=TOUR.reduce((a,s)=>a+s[2],0);
const her=(a,b,c,d,ta,tb,tc,td,t)=>{const h=tc-tb,u=(t-tb)/h,m1=tb===ta?0:(c-a)/(tc-ta)*h,m2=td===tc?0:(d-b)/(td-tb)*h,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*b+(u3-2*u2+u)*m1+(-2*u3+3*u2)*c+(u3-u2)*m2};
export function tourEn(casa,t){
  t=Math.max(0,Math.min(DUR-1e-4,t));let i=0,s=0;while(t>=s+TOUR[i][2]){s+=TOUR[i][2];i++}
  const[ti,su,d,K,o={}]=TOUR[i],u=(t-s)/d;let j=0;while(j<K.length-2&&u>K[j+1][0])j++;
  const k=[K[Math.max(j-1,0)],K[j],K[j+1],K[Math.min(j+2,K.length-1)]];
  const v=c=>[0,1,2].map(a=>her(...k.map(q=>q[c][a]),...k.map(q=>q[0]),u));
  casa.ver(...(o.ver||[]));casa.mirar(v(1),v(2),o.fov||74);
  const f=.35,l=t-s,contiguo=i===5,previo=i===4;
  const neg=Math.max(contiguo?0:1-l/f,previo?0:1-(d-l)/f,0);
  return{i,titulo:ti,sub:su,negro:Math.min(1,neg),dentro:l}
}
