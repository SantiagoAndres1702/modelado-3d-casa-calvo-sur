"""Casa Calvo Sur V3: levanta el modelo 3D desde las coordenadas de los DWG (metros).
Uso: python3 construir.py SALIDA [--propuesta] [--bake TAM MUESTRAS]
--propuesta: parqueadero cerrado y techado, depósitos y moto en el piso 1, apartaestudio del piso 1 (cuarto, cocina y baño) y apartamento del frente del piso 3 (tres cuartos y dos baños).
Solo exporta y hornea lo que cambia: piso 1, piso 3 y cubierta."""
import bpy, bmesh, sys, math, numpy as np, os
from mathutils import Matrix, Vector
PROP='--propuesta' in sys.argv
FAC=(int(sys.argv[sys.argv.index('--fachada')+1]) if '--fachada' in sys.argv else 4) if PROP else 0  # diseño de fachada: 1 bronce y madera clara, 2 bronce y piedra, 3 clasica clara, 4 contraste con madera rojiza (elegida)
OSCURA=FAC==4; FAC=1 if OSCURA else FAC
FM={0:'marcob',1:'bronce',2:'bronce',3:'marfil'}[FAC]  # metal del porton, ventanas del frente y barandas
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
N=2.40; T=2.25            # entrepiso (niveles del Revit) y altura libre
OX=-0.15                  # el DWG del piso 2 está corrido 15 cm
WALL=[];HOLE=[];SLAB=[];ZONE=[];GLASS=[];FRAME=[]
def w(l,x0,y0,x1,y1,z0=0,z1=T):
    o=OX if l==1 else 0; WALL.append((l,x0+o,y0,x1+o,y1,l*N+z0,l*N+z1))
def opening(l,x0,y0,x1,y1,z0,z1,glass=True,mull=1):
    o=OX if l==1 else 0; x0+=o;x1+=o
    HOLE.append((x0,y0,x1,y1,l*N+z0,l*N+z1))
    if glass: GLASS.append((l,x0,y0,x1,y1,l*N+z0,l*N+z1,mull))
def win(l,x0,y0,x1,y1,s=.9,h=2.1,mull=2): w(l,x0,y0,x1,y1); opening(l,x0,y0,x1,y1,s,h,True,mull)
VANO=[]
def head(l,x0,y0,x1,y1,h=2.08):
    w(l,x0,y0,x1,y1,h,T); o=OX if l==1 else 0; VANO.append((l,x0+o,y0,x1+o,y1,h))
def zone(l,x0,y0,x1,y1,f='madera',m='muro',c='cielo'):
    o=OX if l==1 else 0; ZONE.append((l,x0+o,y0,x1+o,y1,f,m,c))
# ---------- PISO 1
w(0,0,0,.3,14.85); w(0,0,14.55,6.55,14.85); w(0,6.25,0,6.55,14.85)
w(0,.3,0,.46,.2); win(0,.46,0,2.19,.2,.8,2.05,3); w(0,2.19,0,2.71,.2); head(0,2.71,0,3.51,.2)
w(0,3.51,0,3.81,11.23); w(0,3.71,11.23,3.81,14.55); head(0,3.81,0,6.25,.2,2.1)
win(0,2.62,12.42,2.82,14.17,1.0,2.05); w(0,2.62,11.82,2.82,12.42); w(0,2.62,14.17,2.82,14.55); w(0,2.32,11.82,2.62,11.97)
w(0,.3,11.95,.66,12.1); w(0,.3,11.08,1.45,11.2,0,1.0); head(0,.3,11.08,2.67,11.2); w(0,2.67,11.03,3.51,11.08); head(0,2.67,11.08,2.79,11.82)
w(0,3.81,11.97,5.11,12.07); w(0,5.01,12.76,5.11,14.55); head(0,5.01,12.07,5.11,12.76)
w(0,5.11,12.76,5.57,12.86); head(0,5.57,12.76,6.25,12.86)
w(0,4.56,6.85 if PROP else 4.49,4.65,7.74); w(0,4.65,7.64,6.25,7.74)  # en la propuesta, el frente y el costado de la escalera al piso 3 son reja de tubos
if not PROP: w(0,4.65,4.49,5.45,4.59); head(0,5.45,4.49,6.25,4.59)
head(0,3.81,6.85,4.56,6.93)
zone(0,.3,.2,3.81,11.08,'granito'); zone(0,.3,11.08,2.72,14.55,'porcelana','cocina'); zone(0,2.72,11.0,2.75,11.82,'porcelana')
zone(0,3.81,.0,6.25,6.89,'granito'); zone(0,3.81,6.89,6.25,11.97,'granito'); zone(0,5.01,12.07,6.25,12.76,'marmol'); zone(0,5.11,12.76,6.25,14.55,'marmol','bgris')
if PROP: opening(0,3.51,2.06,3.81,4.28,0,2.1,False)  # hueco que existe hoy entre la sala y el lado derecho (2,22 m en el DWG); la V3 lo cierra con pared
if PROP: # propuesta del apartaestudio tipo loft: un solo ambiente, con ventana al patio
    opening(0,3.88,11.97,4.6,12.07,1.1,2.05,True,2)
    zone(0,3.81,10.2,6.25,12.0,'granito','cocina')
# ---------- PISO 2 (coordenadas del DWG)
w(1,.15,.14,.44,14.85); w(1,.15,-.69,.3,.14); w(1,.3,-.69,.73,-.49); win(1,.73,-.69,3.63,-.49,.85,2.1,3); win(1,3.93,-.69,6.23,-.49,.85,2.1,3)
w(1,6.23,-.69,7.01,-.49); w(1,6.63,-.49,7.01,4.44); w(1,3.63,-.69,3.93,3.31); w(1,3.34,3.21,3.63,3.31); head(1,2.44,3.21,3.34,3.31)
w(1,.44,4.08,2.44,4.25); w(1,2.24,3.13,2.44,4.08)
w(1,.44,6.25,2.48,6.4); w(1,2.28,6.4,2.48,6.67); head(1,2.36,6.67,2.48,7.44); w(1,2.28,7.44,2.8,7.56); w(1,2.55,7.56,2.8,11.14); w(1,2.55,11.14,3.07,11.38)
w(1,2.87,11.38,3.07,12.73); win(1,2.87,12.73,3.07,13.93,.9,2.05); w(1,2.87,13.93,3.07,14.85); w(1,.44,14.55,2.87,14.85); w(1,3.07,14.7,4.97,14.85)
w(1,.44,11.26,.78,11.38); w(1,2.4,11.26,2.55,11.38); w(1,.44,12.18,.84,12.3); w(1,2.37,12.18,2.87,12.3)
win(1,3.07,11.14,5.0,11.26,.9,2.05,3); w(1,5.0,11.14,5.7,11.34); head(1,5.7,11.14,6.3,11.34); w(1,6.3,4.44,6.5,11.14); w(1,6.3,11.14,6.67,11.34)
w(1,4.97,11.34,5.17,14.85); w(1,5.17,13.64,6.67,13.84); w(1,6.47,11.34,6.67,13.84)
w(1,3.6,7.64,6.3,7.84); w(1,3.6,6.58,3.8,7.64); head(1,2.8,7.44,3.6,7.54); w(1,4.6,4.44,4.7,7.64); w(1,3.75,5.44,3.98,5.86); head(1,3.8,5.86,3.9,6.58)
w(1,3.8,4.24,3.98,4.54); w(1,3.88,4.54,3.98,5.44)
if PROP: opening(1,4.6,4.6,4.7,5.85,1.62,2.05,False)
w(1,3.98,4.24,7.01,4.44); head(1,3.8,3.31,3.93,4.24)
PC='robleclaro' if PROP else 'listones'  # acabado elegido para los cuartos: solo en la propuesta; la V3 queda como el original
TC,TC1=('murocrema','murocrema') if PROP else ('cielo','cieloraso')  # techos de los cuartos del mismo tono de la pared
PP='granito' if PROP else 'listones'  # pasillo: mismo piso de la escalera del piso 1 al 2
zone(1,.3,-.49,3.63,3.26,PC,'muro',TC1); zone(1,3.93,-.49,6.63,4.24,PC,'muro',TC); zone(1,2.3,3.26,3.93,7.5,PP); zone(1,.44,4.25,2.44,6.25,PP); zone(1,.44,6.4,2.87,14.55,PC,'muro',TC); zone(1,2.8,7.5,6.3,11.2,PC,'muro',TC); zone(1,3.93,4.44,4.6,5.86,'marmol','bgris'); zone(1,3.8,5.86,4.6,7.64,'marmol','bgris'); zone(1,4.7,4.44,6.3,7.64,'granito'); zone(1,5.17,11.2,6.47,13.64,'marmol','bgris'); zone(1,2.4,6.6,2.6,7.5,'listones')
zone(1,2.42,6.4,2.87,7.5,PP)  # el acabado de los cuartos llega hasta la mitad de la puerta; el pasillo sigue igual
# ---------- PISO 3
w(2,0,-.87,.15,14.85); w(2,.15,-.87,.8,-.72); win(2,.8,-.87,3.4,-.72,1.05,2.05,3); w(2,3.4,-.87,3.65,-.72); w(2,3.65,-.87,7.15,-.72); opening(2,3.95,-.87,6.85,-.72,.45,2.0,False); w(2,3.5,-.72,3.65,.93); win(2,3.65,.78,7.15,.93,0.03,2.1,4); w(2,7.15,-.87,7.3,11.48)
if not PROP:
    w(2,.15,2.03,2.17,2.18); w(2,2.02,2.18,2.17,3.12); head(2,2.02,3.12,2.17,3.82); w(2,.15,3.82,2.17,3.97); head(2,2.02,3.97,2.17,4.67); w(2,2.02,4.67,2.17,6.27); w(2,.15,6.27,2.32,6.42)
    w(2,.15,7.51,2.32,7.66); w(2,2.17,7.12,2.32,8.9); head(2,2.17,6.42,2.32,7.12); w(2,.85,8.75,2.7,8.9); head(2,.15,8.75,.85,8.9); head(2,2.7,8.75,3.5,8.9)
else: # tres cuartos: pasillo de 0,95 y los dos baños lado a lado
    w(2,.15,2.03,2.55,2.18); w(2,.15,4.51,2.45,4.61); w(2,.15,6.94,2.45,7.04); w(2,1.25,7.04,1.35,8.75)
    w(2,2.45,2.18,2.55,3.75); head(2,2.45,3.75,2.55,4.45); w(2,2.45,4.45,2.55,4.67); head(2,2.45,4.67,2.55,5.37); w(2,2.45,5.37,2.55,7.98); head(2,2.45,7.98,2.55,8.63); w(2,2.45,8.63,2.55,8.9)
    head(2,.15,8.75,.85,8.9); w(2,.85,8.75,2.7,8.9); head(2,2.7,8.75,3.5,8.9)
w(2,3.5,4.54 if PROP else 3.59,3.65,11.43); w(2,.15,11.28,3.5,11.43); w(2,2.77,12.23,2.92,12.8); win(2,2.77,12.8,2.92,14.3,.9,2.05); w(2,2.77,14.3,2.92,14.85); head(2,2.77,11.43,2.92,12.23); w(2,.15,14.7,2.77,14.85); w(2,2.92,14.7,4.82,14.85)
win(2,2.92,12.4,4.82,12.55,.9,2.05,3); w(2,4.82,12.4,5.2,14.85); head(2,5.2,12.36,5.85,12.44); w(2,5.85,12.33,6.55,12.44); w(2,6.55,11.48,6.7,14.85); w(2,5.2,14.65,6.55,14.85); w(2,5.05,11.33,7.15,11.48)
w(2,4.45,5.77,4.55,7.74); w(2,4.55,7.64,7.15,7.74); w(2,4.55,4.87,7.15,5.02); w(2,4.45,4.44,4.55,5.02); head(2,3.65,4.54,4.45,4.64); head(2,3.65,6.7,4.45,6.8); head(2,4.45,5.02,4.55,5.77,2.1)
zone(2,.15,-.72,7.15,11.28,'ceramica'); zone(2,2.92,11.28,6.55,12.4,'ceramica'); zone(2,.15,11.43,2.92,14.7,'ocre','muro','cieloraso'); zone(2,.15,8.9,3.5,11.28,'ocre','muro','cieloraso'); zone(2,5.2,12.4,6.55,14.65,'marmolb','bbeige'); zone(2,3.65,4.6,4.5,6.75,'granito'); zone(2,4.5,5.02,7.15,7.64,'granito'); zone(2,.15,-.72,3.5,1.23,'tablagris','cocina3'); zone(2,5.15,9.83,7.15,11.28,'tablagris','cocina3')
if not PROP: zone(2,.15,3.97,2.02,6.27,'ocre','muro','cieloraso'); zone(2,.15,6.42,2.17,7.51,'marmolb','bbeige'); zone(2,.15,7.66,2.17,8.75,'marmolb','bbeige')
else: zone(2,.15,2.18,2.45,4.51,'ocre'); zone(2,.15,4.61,2.45,6.94,'ocre'); zone(2,.15,7.04,1.25,8.75,'marmolb','bbeige'); zone(2,1.35,7.04,2.45,8.75,'marmolb','bbeige')
BALCON=(3.65,-.72,7.15,.78)
# ---------- losas (x0,y0,x1,y1,z0,z1)
SLAB+=[(0,-3.45,6.55,14.85,-.15,0)]
for r in [(0,-.69,6.86,4.44),(0,4.44,6.55,14.85)]: SLAB.append((*r,T,N))
for z in (2,3):
    for r in [(0,-.87,7.3,11.48),(0,11.48,6.7,14.85)]: SLAB.append((*r,z*N-.15,z*N))
