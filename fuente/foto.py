"""Imagenes con calculo fisico de luz (Cycles).
uso: python3 foto.py CARPETA_MODELO ACTIVOS TEXTURAS SALIDA VISTA [ANCHO ALTO MUESTRAS]
CARPETA_MODELO: salida de construir.py (casa.blend y datos.json). ACTIVOS: fuente/auto (ver ORIGEN.txt)."""
import bpy,bmesh,sys,json,math,random,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vehiculos import auto,moto
import numpy as np
from mathutils import Vector,Matrix
D,ACT,TEX,OUT,VISTA=sys.argv[1:6]; W,H,SP=[int(v) for v in(sys.argv[6:9] or(960,640,48))]
# nombre: camara, punto, focal mm (sensor 36), exposicion, corrimiento vertical
V={
'fachada':((.2,-12.6,1.65),(3.5,0,1.65),25,-.45,.13),
'frente':((2.2,-13.2,1.65),(3.4,0,1.65),27,-.45,.15),
'porton':((2.0,-7.4,1.6),(3.5,-3.4,1.6),24,-.45,.02),
'parqueadero':((5.95,-.32,1.55),(1.6,-2.75,1.55),17,1.1,-.03),
'depositos':((5.1,4.35,1.5),(4.95,.3,1.5),19,1.0,-.03),
'sala':((2.95,4.0,1.45),(1.0,.3,1.45),19,.9,-.05),
'comedor':((2.95,7.3,1.5),(1.55,11.6,1.3),19,.9,-.03),
'puerta_patio':((1.1,12.0,1.5),(3.4,11.3,1.15),18,1.1,-.03),
'escalera':((4.75,5.3,6.35),(5.9,7.2,6.75),15,1.0,.06),
'escalera1':((3.2,2.0,1.55),(1.3,5.2,1.25),17,1.0,0),
'alcoba2':((.55,2.85,3.95),(2.7,.3,3.0),18,1.0,0),
'estudio2':((4.3,3.7,3.95),(5.8,.4,3.0),18,1.0,0),
'principal2':((3.0,8.4,3.95),(5.2,10.6,2.95),18,1.0,0),
'pasillo2':((2.95,7.2,3.95),(2.9,3.2,3.2),18,1.0,0),
'guardaescobas':((4.6,2.6,3.1),(6.5,3.6,2.45),30,1.0,0),
'paneles':((.75,1.5,1.5),(3.6,3.6,1.15),18,1.0,0),
'paneles_der':((5.1,4.35,1.5),(3.75,2.75,1.1),18,1.0,0),
'patio':((3.27,11.35,1.5),(3.27,14.3,1.5),19,1.0,.02),
'patio_loft':((4.1,12.25,1.55),(4.5,14.3,1.35),15,1.0,.02),
'bano2':((4.05,7.2,4.0),(4.1,4.5,3.7),16,1.2,-.05),
'bano2_puerta':((2.75,7.0,3.9),(3.7,5.7,3.7),18,1.0,-.03),
'piso3_sala':((4.9,2.4,6.3),(3.3,5.2,6.2),18,.8,-.03),
'loft':((4.42,7.85,1.5),(5.15,11.9,1.3),17,1.0,-.05),
'loft_cama':((4.45,11.3,1.5),(5.35,8.0,1.2),17,1.0,-.05),
'apto3_sala':((3.85,3.6,6.25),(6.1,-.6,6.25),18,.7,-.04),
'cuarto2':((2.2,4.8,6.3),(.5,6.6,6.3),17,1.0,-.06)}
random.seed(3); rng=np.random.default_rng(3)
bpy.ops.wm.open_mainfile(filepath=f'{D}/casa.blend'); sc=bpy.context.scene; dat=json.load(open(f'{D}/datos.json')); MAT=dat['mat']
cam_,obj_,foc,ex,shy=V[VISTA]; dentro=cam_[1]>-3.4
for o in list(bpy.data.objects):
    if o.name.startswith('opal') or(o.type=='LIGHT' and o.data.type=='SUN'): bpy.data.objects.remove(o)
