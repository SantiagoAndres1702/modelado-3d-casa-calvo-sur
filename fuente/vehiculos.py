"""Carro comun de calle para las imagenes: carroceria de osrf/car_demo (Apache 2.0) suavizada, con pintura, vidrios y llantas propias.
auto(carpeta, sc, M): agrega el carro con el frente hacia -x, centrado y apoyado en z=0; mide 4,00 x 1,50 m (hatchback compacto).
moto(sc,M): motocicleta comun, frente hacia +x, 1,95 m de largo."""
import bpy,bmesh,math
from mathutils import Matrix,Vector
SX,SY,SZ=.88,.9,1.0
def auto(carpeta,sc,M,color=(.40,.415,.43),fino=True):
    prev=set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=f'{carpeta}/hybrid_body.obj',use_split_objects=True); nu=[o for o in bpy.data.objects if o not in prev]; bpy.context.view_layer.update()
    k=4.54/461.83; A=Matrix.Diagonal((SX,SY,SZ,1))@Matrix(((0,0,k,-.004*1),(-k,0,0,0),(0,-k,0,-14.48*k+.17),(0,0,0,1)))
    def mat(n,c,r,met=0,coat=0,tr=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=r; I['Metallic'].default_value=met; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.03; I['Transmission Weight'].default_value=tr; return m,m.node_tree,b
    pin,nt,b=mat('auto_pintura',color,.32,.55,1); im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{carpeta}/Hybrid.png',check_existing=True)
    # la textura trae sombras pintadas: se aclaran los grises de la lamina y se conservan faros, rejilla y lineas de puertas
    cu=nt.nodes.new('ShaderNodeRGBCurve'); q=cu.mapping.curves[3]; [q.points.new(x,y) for x,y in((.08,.05),(.22,.75),(.5,.93))]; cu.mapping.update(); mu=nt.nodes.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=color
    nt.links.new(im.outputs[0],cu.inputs['Color']); nt.links.new(cu.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Base Color'])
    vid,_,bv=mat('auto_vidrio',(.10,.12,.12),.02,0,0,.9); negro,_,_=mat('auto_goma',(.012,.012,.013),.75); rin,_,_=mat('auto_rin',(.55,.56,.58),.25,1); osc,_,_=mat('auto_oscuro',(.02,.02,.022),.5)
    if not fino:
        for o in [o for o in nu if 'Interior' in o.name]: nu.remove(o); bpy.data.objects.remove(o)
    for o in nu:
        o.data.transform(A@o.matrix_world); o.matrix_world=Matrix.Identity(4); n=o.name
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.002); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(o.data); b.free()
        if 'Windows' in n: o.data.materials[0]=vid
        elif 'Interior' in n: 
            for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
        else:
            o.data.materials[0]=pin
        o.data.shade_smooth()
        if 'Interior' not in n: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=3 if fino else 1; s.boundary_smooth='PRESERVE_CORNERS'
    def ob(n,b,m):
        me=bpy.data.meshes.new(n); b.to_mesh(me); b.free(); me.materials.append(m); me.shade_smooth(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); nu.append(o); return o
    def giro(per,n=64 if fino else 20): # perfil (radio, ancho) girado alrededor del eje y
        b=bmesh.new(); R=[[b.verts.new((r*math.cos(2*math.pi*i/n),y,r*math.sin(2*math.pi*i/n))) for r,y in per] for i in range(n)]
        for i in range(n):
            for j in range(len(per)-1): b.faces.new((R[i][j],R[i][j+1],R[(i+1)%n][j+1],R[(i+1)%n][j]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); return b
    for x in(-1.31,1.39):
        for s in(-1,1):
            W=Matrix.Translation((x*SX,s*.77*SY,.315))@Matrix.Scale(s,4,(0,1,0))
            pz=[(giro([(.205,.09),(.225,.105),(.27,.108),(.300,.098),(.313,.075),(.315,0),(.313,-.075),(.300,-.10),(.21,-.10)]),negro),(giro([(.212,.10),(.205,.098),(.195,.06),(.19,-.09)]),rin),(giro([(.0,.02),(.19,.0)]),osc),(giro([(0,.088),(.032,.088),(.045,.07),(.05,.03)],24 if fino else 10),rin)]
            r=bmesh.new()
            for i in range(10):
                a=2*math.pi*(i//2)/5+(.13 if i%2 else -.13); t=bmesh.new(); bmesh.ops.create_cube(t,size=1); bmesh.ops.transform(t,matrix=Matrix.Rotation(-a,4,'Y')@Matrix.Translation((.115,.068,0))@Matrix.Diagonal((.18,.022,.026,1)),verts=t.verts); fino and bmesh.ops.bevel(t,geom=t.edges[:],offset=.006,segments=2,affect='EDGES'); me=bpy.data.meshes.new('t'); t.to_mesh(me); t.free(); r.from_mesh(me)
            for b,m in pz+[(r,rin)]: ob('llanta',b,m).matrix_world=W
    bpy.context.view_layer.update()
    for o in nu: o.matrix_world=M@o.matrix_world
    return nu
def moto(sc,M,color=(.42,.012,.012)):
    nu=[]
    def mat(n,c,r,met=0,coat=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=r; I['Metallic'].default_value=met; I['Coat Weight'].default_value=coat; return m
    pin=mat('m_pintura',color,.35,.2,1); goma=mat('m_goma',(.012,.012,.013),.8); cro=mat('m_cromo',(.75,.75,.76),.12,1); osc=mat('m_oscuro',(.025,.025,.028),.4,.6); alu=mat('m_aluminio',(.42,.42,.43),.35,1); cue=mat('m_asiento',(.02,.018,.017),.55); lente=mat('m_faro',(.8,.82,.85),.05,.4,1); rojo=mat('m_stop',(.5,.01,.01),.1,0,1)
    def pon(o,m): o.data.materials.append(m); o.data.shade_smooth(); nu.append(o); return o
    def tubo(m,r,*P):
        c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(P)-1)
        for b,p in zip(s.bezier_points,P): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
        c.materials.append(m); o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); nu.append(o)
    def bola(m,c,s,rot=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1,location=c,rotation=(0,rot,0)); o=bpy.context.object; o.scale=s; return pon(o,m)
    def cil(m,c,r,h,eje='Y'):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=c,rotation=(math.pi/2,0,0) if eje=='Y' else (0,0,0)); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=min(r,h)*.12; b.segments=3; b.limit_method='ANGLE'; return pon(o,m)
    for x in(-.63,.66):
        bpy.ops.mesh.primitive_torus_add(major_radius=.255,minor_radius=.05,major_segments=72,minor_segments=20,location=(x,0,.305),rotation=(math.pi/2,0,0)); pon(bpy.context.object,goma)
        bpy.ops.mesh.primitive_torus_add(major_radius=.215,minor_radius=.018,major_segments=72,minor_segments=12,location=(x,0,.305),rotation=(math.pi/2,0,0)); pon(bpy.context.object,alu)
        cil(alu,(x,0,.305),.045,.13); cil(cro,(x,.055,.305),.11,.006)
        for i in range(5): a=i*2*math.pi/5; tubo(alu,.013,(x+.04*math.cos(a),0,.305+.04*math.sin(a)),(x+.21*math.cos(a+.15),0,.305+.21*math.sin(a+.15)))
    for y in(-.085,.085): tubo(cro,.019,(.66,y,.305),(.50,y,.80)); tubo(osc,.026,(.55,y,.62),(.44,y,.95)); tubo(osc,.02,(-.63,y,.305),(-.2,y,.38)); tubo(cro,.016,(-.6,y*1.3,.34),(-.45,y*1.2,.70))
    bola(pin,(.17,0,.80),(.27,.135,.125),.12); bola(cue,(-.26,0,.80),(.30,.12,.055),-.02); bola(cue,(-.55,0,.83),(.19,.105,.05),-.12); bola(pin,(-.62,0,.73),(.22,.085,.06),-.22); bola(rojo,(-.83,0,.76),(.03,.06,.03)); bola(pin,(-.12,0,.62),(.18,.115,.10))
    for i in range(6): cil(alu,(.12,0,.42+i*.03),.075-.004*abs(i-2),.012,'Z')
    cil(osc,(.02,0,.35),.13,.21); cil(alu,(-.10,0,.33),.09,.24); tubo(osc,.02,(.44,0,.92),(.2,0,.72),(-.3,0,.70),(-.75,0,.72)); tubo(osc,.022,(.42,0,.85),(.27,0,.45),(.0,0,.24))
    tubo(cro,.018,(.17,-.06,.47),(.30,-.10,.38),(.18,-.13,.24),(-.2,-.14,.25)); tubo(cro,.036,(-.2,-.145,.25),(-.78,-.155,.36))
    bola(osc,(.53,0,.86),(.085,.095,.09)); bola(lente,(.565,0,.86),(.062,.08,.078)); bola(osc,(.47,0,.98),(.05,.09,.035))
    tubo(cro,.012,(.36,-.36,1.02),(.42,-.18,1.03),(.44,0,.98),(.42,.18,1.03),(.36,.36,1.02))
    for y in(-.33,.33): tubo(goma,.018,(.37,y*.88,1.022),(.345,y*1.16,1.015)); tubo(cro,.006,(.40,y*.75,1.03),(.42,y*.9,1.17)); bola(osc,(.42,y*.95,1.19),(.012,.06,.038))
    tubo(pin,.03,(.40,0,.50),(.56,0,.60),(.72,0,.615),(.86,0,.56)); tubo(osc,.03,(-.5,0,.62),(-.72,0,.61),(-.88,0,.50)); tubo(cro,.01,(-.05,.12,.24),(-.12,.24,.02))
    bpy.context.view_layer.update()
    for o in nu: o.matrix_world=M@o.matrix_world
    return nu