Z1=(N-.2,N+.05);Z2=(2*N-.2,2*N+.05);Z3=(3*N-.2,3*N+.05)
VOID=[(2.82,11.19,3.71,14.55,*Z1),(3.71,12.07,4.82,14.55,*Z1),(2.92,12.55,4.82,14.7,*Z2),(2.92,12.55,4.82,14.7,*Z3),(.3,4.25,2.29,6.25,*Z1),(4.65,5.49,6.15,7.64,*Z1),(4.55,5.77,5.35,7.64,*Z2),(5.35,5.49,6.25,7.64,*Z2)]
P=3*N
CLAR=[(.85,2.95,1.75,3.65),(.85,5.45,1.75,6.15),(1.4,9.45,2.3,10.15),(.45,7.95,.95,8.45),(1.65,7.95,2.15,8.45),(2.78,5.6,3.28,6.4),(4.6,5.07,7.1,7.59)] if PROP else []  # claraboyas; la ultima es el techo opalino de toda la escalera
VOID+=[(*c,*Z3) for c in CLAR]
PARAP=[(0,-.87,7.3,-.75),(0,-.75,.12,14.85),(7.18,-.75,7.3,11.48),(6.58,11.48,6.7,14.85),(6.58,11.36,7.18,11.48),(0,14.73,6.7,14.85)]
# ---------- rejilla de sólidos: sólo caras visibles, sin caras solapadas
sol=[(a[1:5],a[5],a[6]) for a in WALL]
allb=[(x0,y0,x1,y1,a,b) for (x0,y0,x1,y1),a,b in sol]
extra=[(*p,P,P+.55) for p in PARAP]+([(0,-3.45,.3,0,0,2.2),(6.25,-3.45,6.55,0,0,2.2)] if PROP else [(0,-3.45,.3,0,0,2.0),(6.25,-3.45,6.55,0,0,2.0),(.3,-3.45,.55,-3.25,0,2.0),(1.35,-3.45,1.8,-3.25,0,2.0),(.55,-3.45,1.35,-3.25,0,.75),(.55,-3.45,1.35,-3.25,1.6,2.0),(1.5,-3.45,1.8,-3.25,2.0,2.2),(1.8,-3.45,6.55,-3.25,2.02,2.2)])
everything=allb+SLAB+VOID+HOLE+extra+[(z[1],z[2],z[3],z[4],z[0]*N,z[0]*N+T) for z in ZONE]
q=lambda v:round(v,3)
X,Y,Z=[np.array(sorted({q(b[i]) for b in everything}|{q(b[j]) for b in everything}|s)) for i,j,s in((0,2,{-1,8}),(1,3,{-5,16}),(4,5,{-1,9}|{round(l*N+d,3) for l in range(3) for d in(.09,1.0,1.12,1.25,1.45)}))]
ix=lambda A,a,b:slice(np.searchsorted(A,q(a)),np.searchsorted(A,q(b)))
S=np.zeros((len(X)-1,len(Y)-1,len(Z)-1),bool)
def fill(bs,v):
    for b in bs: S[ix(X,b[0],b[2]),ix(Y,b[1],b[3]),ix(Z,b[4],b[5])]=v
fill(SLAB,True); fill(VOID,False); fill(allb,True); fill(HOLE,False); fill(extra,True)
Zn=np.zeros(S.shape,int)
for i,z in enumerate(ZONE): Zn[ix(X,z[1],z[3]),ix(Y,z[2],z[4]),ix(Z,z[0]*N,z[0]*N+T)]=i+1
Zn[ix(X,BALCON[0],BALCON[2]),ix(Y,BALCON[1],BALCON[3]),ix(Z,2*N,2*N+T)]=0
L_=lambda *c:tuple(round((v/255)**2.2,3) for v in c)
MAT={ # 'murocrema': pintura elegida para los cuartos del piso 2, medida en la foto de la muestra contra su franja blanca
'murocrema':(L_(235,228,207),None,1), # nombre:(color lineal, textura, metros por repeticion, textura con color propio, brillo del piso)
'muro':(L_(238,238,234),None,1),'fachada':(L_(226,226,221),'rustico',1.5),'cielo':(L_(238,238,236),'estuco',1.2),'zocalo':(L_(122,68,48),None,1),
'estriada':(L_(190,172,142),'estriada',1.5,1),'arenisca':(L_(200,157,102),'arenisca',1.6,1),'bloque':(L_(222,221,216),'bloque',1.4,1),'piedra':(L_(192,173,143),'piedra',1.2,1),
'granito':(L_(145,138,128),'granito',1.2,1,.8),'listones':(L_(132,82,55),'listones',1.2,1,.55),'cieloraso':(L_(90,66,46),'cieloraso',1.2,1),'ceramica':(L_(170,112,69),'ceramica',1.0,1,.7),'ocre':(L_(202,152,94),'ocre',1.0,1,.6),
'robleclaro':(L_(182,158,128),'robleclaro',2.44,1,.3),'robleoscuro':(L_(122,102,77),'robleoscuro',1.2,1),
'bronce':(L_(62,54,47) if OSCURA else L_(92,77,63),None,1),'marfil':(L_(236,228,210),None,1),'frente':(L_(190,172,142) if OSCURA else L_(207,191,165),'estuco',1.6),'liston':(L_(150,104,68),'caoba',1.0) if OSCURA else (L_(150,112,76),'veta',1.2),
'loseta':(L_(166,95,75),'loseta',.8,1),'gres':(L_(155,94,66),'gres',1.0,1),'marmol':(L_(208,208,206),'marmol',1.2,1,.6),'marmolb':(L_(216,208,192),'azbeige',1.2,1,.6),'porcelana':(L_(232,232,229),'azblanco',1.4,1,.6),
'azgris':(L_(202,203,204),'azgris',1.0,1),'azoscuro':(L_(116,126,132),'azoscuro',1.0,1),'azbeige':(L_(224,215,198),'azbeige',1.0,1),'azblanco':(L_(234,235,233),'azblanco',1.0,1),'cenefa':(L_(205,194,174),'cenefa',.5,1),'veteado':(L_(236,233,227),'veteado',.8,1),
'baldosa':(L_(222,221,216),'baldosa',1.2),'deck':(L_(160,155,146),'estuco',2),'techo':(L_(168,165,160),'estuco',2),'acera':(L_(172,168,160),'adoquin',2.4),'calle':(L_(98,98,99),'estuco',3),'cesped':((.16,.27,.08),'cesped',3),'corte':((.10,.13,.16),None,1),
'marco':((.035,.03,.027),None,1),'marcob':(L_(238,238,234),None,1),'puerta':(L_(150,86,60),'caoba',1.2,1),'roble':(L_(190,150,108),'veta',1.2),'nogal':(L_(112,72,48),'veta',1.2),'crema':(L_(230,227,212),None,1),
'blanco':((.86,.86,.85),None,1),'negro':((.02,.02,.022),None,1),'tela':(L_(168,170,170),'tela',.5),'tela2':(L_(205,196,178),'tela',.5),'azul':(L_(34,58,120),'tela',.5),'mostaza':(L_(206,140,48),'tela',.5),'terracota':(L_(178,92,62),'tela',.5),'cortina':(L_(200,116,42),'tela',.5),
'sabana':((.85,.84,.81),'tela',.5),'roblegris':(L_(168,163,156),'roblegris',.9,1),'tablagris':(L_(141,132,120),'tablagris',1.2,1,.5),'acero':(L_(150,152,153),None,1),'meson':(L_(96,92,84),'meson',.8,1),'gabinete':(L_(78,66,58),'wenge',1.0,1),'metal':(L_(190,192,194),None,1),'aluminio':(L_(46,46,48),None,1),'planta':(L_(74,116,52),None,1),'flor':(L_(170,52,60),None,1),'maceta':(L_(196,120,84),None,1),'alfombra':(L_(214,207,192),'tela',.8),
'teja':(L_(178,104,78),'rustico',.6),'verde':(L_(166,186,72),'estuco',2),'vgris':(L_(186,190,188),'rustico',.8),'vecino':(L_(196,190,180),'estuco',3),'ladrillo':(L_(168,98,72),'ladrillo',1.2,1),'vazul':(L_(96,108,126),'estuco',3),'hormigon':(L_(150,148,142),'estuco',2),
'carro':(L_(198,200,203),None,1),'autot':(L_(198,200,203),'auto',1,1),'llanta':((.02,.02,.02),None,1),'faro':(L_(190,24,20),None,1),'vidrio_osc':((.03,.04,.05),None,1),'arte':(L_(64,72,78),'marmol',1.6),'linea':(L_(214,170,40),None,1),'lampara':((1,.98,.95),None,1)}
MAT={k:(v[0],*((None,1) if len(v)<3 else v[1:3]),*(v[3:] or (0,)),*((0,) if len(v)<5 else ()))[:5] for k,v in MAT.items()}
if not FAC: [MAT.pop(k) for k in('bronce','marfil','frente','liston')]
if not PROP: [MAT.pop(k) for k in('aluminio','murocrema','robleclaro','robleoscuro')]
names=list(MAT); mi={n:i for i,n in enumerate(names)}
G={g:bmesh.new() for g in('L1','L2','L3','ROOF','SITE','VEC')+(('TECHO',) if PROP else ())}
def lvl(z): return 'SITE' if z<-.16 else 'L1' if z<T-.001 else 'L2' if z<N+T-.001 else 'L3' if z<2*N+T-.001 else 'ROOF'
def quad(g,vs,m):
    b=G[g]; f=b.faces.new([b.verts.new(v) for v in vs]); f.material_index=mi[m]; return f
SILL=N+.85
def matfor(ax,sg,zi,x,y,z):
    o=ZONE[zi-1] if zi else None
    if PROP and not o and ax<2 and z>2*N+T-.01 and z<P and 4.5<x<7.16 and 4.95<y<7.7: return 'muro'  # canto del techo opalino
    if PROP and not o and 11.1<y<14.72 and 2.75<x<5.12:  # patios de ropas: piso claro, enchape hasta 1,50 m y muro blanco
        if ax==2 and sg>0 and abs(z)<.01: return 'baldosa'
        if ax<2: return 'azblanco' if z<1.5 else 'muro'
    if ax==2:
        if sg>0: return o[5] if o else ('techo' if z>P-.01 else 'ceramica' if z>2*N-.01 and y<.9 else 'loseta' if abs(z)<.01 and y<0 else 'marmol' if z<.01 else 'deck')
        return o[7] if o else 'cielo'
    if o:
        h=z-o[0]*N; m=o[6]
        if m=='muro': return ('robleoscuro' if o[5]=='robleclaro' else 'zocalo') if h<.09 else 'bloque' if o[0]==2 and ax==0 and sg<0 and x>7 else 'murocrema' if o[5]=='robleclaro' else 'muro'
        if m=='cocina3': return 'tablagris' if h<1.45 else 'muro'
        if m=='bgris': return 'azoscuro' if h<1.0 else 'cenefa' if h<1.12 else 'azgris'
        if m=='bbeige': return 'veteado' if 1.0<h<1.25 else 'azbeige'
        return 'cenefa' if 1.12<h<1.25 else 'azblanco'
    if y<-.88: return 'piedra'
    if ax==1 and sg<0 and y<.1:
        if z<T: return 'estriada'
        if z<N+T: return 'arenisca' if N<z<SILL and (.58<x<3.48 or 3.78<x<6.08) else 'estriada'
        return 'frente' if FAC else 'bloque'
    if y<0 and z<N+T: return 'estriada'
    return 'frente' if FAC and z>N+T else 'bloque' if y>11 or z>N+T else 'fachada'
def greedy(K,emit):
    K=K.copy()
    for i in range(K.shape[0]):
        j=0
        while j<K.shape[1]:
            k=K[i,j]
            if k==0: j+=1; continue
            j1=j
            while j1<K.shape[1] and K[i,j1]==k: j1+=1
            i1=i+1
            while i1<K.shape[0] and (K[i1,j:j1]==k).all(): i1+=1
            K[i:i1,j:j1]=0; emit(k,i,i1,j,j1); j=j1
C=[X,Y,Z]; keys=[None]; kd={}
for ax in range(3):
    o=[a for a in range(3) if a!=ax]
    for p in range(1,S.shape[ax]):
        a=np.take(S,p-1,ax);b=np.take(S,p,ax)
        for sg,sd,em,zi in((1,a,b,np.take(Zn,p,ax)),(-1,b,a,np.take(Zn,p-1,ax))):
            I=np.argwhere(sd&~em)
            if not len(I): continue
            K=np.zeros(a.shape,int)
            for i,j in I:
                c=[0,0,0];c[ax]=C[ax][p];c[o[0]]=(C[o[0]][i]+C[o[0]][i+1])/2;c[o[1]]=(C[o[1]][j]+C[o[1]][j+1])/2
                zz=c[2]-(.02 if ax==2 and sg>0 else 0)
                key=(matfor(ax,sg,zi[i,j],*c),lvl(zz))
                if key not in kd: kd[key]=len(keys); keys.append(key)
                K[i,j]=kd[key]
            def emit(k,i,i1,j,j1):
                m,g=keys[k]; u,U,v,V=C[o[0]][i],C[o[0]][i1],C[o[1]][j],C[o[1]][j1]
                L=[]
                for s,t in((u,v),(U,v),(U,V),(u,V)):
                    c=[0,0,0];c[ax]=C[ax][p];c[o[0]]=s;c[o[1]]=t;L.append(c)
                if (sg>0)==(ax==1): L.reverse()
                quad(g,L,m)
            for i,j in np.argwhere(K): emit(K[i,j],i,i+1,j,j+1)
for b in G.values():
    bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=1e-4)
    bmesh.ops.dissolve_limit(b,angle_limit=.01,verts=b.verts[:],edges=b.edges[:],delimit={'MATERIAL'})