# ---------- materiales: rugosidad, brillo de barniz, relieve (m)
R={'muro':(.75,0,.0006),'murocrema':(.75,0,.0006),'cielo':(.85,0,.0006),'fachada':(.85,0,.002),'estriada':(.85,0,.010),'arenisca':(.8,0,.003),'bloque':(.75,0,.005),'piedra':(.85,0,.008),
'granito':(.16,0,0),'listones':(.32,.2,.0006),'robleclaro':(.38,.08,.0008),'robleoscuro':(.4,.1,.0006),'bronce':(.42,0,0),'marfil':(.4,0,0),'frente':(.88,0,.0012),'liston':(.5,.05,.0006),'cieloraso':(.45,0,.003),'ceramica':(.25,.2,.001),'ocre':(.25,.2,.001),'loseta':(.5,.1,.0022),'gres':(.6,0,.002),'marmol':(.12,0,0),'marmolb':(.12,0,0),'porcelana':(.12,0,.0004),
'azgris':(.12,0,.0008),'azoscuro':(.12,0,.0008),'azbeige':(.12,0,.0008),'azblanco':(.1,0,.0008),'cenefa':(.15,0,.0006),'veteado':(.15,0,.0004),'baldosa':(.35,0,.001),'deck':(.9,0,.002),'techo':(.9,0,.002),'acera':(.85,0,.006),'calle':(.88,0,.006),
'marco':(.35,0,0),'marcob':(.3,0,0),'puerta':(.38,.15,.0006),'roble':(.4,.15,.0006),'nogal':(.38,.2,.0006),'crema':(.5,0,0),'blanco':(.35,0,0),'negro':(.35,0,0),'roblegris':(.45,0,.0006),'tablagris':(.35,0,.0008),'meson':(.18,0,0),'gabinete':(.35,.1,.0006),
'teja':(.8,0,.004),'ladrillo':(.85,0,.006),'lampara':(.5,0,0),'maceta':(.75,0,0),'arte':(.4,0,0),'llanta':(.7,0,0),'faro':(.15,1,0),'vidrio_osc':(.04,0,0),'corte':(.8,0,0)}
OSC={'puerta':(.52,.42,.38),'teja':(.8,.72,.7),'loseta':(.75,.7,.7),'gres':(.8,.75,.72),'ceramica':(.8,.74,.7),'zocalo':(.8,.7,.7)}
TELA=('tela','tela2','azul','mostaza','terracota','cortina','sabana','alfombra')
for n,(col,tx,_,propio,br) in MAT.items():
    m=bpy.data.materials.get(n); 
    if not m: continue
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); I=b.inputs; r,coat,h=R.get(n,(.95,0,.0012) if n in TELA else(.8,0,.002)); I['Roughness'].default_value=r
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08
    if n in TELA: I['Sheen Weight'].default_value=.35; I['Sheen Roughness'].default_value=.5
    if n in('acero','metal'): I['Metallic'].default_value=1; I['Roughness'].default_value=.28
    N=lambda t,**k:(lambda q:[setattr(q,a,v) for a,v in k.items()] and q or q)(nt.nodes.new(t)); L=nt.links.new
    src=None
    if tx: # textura en metros reales (UV de construir.py)
        im=N('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{TEX}/{tx}.jpg',check_existing=True); im.interpolation='Cubic'; src=im.outputs[0]
        if n in OSC: # el tono de camara aclara las maderas rojizas: se devuelven a su color
            q=N('ShaderNodeVectorMath',operation='MULTIPLY'); L(src,q.inputs[0]); q.inputs[1].default_value=OSC[n]; src=q.outputs[0]
        if not propio:
            q=N('ShaderNodeVectorMath',operation='MULTIPLY'); L(src,q.inputs[0]); q.inputs[1].default_value=[v*(1.06 if n=='frente' else 1.2) for v in col]; src=q.outputs[0]
    geo=N('ShaderNodeNewGeometry')
    # variacion suave a gran escala: nada en la realidad tiene un color perfectamente parejo
    no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.7; no.inputs['Detail'].default_value=6; L(geo.outputs['Position'],no.inputs['Vector'])
    amt={'muro':.05,'murocrema':.05,'cielo':.03,'calle':.35,'acera':.3,'piedra':.28,'estriada':.22,'loseta':.25,'gres':.25,'teja':.45,'bloque':.12,'marcob':.03,'blanco':.03}.get(n,.1)
    mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-amt; mr.inputs['To Max'].default_value=1+amt*.3; L(no.outputs[0],mr.inputs['Value'])
    mu=N('ShaderNodeVectorMath',operation='SCALE'); L(mr.outputs[0],mu.inputs['Scale'])
    if src: L(src,mu.inputs[0])
    else: mu.inputs[0].default_value=col
    L(mu.outputs[0],I['Base Color'])
    # rugosidad con huellas leves
    ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=6; ns.inputs['Detail'].default_value=5; L(geo.outputs['Position'],ns.inputs['Vector']); m2=N('ShaderNodeMapRange'); m2.inputs['To Min'].default_value=r*.75; m2.inputs['To Max'].default_value=min(1,r*1.3); L(ns.outputs[0],m2.inputs['Value']); L(m2.outputs[0],I['Roughness'])
    bv=N('ShaderNodeBevel',samples=4); bv.inputs['Radius'].default_value=.004; nor=bv.outputs[0]
    if h:
        bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.8; bu.inputs['Distance'].default_value=h
        if src and tx:
            bw=N('ShaderNodeRGBToBW'); L(src,bw.inputs[0]); L(bw.outputs[0],bu.inputs['Height'])
        else:
            nf=N('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=90; nf.inputs['Detail'].default_value=4; L(geo.outputs['Position'],nf.inputs['Vector']); L(nf.outputs[0],bu.inputs['Height'])
        L(nor,bu.inputs['Normal']); nor=bu.outputs[0]
    L(nor,I['Normal'])
    if n=='lampara': I['Emission Strength'].default_value=12; I['Emission Color'].default_value=(1,.86,.68,1)
# ---------- vidrios, velos y laminas
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def sombra(nt,color):  # el vidrio deja pasar la luz del sol en vez de hacer sombra dura
    o=nt.nodes['Material Output']; sh=o.inputs[0].links[0].from_socket; lp=nt.nodes.new('ShaderNodeLightPath'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*color,1); mx=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(sh,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
vid,nt,b=mat('vidrio_real'); b.inputs['Roughness'].default_value=0; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.45; b.inputs['Base Color'].default_value=(.95,.98,.97,1); sombra(nt,(.9,.94,.93))
def satin(n,rug,mezcla,blanco=0):  # vidrio satinado: difunde lo que hay detras
    m,nt,b=mat(n); b.inputs['Roughness'].default_value=rug; b.inputs['Transmission Weight'].default_value=1; b.inputs['Base Color'].default_value=(.93,.97,.96,1); b.inputs['IOR'].default_value=1.45
    t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.90,.94,.93,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=mezcla; o=nt.nodes['Material Output']
    nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    if blanco:
        d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.86,.92,.92,1); m3=nt.nodes.new('ShaderNodeMixShader'); m3.inputs[0].default_value=blanco; nt.links.new(mx.outputs[0],m3.inputs[1]); nt.links.new(d.outputs[0],m3.inputs[2]); nt.links.new(m3.outputs[0],o.inputs[0])
    return m
sat=satin('satinado',.45,.45,.16 if dentro else .42); opa=satin('opalino',.5,.6)
vel,nt,b=mat('velo_real'); t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.92,.92,.9,1); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); a1=nt.nodes.new('ShaderNodeMixShader'); a1.inputs[0].default_value=.5; a2=nt.nodes.new('ShaderNodeMixShader'); a2.inputs[0].default_value=.38
b.inputs['Base Color'].default_value=(.92,.92,.9,1); b.inputs['Roughness'].default_value=1; nt.links.new(b.outputs[0],a1.inputs[1]); nt.links.new(t.outputs[0],a1.inputs[2]); nt.links.new(a1.outputs[0],a2.inputs[1]); nt.links.new(tr.outputs[0],a2.inputs[2]); nt.links.new(a2.outputs[0],nt.nodes['Material Output'].inputs[0])
def obj(n,vs,fs,m,suave=False):
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    if suave: me.shade_smooth()
    return o
def lamina(q,m,g):
    q=[Vector(p) for p in q]; n=(q[1]-q[0]).cross(q[2]-q[0]).normalized()*g/2
    obj('v',[p-n for p in q]+[p+n for p in q],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
for l,q in dat['glass']: lamina(q,vid,.006)
for k,q in dat.get('opal',[]):
    if k!='L1e': lamina(q,sat if k=='L1' else opa,.008); continue
    x,y0,z0=q[0]; y1=q[1][1]; z1=q[2][2]; n=int((y1-y0)/.028)*8  # vidrio acanalado: medias canas verticales de 28 mm
    pt=[(x+.007*abs(math.sin(math.pi*i/8)),y0+(y1-y0)*i/n) for i in range(n+1)]; pt+=[(x-.007*abs(math.sin(math.pi*i/8))-.003,y0+(y1-y0)*i/n) for i in range(n,-1,-1)]; m=len(pt)
    obj('v',[(a,b,z) for z in(z0,z1) for a,b in pt],[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],satin('acanalado',.22,.72))
for l,a,b_,c,z0,z1,eje in dat['velo']:
    n=int((b_-a)*70); vs=[]
    for i in range(n+1):
        u=a+(b_-a)*i/n; f=.022*math.sin((u-a)*52+1.2*math.sin(u*7))+.008*math.sin(u*131)
        for z,k in((z0,1.15),((z0+z1)/2,1),(z1,.8)): vs.append((u,c+f*k,z) if eje=='x' else(c+f*k,u,z))
    obj('velo',vs,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n) for j in(0,1)],vel,True)