# guardaescobas de roble en los cuartos del piso 2: pieza de 9 cm con 14 mm de relieve y canto superior curvo
b=G['L2']; b.normal_update()
for f in [f for f in b.faces if names[f.material_index]=='robleoscuro']:
    f.material_index=mi['murocrema']; nn=f.normal; ax=0 if abs(nn.x)>.5 else 1; o=1-ax; sg=1 if nn[ax]>0 else -1
    c=f.verts[0].co[ax]; a0=min(v.co[o] for v in f.verts)-.014; a1=max(v.co[o] for v in f.verts)+.014
    pf=[(.014,N),(.014,N+.06),(.0125,N+.072),(.009,N+.082),(.004,N+.09),(0,N+.09)]
    pt=lambda a,d,z:((c+sg*d,a,z) if ax==0 else (a,c+sg*d,z)); giro=(sg>0)==(ax==1)
    for (d,z),(d1,z1) in zip(pf,pf[1:]):
        L=[pt(a0,d,z),pt(a1,d,z),pt(a1,d1,z1),pt(a0,d1,z1)]; quad('L2',L[::-1] if giro else L,'robleoscuro')
    for a,r in((a0,True),(a1,False)):
        L=[pt(a,0,N)]+[pt(a,d,z) for d,z in pf]; quad('L2',L[::-1] if r!=giro else L,'robleoscuro')
for l in range(3): # tapa oscura del corte de muros para la vista maqueta
    k=np.searchsorted(Z,q(l*N+T)); K=(S[:,:,k-1]&S[:,:,k]).astype(int)
    greedy(K,lambda _,i,i1,j,j1:quad(f'L{l+1}',[(X[i],Y[j],l*N+T),(X[i1],Y[j],l*N+T),(X[i1],Y[j1],l*N+T),(X[i],Y[j1],l*N+T)],'corte'))
# ---------- piezas sueltas
GL=[]  # vidrios
OPAL=[]  # laminas opalinas: dejan pasar luz pero no la vista (grupo, 4 puntos)
SOLX=[]  # obstaculos extra al caminar
class Pl:
    def __init__(s,g,x,y,z=0,r=0): s.g=g; s.M=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')
    def box(s,m,x,y,z,a,b,c,bev=0):
        """esquina minima local (x,y,z), tamaño (a,b,c)"""
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1); bmesh.ops.transform(t,matrix=Matrix.Translation((x+a/2,y+b/2,z+c/2))@Matrix.Diagonal((a,b,c,1)),verts=t.verts)
        if bev: bmesh.ops.bevel(t,geom=t.edges[:],offset=min(bev,min(a,b,c)*.45),segments=2,affect='EDGES',profile=.5)
        s.add(t,m)
    def cyl(s,m,x,y,z,r,h,r2=None,n=16):
        t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); bmesh.ops.translate(t,vec=(x,y,z+h/2),verts=t.verts); s.add(t,m)
    def ball(s,m,x,y,z,r,sz=1):
        t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=2,radius=r); bmesh.ops.transform(t,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((1,1,sz,1)),verts=t.verts); s.add(t,m)
    def bar(s,m,p,q_,r=.02):
        p,q_=Vector(p),Vector(q_);d=q_-p;t=bmesh.new();bmesh.ops.create_cube(t,size=1)
        bmesh.ops.transform(t,matrix=Matrix.Translation((p+q_)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((r*2,r*2,d.length,1)),verts=t.verts); s.add(t,m)
    def prism(s,m,poly,z0,z1):
        t=bmesh.new(); a=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
        if a<0: poly=poly[::-1]
        f=t.faces.new([t.verts.new((x,y,z0)) for x,y in poly]); e=bmesh.ops.extrude_face_region(t,geom=[f]); bmesh.ops.translate(t,vec=(0,0,z1-z0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(t,faces=t.faces); s.add(t,m)
    def add(s,t,m):
        b=G[s.g]; mp={v:b.verts.new(s.M@v.co) for v in t.verts}; ua=t.loops.layers.uv.active if m=='autot' else None; ub=ua and(b.loops.layers.uv.get('AU') or b.loops.layers.uv.new('AU'))
        for f in t.faces:
            nf=b.faces.new([mp[v] for v in f.verts]); nf.material_index=mi[m]; nf.smooth=f.smooth
            if ua:
                for l0,l1 in zip(f.loops,nf.loops): l1[ub].uv=l0[ua].uv
        t.free()
W={g:Pl(g,0,0) for g in G}
# ventanas: marco y vidrio
for l,x0,y0,x1,y1,z0,z1,mu in GLASS:
    p=W[f'L{l+1}']; hor=(x1-x0)>(y1-y0); f=.045
    a0,a1=(x0,x1) if hor else (y0,y1); c=(y0+y1)/2 if hor else (x0+x1)/2
    mm=FM if hor and y0<1 else 'marco'
    def b(a,z,la,lz,t=.06): p.box(mm,*((a,c-t/2,z,la,t,lz) if hor else (c-t/2,a,z,t,la,lz)))
    b(a0,z0,a1-a0,f);b(a0,z1-f,a1-a0,f)
    for i in range(mu+1): b(a0+(a1-a0-f)*i/mu,z0+f,f,z1-z0-2*f)
    if hor and y0<0 and l<2:
        for i in range(mu): 
            if i%2==1: b(a0+(a1-a0)*i/mu,z0+(z1-z0)*.72,(a1-a0)/mu,.035)
    GL.append((l,[(a0,c,z0),(a1,c,z0),(a1,c,z1),(a0,c,z1)] if hor else [(c,a0,z0),(c,a1,z0),(c,a1,z1),(c,a0,z1)]))
def door(l,hx,hy,ang,wd,m='puerta'):
    p=Pl(f'L{l+1}',hx+(OX if l==1 else 0),hy,l*N,ang); p.box(m,0,-.02,.01,wd,.04,2.05); 
    for s in(-.06,.02): p.box('metal',wd-.12,s,1.0,.1,.04,.025)
door(0,3.47,.24,93,.76,'nogal'); door(0,2.7,11.12,2,.72); door(0,6.2,4.62,90,.72) if not PROP else None; door(0,3.86,6.95,90,.7); door(0,4.93 if PROP else 5.05,12.74 if PROP else 12.1,90 if PROP else 180,.62); door(0,6.2,12.9,90,.6)
door(1,2.47,3.18,-90,.85); door(1,2.45,6.7,180,.72); door(1,2.84,7.58,90,.75); door(1,6.26,11.37,90,.55);
if not PROP: door(1,3.93,6.55,-2,.6)
else: # puerta corrediza por fuera del bano: corre 0,72 m sobre el muro del pasillo
    p=W['L2']; p.box('puerta',3.545,5.13,N+.015,.035,.73,2.07,.004); p.box('marco',3.535,5.08,N+2.1,.02,1.48,.045); [p.box('marco',3.53,y,N+2.0,.012,.03,.14) for y in(5.25,5.71)]; p.box('metal',3.53,5.75,N+.92,.016,.03,.22)
door(2,3.46,8.93,90,.74); door(2,2.75,11.47,180,.72); door(2,5.82,12.47,90,.6); door(2,3.7,4.67 if PROP else 4.5,90 if PROP else -90,.74,'nogal'); door(2,3.7,6.84,90,.74,'nogal')
if not PROP: door(2,2.0,3.79,180,.65); door(2,2.0,4.01,180,.65); door(2,2.15,6.45,180,.62); door(2,.19,8.72,-90,.6)
else: door(2,2.43,4.43,180,.65); door(2,2.43,4.69,180,.65); door(2,2.43,8.61,180,.6); door(2,.19,8.92,90,.6)
for l,x0,y0,x1,y1,h in VANO:
    if (x1-x0)*(y1-y0)>1 or (l==0 and x0>3.7 and y0<.1): continue
    p=W[f'L{l+1}']; z=l*N; t=.05; m='puerta' if not(l==0 and y0<.1) else 'marcob'
    if x1-x0>y1-y0:
        for a in(x0,x1-t): p.box(m,a,y0-.012,z,t,y1-y0+.024,h)
        p.box(m,x0+t,y0-.012,z+h-t,x1-x0-2*t,y1-y0+.024,t)
    else:
        for a in(y0,y1-t): p.box(m,x0-.012,a,z,x1-x0+.024,t,h)
        p.box(m,x0-.012,y0+t,z+h-t,x1-x0+.024,y1-y0-2*t,t)
VELO=[]
def cortina(l,a0,a1,c,z0,z1,eje='x',lados=True,m='cortina'):
    'velo translucido (lo dibuja el visor) y cortinas laterales'
    b=G[f'L{l+1}']; VELO.append((l,a0,a1,c,l*N+z0,l*N+z1,eje))
    if not lados: return
    d=.07 if eje=='x' else -.07; W_=.34
    for u0 in(a0-.05,a1+.05-W_):
        k=28; pr=None
        for i in range(k+1):
            a=u0+W_*i/k; o=c+d+.035*math.sin(i*1.55); pq=[(a,o,l*N+z) if eje=='x' else (o,a,l*N+z) for z in(z0,z1)]; vv=[b.verts.new(q_) for q_ in pq]
            if pr: f=b.faces.new((pr[0],vv[0],vv[1],pr[1])); f.material_index=mi[m]
            pr=vv
    W[f'L{l+1}'].bar('puerta',(a0-.1,c+d,l*N+z1+.02) if eje=='x' else (c+d,a0-.1,l*N+z1+.02),(a1+.1,c+d,l*N+z1+.02) if eje=='x' else (c+d,a1+.1,l*N+z1+.02),.014)
cortina(0,.4,2.3,.27,.06,2.1,lados=False); cortina(1,.62,3.42,-.43,.06,2.17); cortina(1,3.84,6.02,-.43,.06,2.17); cortina(1,2.98,4.78,11.08,.06,2.17,m='cortina') if 0 else None
cortina(2,.85,3.35,-.66,1.1,2.1,lados=False)
def nicho(g,x,y0,y1,z0,z1,s_=1,m='puerta',arte=None):
    'nicho enmarcado sobre muro lateral (x fijo)'
    p=W[g]; e=.02*s_
    for a in(y0,y1-.035): p.box(m,min(x,x+e),a,z0,.02,.035,z1-z0)
    for a in(z0,z1-.035): p.box(m,min(x,x+e),y0+.035,a,.02,y1-y0-.07,.035)
    p.box(arte or 'cielo',min(x,x+e*.3),y0+.03,z0+.03,.006,y1-y0-.06,z1-z0-.06)
# escaleras
def step(g,poly,z,r): W[g].prism('granito',poly,z-r-.03 if z>r*1.5 else 0.001,z)
def rect(x0,y0,x1,y1): return[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
r=N/12; k=1
xs=[2.3,1.95,1.6,1.25,.9]; seq=[rect(xs[i+1],5.24,xs[i],6.24) for i in range(4)]  # como en la casa real: arranca del lado del comedor, gira en el muro y vuelve por el lado de la sala
c=(.9,5.2); seq+=[[(.9,6.24),(.31,6.24),c],[c,(.31,6.24),(.31,4.26)],[c,(.31,4.26),(.9,4.26)]]+[rect(xs[i+1],4.26,xs[i],5.16) for i in(3,2,1,0)]
for i,s_ in enumerate(seq): step('L1',s_,r*(i+1),r)
def placa(g,pts,y0,y1):
    b=G[g]; A=[b.verts.new((x,y0,z)) for x,z in pts]; B_=[b.verts.new((x,y1,z)) for x,z in pts]; n_=len(pts); fs=[b.faces.new(A),b.faces.new(B_[::-1])]+[b.faces.new((A[i],B_[i],B_[(i+1)%n_],A[(i+1)%n_])) for i in range(n_)]
    for f in fs: f.material_index=mi['cielo']
    bmesh.ops.recalc_face_normals(b,faces=fs)
placa('L1',[(2.29,.0),(2.29,.02),(.9,.76),(.9,.55),(1.9,.0)],5.25,6.23); placa('L1',[(.9,1.38),(2.29,2.18),(2.29,1.98),(.9,1.2)],4.27,5.15); W['L1'].box('cielo',.31,5.24,.55,.59,.99,.2); W['L1'].box('cielo',.31,4.27,.98,.59,.93,.19)
def zanca(y,pts,filo):
    'costado blanco del tramo con el filo terracota de los peldanos, como en la casa real'
    placa('L1',pts,y,y+.015); p=W['L1']
    for (xa,za),(xb,zb) in zip(filo,filo[1:]): p.box('zocalo',min(xa,xb)-(.012 if za!=zb else 0),y-.006,min(za,zb)-(.024 if za==zb else 0),max(abs(xb-xa),.024 if za!=zb else 0),.027,max(abs(zb-za),.024 if za==zb else 0))
fb=[(2.29,.0),(2.29,.2),(1.95,.2),(1.95,.4),(1.6,.4),(1.6,.6),(1.25,.6),(1.25,.8),(.9,.8)]; fa=[(.31,1.4),(.9,1.4),(.9,1.6),(1.25,1.6),(1.25,1.8),(1.6,1.8),(1.6,2.0),(1.95,2.0),(1.95,2.2),(2.29,2.2)]
for y in(5.222,6.243): zanca(y,fb+[(.9,.55),(1.9,.0)],fb)
zanca(4.242,fa+[(2.29,1.98),(.9,1.2),(.9,.98),(.31,.98)],fa); zanca(5.163,fa[1:]+[(2.29,1.98),(.9,1.2)],fa[1:])
def rail(g,p,q_,n,h=.88,m='marcob'):
    p,q_=Vector(p),Vector(q_); u=Vector((0,0,h)); W[g].bar(m,p+u,q_+u,.022); W[g].bar(m,p+u*.12,q_+u*.12,.01)
    for i in range(n+1): a=p.lerp(q_,i/n); W[g].bar(m,a,a+u,.009 if 0<i<n else .016)
rail('L1',(2.28,6.2,.18),(.95,6.2,.82),9); rail('L2',(2.32,5.28,N),(2.32,6.2,N),8)
for z in(1.56,1.73,1.9,2.07,2.24): W['L1'].bar('marcob',(.31,4.28,z),(.9+(z-1.4)*1.75,4.28,z),.014)  # barras horizontales hacia la sala
rail('L1',(2.28,5.2,.18),(.95,5.2,.82),9); rail('L1',(.93,5.2,1.55),(2.25,5.2,2.2),9)
def newstair(g,z,nl,dx,rt):
    ys=[5.49,5.77,6.05,6.33,6.61,6.89]; A,B=(4.66+dx,6.24+dx); M=5.45+dx
    s_=[rect(M+.05,ys[i],B,ys[i+1]) for i in range(5)]; c=(M,6.89)
    s_+=[[c,(B,6.89),(B,7.63)],[c,(B,7.63),(M,7.63)],[c,(M,7.63),(A,7.63)],[c,(A,7.63),(A,6.89)]]
    s_+=[rect(A,ys[4-i],M-.05,ys[5-i]) for i in range(nl)]
    for i,q_ in enumerate(s_):
        zz=z+rt*(i+1); W[g].prism('granito',q_,zz-rt-.03 if i or z else z+.001,zz)
    if PROP: reja(g,z,nl,rt,M,A,B); return
    rail(g,(M-.0,5.55,z+rt),(M,6.85,z+rt*5),8); rail(g,(M,6.85,z+rt*10-.05),(M,5.8,z+rt*(9+nl)-.02),7)
# escalera al piso 3 en la propuesta: tubos verticales de metal con pintura horneada negra, con el estilo de la foto elegida
TU=.04; PA=.115  # tubo de 4 cm cada 11,5 cm: quedan unos 7,5 cm libres
def fila(g,a,b,z0,z1,d=.036,zf=None,postes=False):
    'tubos verticales entre dos puntos en planta; zf(y) da el alto variable'
    (xa,ya),(xb,yb)=a,b; L=math.hypot(xb-xa,yb-ya); n_=max(1,round((L-TU)/PA)); ux,uy=(xb-xa)/L,(yb-ya)/L
    for i in range(postes,n_+1-postes):  # con postes, los extremos ya existen
        t=L*i/n_ if postes else TU/2+(L-TU)*i/n_; x,y=xa+ux*t,ya+uy*t; h0,h1=zf(y) if zf else (z0,z1); sx,sy=(TU,d) if abs(ux)>.5 else (d,TU)
        if h1-h0>.1: W[g].box('aluminio',x-sx/2,y-sy/2,h0,sx,sy,h1-h0)
def cinta(g,x,y0,z0,y1,z1,al,an=.04):
    b=G[g]; V=[[b.verts.new((x+e*an/2,y,z)) for y,z in((y0,z0),(y1,z1),(y1,z1+al),(y0,z0+al))] for e in(-1,1)]
    fs=[b.faces.new(V[0]),b.faces.new(V[1][::-1])]+[b.faces.new((V[0][i],V[1][i],V[1][(i+1)%4],V[0][(i+1)%4])) for i in range(4)]
    for f in fs: f.material_index=mi['aluminio']
    bmesh.ops.recalc_face_normals(b,faces=fs)
def reja(g,z,nl,rt,M,A,B):
    n1=lambda y:z+rt*(1+(y-5.49)/.28); n2=lambda y:z+rt*(10+(6.89-y)/.28)  # linea de narices de cada tramo
    y0=5.49 if nl==5 else 5.77; y1=6.87
    techo=(lambda y:N+N/14*max(0,int((y+TU-5.49)/.28+.001))-.035) if not z else (lambda y:99)  # en el piso 1 los tubos llegan a la cara de abajo de la escalera de arriba
    fila(g,(M,5.49),(M,y1),0,0,.03,lambda y:(n1(y)+.03,min(n2(max(y,y0))+.93,techo(y)) if y>y0-.01 else n1(y)+.95))
    cinta(g,M,5.49,n1(5.49),y1,n1(y1),.08,.034)
    if z: cinta(g,M,y0,n2(y0)+.91,y1,n2(y1)+.91,.05); cinta(g,M,5.49,n1(5.49)+.92,y0,n1(y0)+.92,.05)
    for x,xm,f,a,b in((B-.065,B+.01,n1,5.55,6.8),(A+.065,A-.01,n2,y0+.05,6.8)):  # pasamanos negro contra el muro
        W[g].bar('negro',(x,a,f(a)+.88),(x,b,f(b)+.88),.018)
        for y in(a+.1,(a+b)/2,b-.1):
            zz=f(y)+.85; W[g].bar('negro',(x,y,zz),(xm-.1 if not z and xm<5 and zz>T else xm,y,zz),.008)
    SOLX.append((M-.02,5.49,M+.02,y1,z,z+2.5))
if PROP:
    p=W['L1']; YF=4.54; XC=4.605  # mismos ejes de la pared y la puerta que reemplaza
    for x in(XC,5.43,6.23): p.box('aluminio',x-TU/2,YF-TU/2,.002,TU,TU,T-.004)
    p.box('aluminio',XC-TU/2,6.81,.002,TU,TU,T-.004)
    for z_ in(.002,T-.042):
        p.box('aluminio',XC-TU/2,YF,z_,TU,2.29,TU)
        p.box('aluminio',XC,YF-TU/2,z_,.825 if z_<1 else 1.63,TU,TU)
    fila('L1',(XC,YF),(XC,6.83),.04,T-.04,postes=True); fila('L1',(XC,YF),(5.43,YF),.04,T-.04,postes=True)
    d=Pl('L1',6.19,4.57,0,90); LH=.74; z1=T-.055  # la puerta: mismo sitio, mismo ancho de vano y mismo lado de bisagra
    for a_ in(0,LH-TU): d.box('aluminio',a_,-.018,.015,TU,.036,z1-.015)
    for z_ in(.015,z1-TU): d.box('aluminio',TU,-.018,z_,LH-2*TU,.036,TU)
    for i in range(1,6): d.box('aluminio',(LH-TU)*i/6,-.014,.05,TU,.028,z1-.08)
    for z_ in(.3,1.1,1.9): d.cyl('metal',-.004,-.018,z_,.008,.09,n=8)
    for e in(-1,1): d.box('negro',LH-.034,.018 if e>0 else -.03,.96,.028,.012,.18); d.box('negro',LH-.13,.045 if e>0 else -.059,1.05,.12,.014,.02); d.box('negro',LH-.03,.02 if e>0 else -.05,1.05,.02,.03,.02)
    SOLX+=[(XC-.02,YF-.02,XC+.02,6.85,0,T),(XC,YF-.02,5.45,YF+.02,0,T)]
newstair('L1',0,5,0,N/15); newstair('L2',N,4,-.1,N/14)
for a,b in(((6.27,7.62),(6.27,5.45)),((6.25,5.47),(5.35,5.47)),((5.35,5.49),(5.35,5.8))):
    if PROP:
        fila('L3',a,b,2*N+.002,2*N+.97); x0,x1=sorted((a[0],b[0])); y0,y1=sorted((a[1],b[1])); w_=x1-x0<.01
        for z_ in(2*N+.05,2*N+.96): W['L3'].box('aluminio',x0-(.02 if w_ else 0),y0-(0 if w_ else .02),z_,TU if w_ else x1-x0,y1-y0 if w_ else TU,TU)
if not PROP: rail('L3',(6.27,7.6,2*N),(6.27,5.47,2*N),16); rail('L3',(6.27,5.47,2*N),(5.35,5.47,2*N),7); rail('L3',(5.35,5.47,2*N),(5.35,5.8,2*N),2)  # baranda del hueco: el espacio completo mide 2,60 x 2,62 m en el DWG
# mobiliario
def sofa(g,x,y,z,r,L=1.8,m='tela',c='mostaza'):
    p=Pl(g,x,y,z,r); p.box(m,.015,.015,.1,L-.03,.79,.29,.04); p.box(m,.012,.6,.3,L-.024,.21,.5,.06)
    for a in(0,L-.16): p.box(m,a,0,.1,.16,.82,.5,.05)
    n=2 if L<2 else 3
    for i in range(n): p.box(m,.17+i*(L-.34)/n,.02,.4,(L-.36)/n,.58,.13,.05)
    p.box(c,.2,.42,.53,.4,.14,.36,.06)
def bed(g,x,y,z,r,a=1.4,L=1.9,c='azul'):
    p=Pl(g,x,y,z,r); p.box('nogal',-a/2,0,.08,a,L,.2); p.box('sabana',-a/2+.02,.02,.28,a-.04,L-.04,.2,.06); p.box(c,-a/2-.01,-.01,.3,a+.02,L*.6,.21,.05); p.box('nogal',-a/2-.05,L,.0,a+.1,.06,1.0)
    k=2 if a>1.1 else 1
    for i in range(k): p.box('blanco',-a/2+.08+i*(a-.12)/k,L-.45,.47,(a-.2)/k,.38,.14,.06)
def chair(g,x,y,z,r,m='nogal',h=.45):
    p=Pl(g,x,y,z,r); p.box(m,-.2,-.2,h-.04,.4,.4,.05,.015); p.box(m,-.2,.17,h+.12,.4,.03,.33,.012)
    for a in(-.18,.15):
        p.box('marco',a,-.18,0,.03,.03,h-.04); p.box('marco',a,.16,0,.03,.03,h+.42)
def table(g,x,y,z,a,b,h=.74,m='roble'):
    p=Pl(g,x-a/2,y-b/2,z); p.box(m,0,0,h-.04,a,b,.04,.01)
    for u in(.04,a-.09):
        for v in(.04,b-.09): p.box('marco',u,v,0,.05,.05,h-.04)
def dining(g,x,y,z,a=1.4,b=.8,n=2):
    table(g,x,y,z,a,b)
    for i in range(n):
        u=x-a/2+a*(i+.5)/n; chair(g,u,y-b/2-.08,z,180); chair(g,u,y+b/2+.08,z,0)
    p=Pl(g,x,y,z); p.cyl('maceta',0,0,.74,.06,.16); p.ball('planta',0,0,1.0,.13)
def wc(g,x,y,z,r,m='blanco'):
    p=Pl(g,x,y,z,r); p.box(m,-.18,-.2,0,.36,.18,.78,.03); p.box(m,-.11,-.05,0,.22,.35,.3,.03); p.cyl(m,0,.2,.28,.19,.12,.2,20); p.box(m,-.17,-.02,.38,.34,.4,.03,.012)
def sink(g,x,y,z,r,a=.5,b=.42,m='blanco',k='crema'):
    p=Pl(g,x,y,z,r); p.box(k,-a/2,0,.02,a,b,.75); p.box('meson',-a/2-.01,0,.77,a+.02,b+.02,.04); p.cyl(m,0,b*.55,.78,min(a,b)*.4,.05,min(a,b)*.44,20); p.cyl('metal',0,.08,.85,.015,.2); p.box('metal',-.012,.08,1.03,.024,.13,.02); p.box('vidrio_osc',-a/2,.005,1.15,a,.015,.7)
def shower(g,x,y,z,r,a,b):
    p=Pl(g,x,y,z,r); p.box('blanco',0,0,0,a,b,.05); p.bar('metal',(a/2,.03,.9),(a/2,.03,2.0),.012); p.bar('metal',(a/2,.03,2.0),(a/2,.3,2.0),.01); p.cyl('metal',a/2,.3,1.95,.1,.02)
def lado(p,m,pts,y0,y1,bev=.03):
    t=bmesh.new(); f=t.faces.new([t.verts.new((x,y0,z)) for x,z in pts]); e=bmesh.ops.extrude_face_region(t,geom=[f]); bmesh.ops.translate(t,vec=(0,y1-y0,0),verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(t,faces=t.faces)
    if bev: bmesh.ops.bevel(t,geom=t.edges[:],offset=bev,segments=2,affect='EDGES',profile=.6)
    p.add(t,m)
def mampara(g,x0,x1,y,z):
    p=W[g]; L=x1-x0
    for a in(x0,x0+L/2,x1-.035): p.box('marco',a,y,z+.05,.035,.04,1.85)
    for h in(.05,1.86): p.box('marco',x0,y,z+h,L,.04,.045)
    p.box('marco',x0+L/2,y,z+.92,L/2,.04,.03); p.box('vidrio_osc',x0+L/2,y+.015,z+.1,L/2-.03,.01,1.76)
def tina(g,x0,y0,x1,y1,z):
    p=W[g]; p.box('azoscuro',x0,y0,z,x1-x0,.1,.52); p.box('azoscuro',x0,y1-.08,z,x1-x0,.08,.52); p.box('azoscuro',x0,y0,z,.08,y1-y0,.52); p.box('azoscuro',x1-.08,y0,z,.08,y1-y0,.52); p.box('negro',x0+.05,y0+.05,z,x1-x0-.1,y1-y0-.1,.2)
def acapulco(g,x,y,z,r):
    p=Pl(g,x,y,z,r); q=[(.36*math.cos(a),.02+.1*math.sin(a) -.24*math.sin(a),.62+.32*math.sin(a)) for a in [i*2*math.pi/20 for i in range(20)]]
    for i in range(20): p.bar('marcob',q[i],q[(i+1)%20],.012)
    c_=(0,-.05,.36)
    for i in range(20):
        for f_ in(0,.5): a=Vector(q[i]).lerp(Vector(q[(i+1)%20]),f_); p.bar('azul',a,Vector(c_)+(a-Vector(c_))*.12,.009)
    p.box('azul',-.06,-.11,.35,.12,.12,.02)
    for u in(-.26,.26): p.bar('marcob',(u,-.26,0),(u*.95,-.1,.5),.011); p.bar('marcob',(u,.26,0),(u*.95,-.1,.5),.011)
def counter(g,x0,y0,x1,y1,z,m='gabinete',h=.9):
    p=W[g]; p.box(m,x0,y0,z+.08,x1-x0,y1-y0,h-.12); p.box('meson',x0-.01,y0-.01,z+h-.04,x1-x0+.02,y1-y0+.02,.04)
def cocina3(g,x0,y0,x1,y1,z,face,n,alto=False,h0=1.45,rep=None):
    'mueble gris con manijas negras; alto=colgado con repisas blancas en el modulo rep'
    p=W[g]; hor=face in('-y','+y'); L=(x1-x0) if hor else (y1-y0); a0=x0 if hor else y0; zb,hh=(z+h0,.7) if alto else (z+.08,.78)
    c={'-y':y0,'+y':y1,'-x':x0,'+x':x1}[face]; sg=1 if face[0]=='+' else -1
    def q(m,a,la,zz,lz,g_=.02): p.box(m,*((a,min(c,c+sg*g_),zz,la,g_,lz) if hor else (min(c,c+sg*g_),a,zz,g_,la,lz)))
    if not alto:
        p.box('blanco',x0,y0,zb,x1-x0,y1-y0,hh); p.box('marco',x0+.03,y0+.03,z,x1-x0-.06,y1-y0-.06,.08); p.box('acero',x0-.01,y0-.01,z+.86,x1-x0+.02,y1-y0+.02,.04)
    for i in range(n):
        a=a0+L*i/n; w_=L/n
        if alto and i==rep:
            b=(a,y0,w_,y1-y0) if hor else (x0,a,x1-x0,w_)
            for zz in(zb,zb+.34,zb+hh-.02): p.box('blanco',b[0],b[1],zz,b[2],b[3],.02)
            for e in(0,w_-.02): p.box('blanco',*((a+e,y0,zb,.02,y1-y0,hh) if hor else (x0,a+e,zb,x1-x0,.02,hh)))
            continue
        if alto: p.box('blanco',*((a,y0,zb,w_,y1-y0,hh) if hor else (x0,a,zb,x1-x0,w_,hh)))
        q('roblegris',a+.004,w_-.008,zb+.005,hh-.01); m=a+(w_-.07 if i%2==0 else .06); q('negro',m,.012,zb+(.05 if alto else hh-.25),.2,.045)
def closet(g,x0,y0,x1,y1,z,h=2.2,n=3,face='-y',m='puerta'):
    p=W[g]; p.box(m,x0,y0,z+.01,x1-x0,y1-y0,h); hor=face in('-y','+y'); L=(x1-x0) if hor else (y1-y0)
    for i in range(1,n):
        a=(x0 if hor else y0)+L*i/n; d={'-y':y0-.006,'+y':y1-.006,'-x':x0-.006,'+x':x1-.006}[face]
        p.box('marco',*((a-.004,d,z+.05,.008,.012,h-.1) if hor else (d,a-.004,z+.05,.012,.008,h-.1)))
    d={'-y':y0-.006,'+y':y1-.006,'-x':x0-.006,'+x':x1-.006}[face]
    if h>2: p.box('marco',*((x0+.02,d,z+1.72,L-.04,.012,.01) if hor else (d,y0+.02,z+1.72,.012,L-.04,.01)))
def plant(g,x,y,z,s=1):
    p=Pl(g,x,y,z); p.cyl('maceta',0,0,0,.13*s,.3*s,.17*s)
    for i in range(9): a=i*2.4; p.ball('planta',.13*s*math.cos(a),.13*s*math.sin(a),(.45+.07*i)*s,.13*s,1.2)
def tv(g,x,y,z,r,a=1.2): p=Pl(g,x,y,z,r); p.box('nogal',-a/2-.1,0,.12,a+.2,.35,.32,.01); p.box('negro',-a/2,.02,.75,a,.04,a*.56)
def rug(g,x0,y0,x1,y1,z,m='alfombra'): W[g].box(m,x0,y0,z+.003,x1-x0,y1-y0,.012)
def fridge(g,x0,y0,x1,y1,z,d): W[g].box('metal',x0,y0,z+.02,x1-x0,y1-y0,1.75,.015); 
def stool(g,x,y,z): p=Pl(g,x,y,z); p.cyl('nogal',0,0,.62,.16,.05); p.cyl('marco',0,0,.02,.02,.6); p.cyl('marco',0,0,0,.15,.02)
def art(g,x,y,z,r,a,b,c): p=Pl(g,x,y,z,r); p.box('marco',-a/2,0,0,a,.02,b); p.box('sabana',-a/2+.02,-.004,.02,a-.04,.02,b-.04); p.box(c,-a/2+.1,-.008,.1,a*.45,.02,b*.5); p.box('tela2',-a/2+a*.4,-.012,.16,a*.4,.02,b*.4)
# piso 1
sofa('L1',.32,3.3,0,90-180+0,1.9) if 0 else sofa('L1',.33,1.25,0,90,1.9) if 0 else None
Pz=0
sofa('L1',1.15,3.35,Pz,-180+0,1.0) if 0 else None
p=None
sofa('L1',.34+.82,1.0,0,90,1.95); rug('L1',.95,.9,2.75,3.1,0); table('L1',1.85,2.0,0,.55,.9,.38,'nogal'); tv('L1',3.49,1.38 if PROP else 2.0,0,90,1.1); plant('L1',.6,3.65,0,1.1); nicho('L1',.3,1.0,1.95,.95,1.85); nicho('L1',.3,2.35,3.6,.95,1.85); nicho('L1',.3,8.0,9.6,.95,1.85)
dining('L1',1.65,8.7,0,1.5,.85,2); art('L1',.33,8.8,1.12,90,.8,.55,'terracota'); nicho('L1',3.51,8.6,9.6,.95,1.85,-1); art('L1',3.49,7.4,1.15,-90,.8,.6,'mostaza')
# barra entre cocina y comedor (1,15 m en el DWG)
p=W['L1']; p.box('nogal',.302,11.05,.09,1.15,.028,.91); p.box('nogal',.302,10.86,1.0,1.2,.5,.045,.01); stool('L1',.66,10.62,0); stool('L1',1.18,10.62,0)
counter('L1',.31,12.12,.91,14.54,0); counter('L1',.91,13.94,2.0,14.54,0); W['L1'].box('gabinete',.31,12.12,1.45,.35,2.4,.7); W['L1'].box('gabinete',1.2,14.2,1.6,.8,.34,.5); W['L1'].box('metal',1.2,14.08,1.52,.8,.46,.07); [W['L1'].box('metal',.905,y,.62,.02,.02,.2) for y in(12.5,12.9,13.3,13.7)]; W['L1'].box('negro',.4,13.0,.9,.42,.5,.01); fridge('L1',2.02,13.88,2.6,14.53,0,0); p=W['L1']; p.box('metal',1.2,14.05,.9,.5,.35,.012); p.cyl('metal',1.45,14.46,.9,.012,.28)
if not PROP: plant('L1',3.35,14.2,0,1.2); plant('L1',3.05,13.0,0,.8); plant('L1',4.2,14.2,0,1.1)
else:
    def lavadero(x0,x1,y0,y1):
        'tanque a la izquierda y restregadero a la derecha'
        p=W['L1']; a=x1-x0; b=y1-y0; t=a*.52; p.box('blanco',x0+.03,y0+.05,0,a-.06,b-.05,.6); p.box('blanco',x0,y0,.6,a,b,.06)
        for q in((x0,y0,t,.045),(x0,y1-.045,t,.045),(x0,y0,.045,b),(x0+t-.045,y0,.045,b)): p.box('blanco',q[0],q[1],.64,q[2],q[3],.27)
        p.box('acero',x0+.04,y0+.04,.66,t-.08,b-.08,.02); p.box('blanco',x0+t,y0,.64,a-t,b,.2)
        for i in range(9): p.box('meson',x0+t+.03,y0+.05+i*(b-.12)/9,.84,a-t-.06,.022,.02,.006)
        p.cyl('metal',x0+t/2,y1-.03,1.12,.014,.03); p.box('metal',x0+t/2-.012,y1-.17,1.13,.024,.17,.022); p.box('metal',x0+t/2-.01,y1-.17,1.06,.02,.02,.08)
        p.box('roble',x0+.02,y1-.17,1.5,a-.04,.16,.025); [p.box(m,x0+.08+i*.13,y1-.14,1.525,.08,.08,.2+.03*(i%2),.015) for i,m in enumerate(('azul','blanco','mostaza','blanco'))]
    def tendedero(x0,x1,y0,n,ropa):
        'barras altas que suben y bajan; la ropa queda por encima de 1,75 m'
        p=W['L1']; z=2.42; y1=y0+(n-1)*.24
        for x in(x0+.08,x1-.08): p.box('marcob',x-.012,y0-.06,z+.012,.024,y1-y0+.12,.024); [p.bar('marco',(x,y,z+.03),(x,y,z+.75),.004) for y in(y0,y1)]
        for i in range(n):
            y=y0+i*.24; p.bar('metal',(x0+.03,y,z),(x1-.03,y,z),.009)
            if i>=len(ropa) or not ropa[i]: continue
            m,k,c=ropa[i]
            if k=='camisa': pts=[(c-.09,z),(c-.24,z-.05),(c-.31,z-.27),(c-.22,z-.3),(c-.18,z-.17),(c-.18,z-.62),(c+.18,z-.62),(c+.18,z-.17),(c+.22,z-.3),(c+.31,z-.27),(c+.24,z-.05),(c+.09,z)]
            elif k=='pantalon': pts=[(c-.17,z),(c-.19,z-.62),(c-.04,z-.62),(c,z-.2),(c+.04,z-.62),(c+.19,z-.62),(c+.17,z)]
            else: pts=[(c-.25,z+.008),(c-.25,z-.52),(c+.25,z-.52),(c+.25,z+.008)]
            lado(W['L1'],m,pts,y-.014,y+.014,0)
    lavadero(2.835,3.695,13.98,14.53); tendedero(2.83,3.7,12.75,5,[('azul','camisa',3.26),None,('sabana','toalla',3.27),('terracota','camisa',3.26),('tela2','pantalon',3.27)])
    for x in(3.1,4.25): W['L1'].box('marcob',x-.02,14.5,1.97,.34,.04,.09); W['L1'].box('lampara',x,14.46,1.98,.3,.04,.07)  # luz de apoyo en cada patio
    lavadero(4.43,4.995,13.95,14.53); p=W['L1']; p.box('blanco',3.83,13.94,.02,.585,.59,.85,.012); q=Pl('L1',4.12,13.94,0)
    for r_,m,d in((.2,'metal',.02),(.155,'vidrio_osc',.03)): t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=28,radius1=r_,radius2=r_,depth=d); bmesh.ops.transform(t,matrix=Matrix.Translation((0,0,.43))@Matrix.Rotation(math.pi/2,4,'X'),verts=t.verts); q.add(t,m)
    p.box('negro',4.14,13.932,.77,.2,.012,.05); p.cyl('metal',3.93,13.95,.78,.022,.04)
    tendedero(3.83,5.0,12.95,4,[('mostaza','camisa',4.15),('sabana','toalla',4.6),('azul','pantalon',4.2),('blanco','camisa',4.6)])

if not PROP: bed('L1',5.03,9.07+1.9,0,180,1.2,1.9,'terracota'); table('L1',5.03,8.72,0,1.0,.36,.74); chair('L1',5.03,8.38,0,180); closet('L1',3.83,11.47,5.0,11.96,0,2.2,3)
else:
    bed('L1',5.62,7.82+1.9,0,180,1.2,1.9,'terracota'); closet('L1',3.82,8.0,4.24,9.9,0,2.2,4,'+x','blanco'); rug('L1',4.36,7.95,4.98,9.5,0); art('L1',6.24,8.8,1.25,-90,.7,.5,'mostaza')
    cocina3('L1',3.82,11.39,5.0,11.96,0,'-y',3); p=W['L1']; p.box('metal',3.95,11.5,.9,.5,.36,.012); p.cyl('metal',4.2,11.9,.9,.012,.28); p.box('metal',4.188,11.75,1.17,.024,.16,.02)
    p.box('negro',4.62,11.46,.9,.32,.44,.012); [p.cyl('marco',4.78,y,.912,.07,.012) for y in(11.57,11.79)]; p.box('metal',4.62,11.6,1.5,.36,.36,.07); p.box('metal',4.72,11.8,1.57,.16,.16,.66)
    fridge('L1',5.67,10.76,6.24,11.32,0,0); cocina3('L1',5.67,10.27,6.24,10.74,0,'-x',1); cocina3('L1',5.92,10.27,6.24,11.32,0,'-x',2,True,h0=1.78,rep=0)
    # barra baja de 1,22 m: separa la cama sin tapar la luz, y sirve de mesa
    p.box('roblegris',5.06,9.84,.0,1.18,.05,.93); p.box('roblegris',5.06,9.89,.0,.04,.36,.93); p.box('nogal',5.02,9.82,.93,1.22,.45,.04,.008); stool('L1',5.3,10.5,0)
    for x_ in(5.35,5.9): p.cyl('marco',x_,10.05,1.62,.006,.63); p.cyl('marco',x_,10.05,1.5,.1,.13,.03,20); p.cyl('lampara',x_,10.05,1.495,.085,.01,n=20)

wc('L1',5.33,13.68,0,-90,'negro'); sink('L1',5.13,13.16,0,-90,.48,.38,'negro'); shower('L1',6.24,14.54,0,180,1.12,.58)
if not PROP: plant('L1',4.1,3.9,0,1.1); W['L1'].box('nogal',3.83,1.2,.42,.35,1.4,.06); W['L1'].box('nogal',3.83,1.25,0,.33,.05,.42); W['L1'].box('nogal',3.83,2.5,0,.33,.05,.42)
if not PROP: W['L1'].box('metal',3.83,.02,1.95,2.4,.16,.14)
# piso 2
z=N
bed('L2',1.35,1.95,z,-0,1.4,1.9,'azul') if 0 else bed('L2',.33+1.9,1.2,z,90,1.4,1.9,'azul'); W['L2'].box('nogal',.33,2.0,z,.4,.4,.5); closet('L2',.31,3.5,2.05,4.07,z,2.24,3,m='crema'); nicho('L2',.29,1.7,3.1,.95+N,1.85+N,1,'blanco'); rug('L2',1.2,.3,2.9,2.3,z); tv('L2',3.47,1.2,z,90,.9)
table('L2',5.2,.15,z,1.8,.65); chair('L2',5.2,.62,z,0); W['L2'].box('negro',4.95,.02,z+.86,.55,.03,.34); W['L2'].box('negro',5.15,.0,z+.74,.14,.12,.13); closet('L2',5.2,3.66,6.47,4.23,z,2.24,2,m='crema'); nicho('L2',6.48,1.4,3.0,.95+N,1.85+N,-1,'blanco'); sofa('L2',3.79+.82,1.6,z,90,1.5,'tela2','azul'); rug('L2',4.3,1.0,5.9,3.0,z,'tela'); plant('L2',6.2,.0,z,1)
bed('L2',4.75,9.5,z,-90,1.5,1.95,'mostaza') if 0 else bed('L2',4.2,9.75,z,-90,1.5,1.9,'mostaza'); W['L2'].box('nogal',5.7,8.52,z,.42,.4,.5); W['L2'].box('nogal',5.7,10.58,z,.42,.4,.5); closet('L2',4.35,7.85,6.14,8.44,z,2.2,4,'+y'); rug('L2',3.7,8.8,5.4,10.8,z); cortina(1,2.98,4.8,11.05,.06,2.17,'x',False); art('L2',2.67,9.9,z+1.1,90,.9,.65,'azul'); nicho('L2',6.15,9.1,10.4,1.25+N,1.95+N,-1,'blanco','arte')
wc('L2',4.075,7.38,z,180,'negro'); sink('L2',4.44,6.18,z,90,.5,.4,'negro')
if PROP: # ducha (0,62 m libres en el DWG) y marco del vidrio hacia la escalera
    shower('L2',3.845,4.455,z,0,.59,.97); mampara('L2',3.845,4.435,5.43,z); p=W['L2']
    OPAL.append(('L2',[(4.5,4.6,z+1.62),(4.5,5.85,z+1.62),(4.5,5.85,z+2.05),(4.5,4.6,z+2.05)]))
    for h in(1.62,2.01): p.box('marcob',4.44,4.6,z+h,.12,1.25,.04)
    for y in(4.6,5.205,5.81): p.box('marcob',4.44,y,z+1.66,.12,.04,.35)
tina('L2',5.02,12.74,6.32,13.64,z); wc('L2',5.25,12.35,z,-90,'negro'); sink('L2',5.02,11.75,z,-90,.5,.42,'negro'); W['L2'].bar('metal',(5.02,12.78,z+1.95),(6.32,12.78,z+1.95),.012)
for i in range(9): W['L2'].box('vazul' if i%2 else 'blanco',5.06+i*.045,12.76+.02*(i%2),z+.35,.046,.02,1.6)
table('L2',.75,9.3,z,.75,2.6,.85); [stool('L2',1.4,y,z) for y in(8.7,9.9)]; W['L2'].box('roble',.31,7.9,z+1.35,.25,2.8,.03); W['L2'].box('roble',.31,7.9,z+1.7,.25,2.8,.03); [W['L2'].box(m,.33,8+i*.33,z+1.38,.18,.2,.16+.03*(i%3)) for i,m in enumerate(['mostaza','azul','maceta','terracota','tela','blanco','azul','mostaza'])]; W['L2'].box('azul',.3,11.4,z,.04,.78,2.1); W['L2'].box('azul',.3,11.39,z,.33,.03,2.1); W['L2'].box('azul',.3,12.15,z,.33,.03,2.1); [W['L2'].box('blanco',.33,11.42,z+h,.3,.73,.03) for h in(.3,.62,.94,1.3,1.66)]; sofa('L2',.32+.82,13.0,z,90,1.4,'tela2','azul'); cortina(1,12.65,14.0,2.68,.06,2.15,'y',False)
# piso 3
z=2*N
cocina3('L3',.16,-.08,.78,1.22,z,'+x',2); cocina3('L3',.16,-.71,2.98,-.1,z,'+y',5); W['L3'].box('negro',.16,.1,z+1.36,.45,.6,.09); counter('L3',3.0,-.06,3.48,1.42,z,'roblegris',1.0); counter('L3',3.5,.95,4.4,1.42,z,'roblegris',1.0); closet('L3',.16,1.24,1.14,2.02,z,2.2,2,'+x'); fridge('L3',1.16,1.3,1.75,2.02,z,0); W['L3'].box('metal',1.6,-.6,z+.9,.55,.4,.012); W['L3'].cyl('metal',1.87,-.66,z+.9,.012,.28); W['L3'].box('negro',.25,.1,z+.9,.45,.55,.01); cocina3('L3',.16,-.7,.48,1.2,z,'+x',4,True,rep=0); stool('L3',3.75,1.75,z); stool('L3',4.2,1.75,z); stool('L3',2.75,.5,z)
sofa('L3',7.12-.82,3.45,z,-90,2.0,'tela','mostaza'); rug('L3',4.6,1.6,6.5,3.6,z); table('L3',5.55,2.5,z,.6,1.0,.38,'nogal'); dining('L3',5.6,4.25,z,1.3,.7,2); plant('L3',6.85,1.25,z,1.3); art('L3',7.13,2.5,z+1.15,-90,1.1,.7,'terracota')
def aro(g,m,x,y,z,R=.1,t=.007,n=12):
    q=[(x+R*math.cos(i*2*math.pi/n),y,z+R*math.sin(i*2*math.pi/n)) for i in range(n)]
    for i in range(n): W[g].bar(m,q[i],q[(i+1)%n],t)
def reja(g,x0,x1,y,z0,z1,nx,nz=1,m='marcob',motivo=3):
    p=W[g]; dx=(x1-x0)/nx; dz=(z1-z0)/nz
    for i in range(nx+1): p.bar(m,(x0+i*dx,y,z0),(x0+i*dx,y,z1),.008)
    for k in range(nz+1): p.bar(m,(x0,y,z0+k*dz),(x1,y,z0+k*dz),.013)
    for i in range(1,nx if motivo<50 else 0,motivo):
        for k in range(nz):
            if (i//motivo+k)%2 and nz>1: continue
            a,b_=x0+(i-1)*dx,x0+(i+1)*dx; c,d=z0+k*dz,z0+(k+1)*dz; p.bar(m,(a,y,c),(b_,y,d),.006); p.bar(m,(a,y,d),(b_,y,c),.006); aro(g,m,(a+b_)/2,y,(c+d)/2,min(dx,dz/2)*.55)
reja('L3',3.95,6.85,-.8,z+.45,z+.95,26 if FAC in(1,2) else 20,1,FM,3 if FAC in(0,3) else 99); plant('L3',6.8,-.3,z,1); acapulco('L3',4.75,.1,z,200); acapulco('L3',6.1,.1,z,165); table('L3',5.45,-.2,z,.4,.4,.5)
if not PROP:
    table('L3',.55,2.95,z,.65,1.3); chair('L3',1.1,2.95,z,-90); W['L3'].box('negro',.3,2.7,z+.86,.03,.5,.32); W['L3'].box('roble',.16,2.3,z+1.5,.22,1.4,.03)
    bed('L3',.68,4.05,z,0,1.0,1.85,'terracota'); 
    wc('L3',1.075,7.28,z,180); sink('L3',1.7,7.5,z,180,.48,.38); shower('L3',.16,6.43,z,0,.53,1.07); W['L3'].box('marco',.69,6.43,z+.05,.03,.04,1.85); W['L3'].box('marco',.69,7.46,z+.05,.03,.04,1.85); W['L3'].box('marco',.69,6.43,z+1.86,.03,1.07,.045); W['L3'].box('vidrio_osc',.7,6.95,z+.1,.01,.52,1.76)
    wc('L3',1.195,7.9,z,0); sink('L3',.58,7.67,z,0,.48,.38); shower('L3',1.6,7.67,z,0,.56,1.07)
    bed('L3',1.75,11.26-1.95,z,0,1.4,1.9,'azul'); W['L3'].box('nogal',.55,10.86,z,.4,.4,.5); art('L3',1.75,11.27,z+1.25,0,.9,.55,'mostaza')
else:
    bed('L3',.69,2.21+1.9,z,180,1.0,1.9,'terracota'); closet('L3',1.25,2.19,2.44,2.69,z,2.2,2,'+y'); table('L3',2.22,3.2,z,.4,.8); chair('L3',1.85,3.2,z,90); art('L3',.16,3.3,z+1.25,90,.7,.5,'mostaza')
    bed('L3',.69,6.92-1.9,z,0,1.0,1.9,'azul'); closet('L3',1.25,6.43,2.44,6.93,z,2.2,2,'-y'); table('L3',2.22,5.9,z,.4,.8); chair('L3',1.85,5.9,z,90); art('L3',.16,5.8,z+1.25,90,.7,.5,'azul')
    for x0,wx,wr in((.15,1.24,90),(1.35,1.36,-90)):
        shower('L3',x0+.01,7.05,z,0,1.08,.78); [W['L3'].box('marco',a_,7.83,z+.05,.03,.03,1.85) for a_ in(x0+.01,x0+.54,x0+1.06)]; W['L3'].box('marco',x0+.01,7.83,z+1.88,1.08,.03,.03); GL.append((2,[(x0+.54,7.845,z+.05),(x0+1.08,7.845,z+.05),(x0+1.08,7.845,z+1.88),(x0+.54,7.845,z+1.88)])); wc('L3',wx-.2*(1 if wr>0 else -1),8.09,z,wr); sink('L3',wx,8.5,z,wr,.4,.36)
    bed('L3',1.95,11.26-1.95,z,0,1.4,1.9,'mostaza'); W['L3'].box('nogal',2.75,10.86,z,.4,.4,.5); closet('L3',.16,9.95,.68,11.27,z,2.2,3,'+x'); art('L3',1.95,11.27,z+1.25,0,.9,.55,'terracota')
    for x0,y0,x1,y1 in CLAR[:-1]:
        p=W['ROOF']; t=.07
        for q_ in((x0-t,y0-t,x1-x0+2*t,t),(x0-t,y1,x1-x0+2*t,t),(x0-t,y0,t,y1-y0),(x1,y0,t,y1-y0)): p.box('marcob',q_[0],q_[1],P,q_[2],q_[3],.16)
        p.box('marcob',(x0+x1)/2-.015,y0,P+.12,.03,y1-y0,.03); GL.append((3,[(x0,y0,P+.14),(x1,y0,P+.14),(x1,y1,P+.14),(x0,y1,P+.14)]))
if PROP: # techo opalino de la escalera, mismo sistema del parqueadero: perfiles oscuros y lamina que deja pasar la luz
    x0,y0,x1,y1=CLAR[-1]; p=W['ROOF']; t=.07
    for q_ in((x0-t,y0-t,x1-x0+2*t,t),(x0-t,y1,x1-x0+2*t,t),(x0-t,y0,t,y1-y0),(x1,y0,t,y1-y0)): p.box('marcob',q_[0],q_[1],P,q_[2],q_[3],.16)
    for k in(1,2): p.box('marcob',x0,y0+(y1-y0)*k/3-.02,P+.06,x1-x0,.04,.07)
    for k in range(3): p.box('marcob',(x0+x1)/2-.02,y0+(y1-y0)*k/3+(.02 if k else 0),P+.06,.04,(y1-y0)/3-(.04 if k==1 else .02),.07)
    OPAL.append(('ROOF',[(x0,y0,P+.14),(x1,y0,P+.14),(x1,y1,P+.14),(x0,y1,P+.14)]))
    p=W['L3']; p.box('marcob',7.11,6.2,z+1.85,.04,.24,.09); p.box('lampara',7.07,6.22,z+1.86,.05,.2,.07)  # aplique para la noche
bed('L3',2.1,13.85,z,90,1.4,1.9,'mostaza'); closet('L3',.16,11.95,.72,13.0,z,2.15,3,'+x'); 
fridge('L3',5.16,10.6,5.82,11.32,z,0); cocina3('L3',5.85,10.75,7.13,11.32,z,'-y',2); cocina3('L3',6.56,9.84,7.13,10.75,z,'-x',2); counter('L3',5.54,9.33,7.13,9.83,z,'roblegris',1.0); cocina3('L3',5.85,11.0,7.13,11.32,z,'-y',3,True,rep=2); stool('L3',5.9,9.05,z); stool('L3',6.5,9.05,z); W['L3'].box('metal',6.0,10.85,z+.9,.45,.35,.012)
sofa('L3',3.68+.82,8.95,z,90,1.8,'tela2','terracota'); cortina(2,3.0,4.75,12.36,.7,2.15,lados=False); cortina(2,12.75,14.35,2.72,.7,2.15,'y',False); rug('L3',4.3,8.7,5.4,10.8,z); W['L3'].cyl('nogal',5.0,9.85,z+.36,.32,.04); W['L3'].cyl('marco',5.0,9.85,z,.03,.36); plant('L3',3.95,11.1,z,1)
wc('L3',5.42,13.2,z,-90); shower('L3',6.54,14.64,z,180,1.33,1.05); mampara('L3',5.21,6.54,13.58,z); sink('L3',6.54,12.85,z,90,.45,.38)
# lamparas
LUZ=[(0,1.9,2,9),(0,1.7,8.7,14),(0,1.6,12.9,7),(0,2.9,5.2,5),(0,5.0,2.2,9),(0,4.2,5.8,5),(0,5.6,5.2,5),(0,5.0,9.4,10),(0,5.7,13.4,3),(1,2.0,1.4,11),(1,5.1,1.8,13),(1,2.95,5.2,7),(1,1.35,9,10),(1,1.6,13.3,7),(1,4.4,9.6,13),(1,4.05,6.3,2.5),(1,5.6,12.4,3.5),(1,5.6,5.0,6),(2,1.9,.5,8),(2,5.6,2.6,14),(2,2.9,4.6,7),(2,1.1,3.0,4),(2,1.3,5.2,5),(2,1.4,7,2.5),(2,1.0,8.2,2.5),(2,1.9,10.1,9),(2,1.4,13.1,9),(2,5.3,9.2,13),(2,4.7,11.9,4),(2,5.8,13.3,3.5),(2,4.05,5.6,3),(2,5.4,6.3,8),(2,5.4,0,3)]
if PROP: LUZ[LUZ.index((0,5.0,9.4,10))]=(0,5.0,9.4,10); LUZ=[l for l in LUZ if l[:3] not in((2,5.4,6.3),(2,1.1,3.0),(2,1.3,5.2),(2,1.4,7),(2,1.0,8.2),(2,1.9,10.1))]+[(2,1.9,4.05,6),(2,1.9,5.05,6),(2,.7,7.5,2.5),(2,1.9,7.5,2.5),(2,1.85,10.6,9)]
for l,x,y,_ in LUZ: W[f'L{l+1}'].cyl('lampara',x,y,l*N+T-.025,.13,.02,n=20)
# exterior: calle de las fotos
def tejas(g,x0,x1,y0,y1,z0,z1,paso=.19,m='teja',r0=.085):
    'hilera de tejas de barro, de (y0,z0) a (y1,z1)'
    k=max(1,round((x1-x0)/paso)); d=Vector((0,y1-y0,z1-z0)); L=d.length; R=d.to_track_quat('Z','X').to_matrix().to_4x4()
    for i in range(k):
        t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=10,radius1=r0,radius2=r0*1.12,depth=L+.02); bmesh.ops.transform(t,matrix=Matrix.Translation((x0+(i+.5)*(x1-x0)/k,(y0+y1)/2,(z0+z1)/2))@R,verts=t.verts); W[g].add(t,m)
    W[g].bar(m,(x0,y0,z0-.02),(x1,y0,z0-.02),.03)
def copete(g,x0,x1,yc,z,m='teja'): tejas(g,x0,x1,yc,yc-.34,z+.13,z+.0,m=m); tejas(g,x0,x1,yc,yc+.34,z+.13,z+.0,m=m)
if not PROP: copete('L1',0,1.5,-3.35,2.02); copete('L1',1.45,6.6,-3.35,2.24)
def tejasy(g,y0,y1,xc,z,s_):
    k=round((y1-y0)/.19)
    for i in range(k):
        t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=10,radius1=.085,radius2=.095,depth=.36); bmesh.ops.transform(t,matrix=Matrix.Translation((xc+s_*.12,y0+(i+.5)*(y1-y0)/k,z+.05))@Matrix.Rotation(s_*math.radians(105),4,'Y'),verts=t.verts); W[g].add(t,'teja')
if not PROP: tejasy('L1',-3.0,-.95,.15,2.04,1); tejasy('L1',-3.0,-.95,6.4,2.04,-1)
if FAC in(1,2): W['ROOF'].box('bronce',-.03,-1.0,P+.52,7.36,.32,.1)  # remate recto y delgado
else: tejas('ROOF',0,7.3,-.72,-1.06,P+.66,P+.53); W['ROOF'].box('techo',0,-.9,P+.5,7.3,.25,.06)
if FAC: # frente del piso 3: ventana y balcon reunidos en una sola franja
    g=W['L3']; z=2*N; a,b_,c,d=.72,6.93,z+.37,z+2.12
    if FAC<3:
        for q0 in((a,-1.0,c,b_-a,.13,.05),(a,-1.0,d,b_-a,.13,.05),(a,-1.0,c,.05,.13,d-c+.05),(b_-.05,-1.0,c,.05,.13,d-c+.05)): g.box('bronce',*q0)
    if FAC==1: # listones verticales entre ventana y balcon y bajo la ventana
        g.box('bronce',.77,-.885,c+.05,2.63,.015,1.05-.42); g.box('bronce',3.4,-.885,c+.05,.55,.015,d-c-.05)
        n=24
        for i in range(n): g.box('liston',.79+i*(2.6/n),-.935,c+.05,.06,.05,1.05-.42)
        for i in range(5): g.box('liston',3.41+i*.1083,-.935,c+.05,.06,.05,d-c-.05)
    else: # paneles de piedra miel, como los del piso 2
        g.box('arenisca',.8,-.9,z+.45,2.6,.03,.57)
        if FAC==2: g.box('arenisca',3.44,-.9,z+.45,.47,.03,d-z-.47)
    if FAC==3: g.box('marfil',.72,-.93,z+1.0,2.76,.06,.05)
# reja principal y ventana del antejardin
for a,b_ in(() if PROP else ((1.83,2.9),(2.94,4.0),(4.04,5.1),(5.14,6.22))): reja('L1',a,b_,-3.36,.06,1.98,4,3)
if not PROP: reja('L1',.55,1.35,-3.35,.75,1.6,6,2); W['L1'].box('marcob',3.86,-3.4,.75,.22,.05,.5)
# puertas blancas vidriadas del garaje (abiertas) y montante
def hoja(x,y,ang,wd):
    p=Pl('L1',x,y,0,ang); 
    for a in(0,wd-.07): p.box('marcob',a,-.02,.02,.07,.04,2.0)
    for h in(.02,.36,.9,1.44,1.95): p.box('marcob',0,-.02,h,wd,.04,.07)
    p.box('marcob',.05,-.012,.05,wd-.1,.024,.35)
if not PROP: hoja(3.86,-.02,-93,.6); hoja(3.92,-.02,-86,.58); hoja(6.2,-.02,-88,.6); hoja(6.14,-.02,-95,.58)
W['L1'].box('marcob',3.81,.03,2.02,2.44,.08,.08); [W['L1'].box('marcob',x,.03,0,.05,.08,2.05) for x in(3.81,6.2)]
# antejardin
s=W['L1']
if not PROP: s.box('piedra',.3,-1.0,0,1.5,.1,.28); s.box('cesped',.32,-3.24,.0,1.4,2.2,.05)
if not PROP: [plant('L1',x,y,.02,k) for x,y,k in((.55,-3.0,.9),(1.0,-3.05,.8),(1.45,-3.0,.9),(.5,-.6,1.1))]
for i in range(0 if PROP else 14): Pl('L1',.55+.07*i,-2.98+.05*(i%3),0).ball('flor',0,0,.75+.12*(i%4),.035)
# carro: compacto plateado
p=Pl('L1',2.92,-2.11,0,0) if PROP else Pl('L1',3.95,-2.22,0,180)
# carroceria real simplificada (ver vehiculos.py); el material de cada cara sale de su textura
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from vehiculos import auto
AUTO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'auto'); esc=bpy.context.scene
for o in auto(AUTO,esc,Matrix.Identity(4),fino=False):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); t=bmesh.new(); t.from_mesh(me); t.transform(o.matrix_world); mm=o.data.materials[0].name
    if 'pintura' in mm: p.add(t,'autot')
    else: p.add(t,'vidrio_osc' if 'vidrio' in mm else 'llanta' if 'goma' in mm else 'metal' if 'rin' in mm else 'negro')
    e.to_mesh_clear()
# parqueadero cerrado y depositos (propuesta). Interior del DWG: x .30-6.25, y -3.45-0; cupo del DWG: x .42-5.42, y -3.31--.91
if PROP:
    g=W['L1']; yp=-3.45; hp=2.2
    for x0,y0,a_,b_ in((.42,-3.31,5.0,.06),(.42,-.97,5.0,.06),(.42,-3.31,.06,2.4),(5.36,-3.31,.06,2.4)): g.box('blanco',x0,y0,.002,a_,b_,.004)
    def hoja_porton(x0,x1,puerta=False):
        L_h=x1-x0
        # casi todo vidrio satinado: perfiles de 4,5 cm, zocalo de 22 cm y lamina de 0,27 a 1,88 m
        for a in(x0+.008,x1-.053): g.box(FM,a,yp+.02,.03,.045,.07,hp-.05)
        for h in(.225,1.88,hp-.065): g.box(FM,x0+.012,yp+.025,h,L_h-.024,.06,.045)
        g.box(FM,x0+.05,yp+.035,.03,L_h-.1,.045,.2)
        if OSCURA: # barras verticales finas en todo el porton
            n=round((x1-x0-.106)/.105); [g.box(FM,x0+.053+i*(x1-x0-.106)/n-.007,yp+.004,.27,.014,.022,1.61) for i in range(1,n)]
        elif FAC==1 and puerta: # puerta peatonal en listones tipo madera, separados para que pase la luz
            n=9; [g.box('liston',x0+.058+i*(x1-x0-.11)/n,yp+.02,.27,.05,.035,1.61) for i in range(n)]
        elif FAC==1: # lineas horizontales finas, como las estrias de la piedra del piso 2
            for h in(.54,.81,1.075,1.34,1.61): g.box(FM,x0+.053,yp+.03,h-.007,x1-x0-.106,.022,.014)
        elif FAC==2: # barras verticales finas en grupos
            for c in((.25,.75) if not puerta else(.5,)):
                for d in(-.09,-.045,0,.045,.09): g.box(FM,x0+c*(x1-x0)+d-.006,yp+.03,.27,.012,.022,1.61)
        else: reja('L1',x0+.053,x1-.053,yp+.035,1.25,1.88,4 if puerta else 6,1,FM)  # mismo dibujo de la reja del balcon, solo arriba
        OPAL.append(('L1',[(x0+.053,yp+.06,.27),(x1-.053,yp+.06,.27),(x1-.053,yp+.06,1.88),(x0+.053,yp+.06,1.88)]))
        for k in range(4): lado(g,FM,[(x0+.07,1.92+k*.056),(x1-.07,1.92+k*.056),(x1-.07,1.95+k*.056),(x0+.07,1.95+k*.056)],yp+.03,yp+.09,0)  # rejilla de ventilacion
        if puerta: g.box('negro',x0+.1,yp-.03,1.0,.03,.05,.16); g.box('negro',x0+.1,yp+.1,1.0,.03,.05,.16)
    for k in range(4): hoja_porton(.3+k*1.28,.3+(k+1)*1.28)
    hoja_porton(5.42,6.25,True)
    # cubierta: viga al frente, vigas inclinadas y lamina opalina; sube de 2,45 a 2,85 hasta la fachada
    t=W['TECHO']; t.box('bronce' if OSCURA else 'piedra',0,-3.45,2.2,6.55,.2,.33); za=lambda y:2.62+(y+3.45)/(3.45-.69)*.35
    for x0,x1 in((0,.3),(6.25,6.55)):
        b=G['TECHO']; pts=[(-3.25,2.2),(-.69,2.2),(-.69,za(-.69)),(-3.25,za(-3.25))]; A=[b.verts.new((x0,y,z)) for y,z in pts]; B_=[b.verts.new((x1,y,z)) for y,z in pts]
        fs=[b.faces.new(A),b.faces.new(B_[::-1])]+[b.faces.new((A[i],B_[i],B_[(i+1)%4],A[(i+1)%4])) for i in range(4)]
        for f in fs: f.material_index=mi['piedra']
        bmesh.ops.recalc_face_normals(b,faces=fs)
    xs=[.3+5.95*k/5 for k in range(6)]
    for x in xs: t.bar(FM,(min(max(x,.34),6.21),-3.3,za(-3.3)-.05),(min(max(x,.34),6.21),-.7,za(-.7)-.05),.04)
    for y in(-2.6,-1.75,-.75): t.bar(FM,(.3,y,za(y)-.03),(6.25,y,za(y)-.03),.022)
    for k in range(5): OPAL.append(('TECHO',[(xs[k],-3.45,za(-3.45)+.01),(xs[k+1],-3.45,za(-3.45)+.01),(xs[k+1],-.69,za(-.69)+.01),(xs[k],-.69,za(-.69)+.01)]))
    if FAC in(1,2): t.box('bronce',-.04,-3.72,2.5,6.63,.55,.07)  # visera recta
    else: tejas('TECHO',-.05,6.6,-3.18,-3.74,2.56,2.42)  # alero de teja de barro, igual al remate del piso 3
    for x in(.15,6.4): t.bar('piedra',(x,-3.2,za(-3.2)+.02),(x,-.7,za(-.7)+.02),.06)
    # tres depositos de 1,00 x 0,60 y una moto
    closet('L1',3.815,.2,4.41,2.0,0,2.2,2,'+x',m='roblegris'); [g.box('negro',4.41,.2+k*.9+.78,1.0,.03,.03,.14) for k in range(2)]
    closet('L1',5.65,2.4,6.245,3.3,0,2.2,1,'-x',m='roblegris'); g.box('negro',5.62,2.5,1.0,.03,.03,.14)
    # division en el hueco de 2,22 m entre la sala y el lado derecho: vidrio acanalado opalino entre listones de madera; pasa la luz, no la vista
    OPAL.append(('L1e',[(3.66,2.1,.1),(3.66,4.24,.1),(3.66,4.24,2.05),(3.66,2.1,2.05)]))
    g.box('nogal',3.6,2.06,.002,.12,2.22,.098); g.box('nogal',3.6,2.06,2.05,.12,2.22,.048)
    for y in(2.06,4.24): g.box('nogal',3.6,y,.1,.12,.04,1.95)
    ys=[]; y=2.1+.045
    while y<3.17: ys.append(y); y+=.05+.085*((y-2.1)/1.07)**1.3
    for y in ys+[6.34-y for y in ys]:
        for x in(3.605,3.685): g.box('nogal',x,y-.011,.1,.03,.022,1.95,.003)
    for x in(3.495,3.81): # filo de madera del vano, como hoy
        for y in(2.0,4.28): g.box('puerta',x,y,.0,.015,.06,2.16)
        g.box('puerta',x,2.06,2.1,.015,2.22,.06)
    for x0,y0,a_,b_ in((5.35,.28,.05,2.05),(5.35,.28,.88,.05),(5.35,2.28,.88,.05)): g.box('blanco',x0,y0,.002,a_,b_,.003)
    m=Pl('L1',5.82,1.3,0,90)
    for a in(-.66,.66):
        for R_,d_,m_ in((.29,.1,'llanta'),(.19,.11,'metal')):
            q0=bmesh.new(); bmesh.ops.create_cone(q0,cap_ends=True,segments=22,radius1=R_,radius2=R_,depth=d_); bmesh.ops.transform(q0,matrix=Matrix.Translation((a,0,.29))@Matrix.Rotation(math.pi/2,4,'X'),verts=q0.verts); m.add(q0,m_)
    lado(m,'faro',[(-.05,.62),(.38,.66),(.42,.86),(.1,.92),(-.1,.8)],-.14,.14,.05); lado(m,'negro',[(-.85,.78),(-.05,.74),(-.05,.84),(-.8,.9)],-.13,.13,.04); lado(m,'metal',[(-.25,.25),(.28,.25),(.3,.6),(-.2,.6)],-.13,.13,.04); lado(m,'faro',[(-.9,.66),(-.35,.6),(-.3,.76),(-.88,.8)],-.1,.1,.03)
    m.bar('metal',(.66,.07,.29),(.42,.07,.95),.022); m.bar('metal',(.66,-.07,.29),(.42,-.07,.95),.022); m.bar('negro',(.4,-.34,1.02),(.4,.34,1.02),.018); m.bar('metal',(-.66,.09,.29),(-.1,.09,.4),.02); m.ball('blanco',.52,0,.88,.09); m.bar('metal',(-.75,-.15,.3),(.1,-.15,.26),.035)
    SOLX+=[(3.6,2.06,3.72,4.28,0,2.2),(5.65,2.4,6.25,3.3,0,2.2),(5.02,9.82,6.24,10.27,0,.97),(2.83,13.98,3.71,14.55,0,1),(3.83,13.94,5.0,14.55,0,1),(.3,-3.45,6.25,-3.33,0,2.2),(3.81,.2,4.41,2.0,0,2.2),(5.5,.35,6.2,2.3,0,1.1),(.95,-2.95,4.9,-1.27,0,1.45),(0,-3.45,.3,0,0,2.2),(6.25,-3.45,6.55,0,0,2.2)]
# suelo
s=W['SITE']; s.box('hormigon',-34,-3.45,-.45,76,45,.27); s.box('acera',-34,-5.6,-.3,35,2.15,.16); s.box('gres',1.0,-5.6,-.3,6.0,2.15,.17); s.box('acera',7.0,-5.6,-.3,35,2.15,.16); s.box('calle',-34,-12.5,-.42,76,6.9,.2); s.box('acera',-34,-14.6,-.3,76,2.1,.16); s.box('hormigon',-34,-46,-.45,76,31.4,.28)
s.box('gres',1.5,-5.3,-.13,2.4,.08,.16); s.box('gres',1.5,-4.4,-.13,2.4,.08,.16); s.box('gres',1.5,-5.22,-.13,.08,.82,.16); s.box('gres',3.82,-5.22,-.13,.08,.82,.16); s.box('cesped',1.58,-5.22,-.13,2.24,.82,.12); s.box('cesped',7.2,-5.4,-.14,3.2,1.0,.03); s.box('cesped',-7,-5.4,-.14,3.6,1.0,.03)
[s.box('linea',-34+i*6,-9.1,-.219,3.4,.1,.002) for i in range(13)]
# vecinos
s=W['VEC']
def casa(x0,x1,y,h,m,m2,mw='marco',atras=14.8,pisos=2,s_=1):
    yb=y+atras*s_; s.box(m,x0,min(y,yb),-.2,x1-x0,abs(yb-y),h+.2); f=y-.04 if s_>0 else y
    for k in range(pisos):
        z=.25+k*2.45; L=x1-x0
        for a in(.08,.54):
            s.box('vidrio_osc',x0+L*a,f,z+.75,L*.38,.04,1.15)
            for u in(0,.33,.66,1): s.box(mw,x0+L*a+(L*.38-.05)*u,f-.02*s_,z+.75,.05,.06,1.15)
            for v in(.72,1.88): s.box(mw,x0+L*a,f-.02*s_,z+v,L*.38,.06,.05)
        if k: s.box(m2,x0+.1,f+.01,z-.05,L-.2,.03,.72)
casa(-6.6,-.03,-.45,4.95,'verde','verde','marco'); s.box('techo',-6.7,-.75,4.95,6.68,15,.1); s.box('blanco',-6.6,-3.45,-.2,1.2,.2,2.2); s.box('blanco',-.5,-3.45,-.2,.46,.2,2.4); s.box('marco',-5.4,-3.4,0,4.9,.06,1.9); tejas('VEC',-6.6,-.03,-3.35,-3.7,2.35,2.2)
casa(7.34,13.6,-.45,4.8,'vgris','vgris','marcob'); tejas('VEC',7.34,13.6,-.3,-.8,4.98,4.85,m='techo'); s.box('vgris',7.34,-3.45,-.2,3.6,.2,1.7); s.box('blanco',10.94,-3.45,-.2,.2,.2,2.3); reja('VEC',11.14,13.6,-3.35,0,2.0,12,2,'marco'); tejas('VEC',10.9,13.6,-3.35,-3.65,2.3,2.2); tejas('VEC',7.34,10.9,-3.35,-3.6,1.62,1.52)
s.box('vecino',6.57,.6,-.2,.75,14.2,2.4)
casa(-13.2,-6.7,-.6,7.2,'ladrillo','vecino','marcob',pisos=3); casa(13.7,20,-.3,5,'vecino','ladrillo'); casa(20.1,26.5,-.6,7.4,'blanco','vazul',pisos=3); casa(-19.8,-13.3,-.4,5,'vecino','verde')
for i,(m,m2,k) in enumerate((('ladrillo','vecino',3),('vazul','blanco',2),('vazul','vazul',2),('vecino','ladrillo',2),('blanco','vazul',3),('ladrillo','ladrillo',2),('vgris','verde',2))): casa(-20+i*6.6,-13.5+i*6.6,-18,2.45*k+.1,m,m2,'marcob',10,k,-1); s.box('vecino',-20+i*6.6,-14.8,-.2,6.5,.15,1.3); tejas('VEC',-20+i*6.6,-13.5+i*6.6,-18.1,-17.6,2.45*k+.3,2.45*k+.12)
for i in range(6): s.box(('ladrillo','vecino','vgris')[i%3],-20+i*7.2,17+i%2,-.2,7,9,5+2.4*(i%2))
# poste, cables, arboles
def poste(x,y):
    s.bar('hormigon',(x,y,-.2),(x,y,8.2),.11); s.bar('hormigon',(x-.7,y,7.6),(x+.7,y,7.6),.04); s.bar('metal',(x,y,7.2),(x,y-1.4,7.7),.03); s.box('metal',x-.12,y-1.7,7.65,.24,.45,.1)
poste(8.6,-5.2); poste(-14,-5.2); poste(20,-5.2); poste(-3,-14.4)
for a,b_,h in((-14,8.6,7.6),(8.6,20,7.6),(-14,8.6,7.1),(8.6,20,7.1)):
    for d in(-.6,0,.6):
        q=[(a+(b_-a)*i/10,-5.2+d*.15,h-.55*(1-(2*i/10-1)**2)+d*.12) for i in range(11)]
        for i in range(10): s.bar('negro',q[i],q[i+1],.008)
def arbol(x,y,h,R,flor=0):
    rn=np.random.default_rng(int(abs(x)*10)); p=Pl('VEC',x,y,-.14)
    for k in range(3): p.bar('nogal',(0,0,0),(R*.45*math.cos(k*2.1),R*.45*math.sin(k*2.1),h),.06)
    for i in range(60):
        v=rn.normal(size=3); v/=np.linalg.norm(v); d=R*rn.uniform(.45,1); t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=1,radius=R*rn.uniform(.16,.27)); bmesh.ops.transform(t,matrix=Matrix.Translation((v[0]*d,v[1]*d,h+R*.35+v[2]*d*.62)),verts=t.verts); p.add(t,'planta')
        if flor and i%2: p.ball('flor',v[0]*d*1.22,v[1]*d*1.22,h+R*.35+v[2]*d*.8,.07)