# ---------- hojas y pasto en lugar de esferas y tapetes
def quita(o,cond):
    b=bmesh.new(); b.from_mesh(o.data); f=[f for f in b.faces if cond(f,o.data.materials[f.material_index].name)]; P=[(f.calc_center_median().copy(),f.normal.copy(),f.calc_area(),[v.co.copy() for v in f.verts]) for f in f]; bmesh.ops.delete(b,geom=f,context='FACES'); b.to_mesh(o.data); b.free(); return P
def hoja_mat(n,c):
    m,nt,b=mat(n); b.inputs['Roughness'].default_value=.42; b.inputs['Base Color'].default_value=(*c,1); t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(c[0]*1.9,c[1]*1.7,c[2]*.8,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; at=nt.nodes.new('ShaderNodeObjectInfo')
    nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
hm=[hoja_mat('hoja%d'%i,c) for i,c in enumerate(((.045,.11,.022),(.07,.15,.03),(.03,.08,.02)))]
gm=[hoja_mat('pasto%d'%i,c) for i,c in enumerate(((.07,.13,.025),(.10,.16,.035),(.13,.15,.05)))]
def siembra(caras,mats_,dens,tam,modo,cap=160000):
    if not caras: return
    A=np.array([c[2] for c in caras]); n=int(min(cap,A.sum()*dens)); idx=rng.choice(len(caras),n,p=A/A.sum()); vs=[[],[],[]]; fs=[[],[],[]]
    for i in idx:
        _,nn,_,co=caras[i]; k=rng.integers(1,len(co)-1); u,v=rng.random(2)
        if u+v>1: u,v=1-u,1-v
        p=co[0]+(co[k]-co[0])*u+(co[k+1]-co[0])*v; j=int(rng.integers(3)); B=len(vs[j]); s=tam*(.6+.8*rng.random())
        if modo=='pasto':
            an=rng.random()*6.28; d=Vector((math.cos(an),math.sin(an),0)); la=Vector((-d.y,d.x,0))*.0022; inc=d*s*.5*rng.random()
            vs[j]+=[p-la,p+la,p+inc*.4+la*.7+Vector((0,0,s*.6)),p+inc*.4-la*.7+Vector((0,0,s*.6)),p+inc+Vector((0,0,s))]; fs[j]+=[(B,B+1,B+2,B+3),(B+3,B+2,B+4)]
        else:
            p=p-nn*rng.random()**2*tam*2.2; d=(nn+Vector(rng.normal(0,.7,3))).normalized(); la=d.cross(Vector(rng.normal(0,1,3))).normalized()*s*.27; up=d.cross(la).normalized()*s*.1
            vs[j]+=[p,p+d*s*.45+la+up,p+d*s,p+d*s*.45-la+up,p+d*s*.45]; fs[j]+=[(B,B+1,B+4),(B+1,B+2,B+4),(B+2,B+3,B+4),(B+3,B,B+4)]
    for j in range(3): obj('hojas',vs[j],fs[j],mats_[j])
verde=[];arbol=[];pasto=[]
cerca=lambda p,d:(p-Vector(cam_)).length<d
for o in[o for o in bpy.data.objects if o.name in('L1','L2','L3','SITE','VEC','ROOF')]:
    for c in quita(o,lambda f,n:n=='planta'): (arbol if o.name in('SITE','VEC') else verde).append(c)
    if o.name in('SITE','VEC'): pasto+=[(c.calc_center_median(),c.normal.copy(),c.calc_area(),[v.co.copy() for v in c.verts]) for c in []]
o=bpy.data.objects['SITE']; b=bmesh.new(); b.from_mesh(o.data)
for f in b.faces:
    if o.data.materials[f.material_index].name=='cesped' and f.normal.z>.9 and cerca(f.calc_center_median(),16): pasto.append((None,f.normal.copy(),f.calc_area(),[v.co.copy() for v in f.verts]))
b.free()
siembra([c for c in verde if cerca(c[0],9)],hm,2600,.075,'hoja',120000); 
if not dentro: siembra(arbol,hm,900,.12,'hoja',150000); siembra(pasto,gm,9000,.055,'pasto',170000)
# ---------- carro real en el cupo (5,00 x 2,40 del DWG)
L1=bpy.data.objects['L1']
if VISTA in('fachada','frente','porton','parqueadero','depositos','sala'):
    quita(L1,lambda f,n:-3.2<f.calc_center_median().y<-1.05 and .6<f.calc_center_median().x<5.3 and(n in('carro','autot','llanta','faro','vidrio_osc','metal','negro') or(n in('blanco','marcob') and f.calc_center_median().z>.05)))
    auto(ACT,sc,Matrix.Translation((2.92,-2.11,.012)))
    quita(L1,lambda f,n:.32<f.calc_center_median().y<2.26 and 5.42<f.calc_center_median().x<6.22 and .012<f.calc_center_median().z<1.25 and n in('llanta','metal','faro','negro','blanco'))
    moto(sc,Matrix.Translation((5.84,1.3,.004))@Matrix.Rotation(math.pi/2,4,'Z'))
# ---------- cielo, sol y camara
wo=sc.world; nt=wo.node_tree; bg=nt.nodes['Background']; sk=nt.nodes.new('ShaderNodeTexSky'); el,az=math.radians(47),math.radians(212)
print([e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items])
sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items] else 'NISHITA'
sk.sun_disc=False; sk.sun_elevation=el; sk.sun_rotation=az; sk.altitude=2600
# nubes suaves
tc=nt.nodes.new('ShaderNodeTexCoord'); se=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],se.inputs[0]); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,1.3,3.6); nt.links.new(tc.outputs['Generated'],mp.inputs[0])
nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.9; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.56; nt.links.new(mp.outputs[0],nz.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=.46; mr.inputs['From Max'].default_value=.72; mr.inputs['To Max'].default_value=.85; nt.links.new(nz.outputs[0],mr.inputs['Value'])
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mr.outputs[0],mx.inputs['Factor']); nt.links.new(sk.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(9,9.3,9.8,1); nt.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.12
su=bpy.data.lights.new('sol2','SUN'); su.energy=8.5; su.angle=.0093; su.color=(1,.93,.83); so=bpy.data.objects.new('sol2',su); so.rotation_euler=(math.radians(44),0,math.radians(-38)); sc.collection.objects.link(so)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.data.type=='AREA': o.data.energy*=1.0; o.data.color=(1,.88,.72); o.visible_camera=False
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; co.location=cam_; co.rotation_euler=(Vector(obj_)-Vector(cam_)).to_track_quat('-Z','Y').to_euler(); c.lens=foc; c.shift_y=shy; c.clip_start=.03; c.clip_end=400
sc.render.engine='CYCLES'; y=sc.cycles; y.device='CPU'; y.samples=SP; y.use_adaptive_sampling=True; y.adaptive_threshold=.02; y.use_denoising=True; y.denoiser='OPENIMAGEDENOISE'; y.max_bounces=12; y.diffuse_bounces=5; y.glossy_bounces=5; y.transmission_bounces=10; y.transparent_max_bounces=16; y.sample_clamp_indirect=5; y.caustics_reflective=False; y.caustics_refractive=False; y.blur_glossy=.5
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=ex
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT
import time; t0=time.time(); bpy.ops.render.render(write_still=True); print('listo',VISTA,round(time.time()-t0))