arbol(-4.6,-4.9,2.0,1.6,1); arbol(12.8,-4.9,2.2,1.3); arbol(1.5,-15.0,1.3,.9,1); arbol(9.5,-15.2,2.0,1.3); arbol(-9,-15.2,1.8,1.2)
# ---------- a objetos Blender
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats=[]
for n,(c,t_,m_,_a,_b) in MAT.items():
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*[v**1.0 for v in c],1); b.inputs['Roughness'].default_value=.9
    if n=='lampara': b.inputs['Emission Color'].default_value=(1,.9,.75,1); b.inputs['Emission Strength'].default_value=1.5
    mats.append(m)
objs=[]
for g,b in G.items():
    b.normal_update(); me=bpy.data.meshes.new(g); uv=b.loops.layers.uv.new('UVMap')
    for f in b.faces:
        s_=MAT[names[f.material_index]][2]; n=f.normal; a=max(range(3),key=lambda i:abs(n[i]))
        for L in f.loops:
            c=L.vert.co; L[uv].uv=((c.x,c.y) if a==2 else (c.y,c.z) if a==0 else (c.x,c.z)); L[uv].uv/=s_
            if names[f.material_index]=='autot': L[uv].uv=L[b.loops.layers.uv['AU']].uv
    if 'AU' in b.loops.layers.uv: b.loops.layers.uv.remove(b.loops.layers.uv['AU'])
    b.to_mesh(me); 
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(g,me); sc.collection.objects.link(o); objs.append(o); print(g,len(me.polygons))
import json
json.dump({'mat':MAT,'glass':GL,'velo':VELO,'solid':[[float(v) for v in b] for b in allb+SOLX],'luz':LUZ,'opal':OPAL},open(f'{OUT}/datos.json','w'))
# ---------- luz y horneado
if OPAL: # la lamina opalina difunde el sol: solo participa en el calculo de luz
    me=bpy.data.meshes.new('opal'); vs=[p for _,q_ in OPAL for p in q_]; me.from_pydata(vs,[],[tuple(range(4*k,4*k+4)) for k in range(len(OPAL))]); m=bpy.data.materials.new('opal'); m.use_nodes=True; nt=m.node_tree; tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.88,.90,.90,1); nt.links.new(tr.outputs[0],nt.nodes['Material Output'].inputs[0]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('opal',me))
su=bpy.data.lights.new('sol','SUN'); su.energy=8.0; su.angle=.018; su.color=(1,.94,.86); so=bpy.data.objects.new('sol',su); so.rotation_euler=(math.radians(46),0,math.radians(32)); sc.collection.objects.link(so)
wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; wo.node_tree.nodes['Background'].inputs[0].default_value=(.62,.78,1,1); wo.node_tree.nodes['Background'].inputs[1].default_value=1.15
for l,x,y,p_ in LUZ:
    a=bpy.data.lights.new('l','AREA'); a.shape='DISK'; a.size=.5; a.energy=p_*3.0; a.color=(1,.975,.94); o=bpy.data.objects.new('l',a); o.location=(x,y,l*N+T-.05); sc.collection.objects.link(o)
if PROP: # lámparas colgantes sobre la barra del loft y luz de la campana
    for x,y,z in((5.35,10.05,1.48),(5.9,10.05,1.48),(4.8,11.72,1.48),(3.25,14.3,1.96),(4.4,14.3,1.96),(3.25,12.6,2.3),(4.4,12.6,2.3)): a=bpy.data.lights.new('l','AREA'); a.shape='DISK'; a.size=.16; a.energy=5; a.color=(1,.94,.84); o=bpy.data.objects.new('l',a); o.location=(x,y,z); sc.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/casa.blend')
if '--bake' in sys.argv:
    i=sys.argv.index('--bake'); size,sp=int(sys.argv[i+1]),int(sys.argv[i+2]); import time; t0=time.time()
    vl=bpy.context.view_layer; todos=objs
    if PROP: objs=[o for o in objs if o.name in('L1','L2','L3','ROOF','TECHO')]
    for o in objs: o.select_set(True); o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=o.data.uv_layers['LM']
    vl.objects.active=objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    # el exterior lejano ocupa menos textura: se escala despues de desplegar
    bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for me,esc in[(o.data,.12 if o.name=='SITE' else .07) for o in objs if o.name in('SITE','VEC')]: a=np.empty(len(me.loops)*2,np.float32); me.uv_layers['LM'].data.foreach_get('uv',a); me.uv_layers['LM'].data.foreach_set('uv',a*esc)
    ci=mi['corte']
    for o in objs:
        for p_ in o.data.polygons:
            if p_.material_index==ci:
                for li in p_.loop_indices: d=o.data.uv_layers['LM'].data[li]; d.uv=d.uv*.01
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='FRACTION',margin=2.5/size,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('uv',time.time()-t0,flush=True)
    im=bpy.data.images.new('LM',size,size,float_buffer=True)
    for m in mats:
        nt=m.node_tree; nn=nt.nodes.new('ShaderNodeTexImage'); nn.image=im; nt.nodes.active=nn
    for o in todos:
        if o.name=='VEC': o.visible_diffuse=False; o.visible_shadow=False
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=sp; sc.cycles.use_denoising=False; sc.cycles.diffuse_bounces=5; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=6; sc.cycles.caustics_reflective=False
    b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=3
    bpy.ops.object.bake(type='DIFFUSE'); print('bake',time.time()-t0,flush=True)
    a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/lm.npy',a.reshape(size,size,4)[::-1,:,:3].astype(np.float16))
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/casa.glb',use_selection=True,export_materials='EXPORT',export_yup=True,export_normals=True); print('fin',time.time()-t0)
