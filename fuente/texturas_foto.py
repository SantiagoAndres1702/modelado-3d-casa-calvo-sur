"""Texturas con fotos reales (Poly Haven, licencia CC0) y su relieve.
uso: python3 texturas_foto.py CARPETA_FOTOS visor/tex   (fotos: NOMBRE_d/_n/_r.jpg de 1k; ver ORIGEN_TEXTURAS.txt)
Conserva el despiece, la escala y el color medio de cada acabado elegido: solo cambia el grano.
Salidas: K.jpg (color) y rel/K.jpg (R,G inclinacion de la superficie; B rugosidad)."""
import numpy as np,cv2,sys,os
from scipy.spatial import cKDTree
F,D=sys.argv[1:3]; os.makedirs(D+'/rel',exist_ok=True)
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); srg=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
C=lambda *c:np.array(c)/255.
_c={}
def foto(k,m,metros,rep,n,gira=0):
    "foto a la escala real: n pixeles = rep metros. Devuelve detalle de color (media 1), inclinacion y rugosidad"
    q=(k,m,rep,n,gira)
    if q in _c: return _c[q]
    s=max(8,round(n*metros/rep)); g=lambda x:cv2.resize(cv2.imread(f'{F}/{k}_{x}.jpg').astype(np.float32)[...,::-1]/255,(s,s),interpolation=cv2.INTER_AREA if s<1024 else cv2.INTER_CUBIC)
    d,e,r=g('d'),g('n'),g('r')[...,0]
    d=d/d.mean((0,1)); l=cv2.resize(d,(32,32),interpolation=cv2.INTER_AREA); l=cv2.GaussianBlur(np.tile(l,(3,3,1)),(0,0),5.8); d=d/cv2.resize(l,(3*s,3*s),interpolation=cv2.INTER_CUBIC)[s:2*s,s:2*s]   # sin manchas grandes que delaten la repeticion
    e=e*2-1; e=np.stack([e[...,0],-e[...,1]],-1)/np.maximum(e[...,2:],.3)
    l=cv2.GaussianBlur(np.tile(cv2.resize(e,(32,32),interpolation=cv2.INTER_AREA),(3,3,1)),(0,0),2.); e=e-cv2.resize(l,(3*s,3*s),interpolation=cv2.INTER_CUBIC)[s:2*s,s:2*s]
    if gira: d=np.rot90(d).copy(); r=np.rot90(r).copy(); e=np.rot90(e); e=np.stack([e[...,1],-e[...,0]],-1)
    _c[q]=(d,e,r/r.mean()); return _c[q]
def ruido(n,sx,sy,sem=1):
    f=np.fft.fftfreq(n)*n; v=np.fft.ifft2(np.fft.fft2(np.random.default_rng(sem).normal(size=(n,n)))*np.exp(-(f[None,:]/sx)**2-(f[:,None]/sy)**2)).real; return v/v.std()
def inclina(h): return -np.stack([np.roll(h,-1,1)-np.roll(h,1,1),np.roll(h,-1,0)-np.roll(h,1,0)],-1)/2
def guarda(k,a,e,r,q=82,nr=512):
    v=cv2.imread(f'{D}/{k}.jpg'); 
    if a is not None:
        a=np.clip(a,0,1)
        if v is not None: # mismo color medio que el acabado aprobado
            m=lin(v[...,::-1]/255.).mean((0,1)); 
            for _ in range(3): a=np.clip(srg(np.clip(lin(a)*m/lin(a).mean((0,1)),0,1)),0,1)
        cv2.imwrite(f'{D}/{k}.jpg',(a[...,::-1]*255+.5).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,q])
    if e is None: return
    m=np.dstack([np.clip(e*.5+.5,0,1),np.clip(np.broadcast_to(r,e.shape[:2]),0,1)]).astype(np.float32); m=cv2.resize(m,(nr,nr),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{D}/rel/{k}.jpg',(m[...,::-1]*255+.5).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
def piezas(ix,iy,ids,P,sem):
    "cada pieza muestra un pedazo distinto de la foto"
    d,e,r=P; s=len(d); R=np.random.default_rng(sem).integers(0,s,(ids.max()+1,2)); y=(iy+R[ids,0])%s; x=(ix+R[ids,1])%s; return d[y,x],e[y,x],r[y,x]
def bisel(dist,w): return np.clip(dist/w,0,1)**.5   # 0 en la junta, 1 en la pieza
def listones(k,n,rep,nb,pal,junta,var,P,rug,g=1.,cortes=2,ef=.6,hondo=2.2):
    r=np.random.default_rng(len(k)); y,x=np.mgrid[0:n,0:n]; h=n/nb; f=(x//h).astype(int); s=r.integers(0,n,nb)[f]; yy=(y+s)%n; c=(yy*cortes//n).astype(int); id_=f*cortes+c
    b=np.array(pal)[r.integers(0,len(pal),nb*cortes)[id_]]*(1+r.normal(0,var,nb*cortes))[id_][...,None]
    d,e,ro=piezas(x,y,id_,P,3); L=n//cortes; q=np.minimum(np.minimum(x%h,h-1-x%h)+.5,np.minimum(yy%L,L-1-yy%L)*1.0+.5); z=bisel(q,junta)
    guarda(k,b*d**g*(.42+.58*z)[...,None],e*ef+inclina(z*hondo),rug*(.75+.25*ro)*(1.35-.35*z))
def bald(k,n,nx,ny,col,v,j,mort,P,rug,off=0,g=.6,ef=.3,diag=0,hondo=2.,extra=None,onda=0):
    r=np.random.default_rng(nx*7+ny); Y,X=np.mgrid[0:n,0:n]; w,h=n/nx,n/ny; x,y=((X+Y)%n,(X-Y)%n) if diag else(X,Y)
    f=(y//h).astype(int)%ny; xx=(x+(f%2)*w*off)%n; c=(xx//w).astype(int)%nx; id_=f*nx+c; b=np.array(col)[r.integers(0,len(col),nx*ny)[id_]]*(1+r.normal(0,v,nx*ny))[id_][...,None]
    if diag: id_=id_*0
    d,e,ro=piezas(X,Y,id_,P,5); q=np.minimum(np.minimum(xx%w,w-1-xx%w),np.minimum(y%h,h-1-y%h))-j/2; z=np.clip(q/2.5+.5,0,1)
    a=b*d**g; 
    if extra is not None: a=a*extra(id_)[...,None]
    inc=r.normal(0,.012,(nx*ny,2))[id_]*(1 if not diag else 0)   # ninguna baldosa queda perfectamente a nivel
    a=a*z[...,None]+np.array(mort)*d**.5*(1-z)[...,None]
    guarda(k,a,(e*ef+inc)*z[...,None]+inclina(np.clip(q/4,0,1)**.5*hondo)+(inclina(ruido(n,9,9,2))*onda if onda else 0),rug*(.7+.3*ro)*z+.8*(1-z))
def sill(k,n,rep,rows,col,v,j,mort,P,w,est=0,seed=1,g=1.,rug=.85,ef=1.,hondo=5):
    r=np.random.default_rng(seed); a=np.ones((n,n,3))*mort; z=np.zeros((n,n)); id_=np.zeros((n,n),int); h=n//rows; t=0; Y,X=np.mgrid[0:n,0:n]; es=np.ones((n,n))
    for q in range(rows):
        x=int(r.integers(0,n)); end=x+n; y1=(q+1)*h if q<rows-1 else n
        while x<end:
            W=int(r.uniform(*w)*n); W=end-x if end-x-W<w[0]*n*.7 else W; ix=np.arange(x+j,x+W)%n; y0=q*h+j; t+=1; m=np.ix_(np.arange(y0,y1),ix)
            a[m]=col[r.integers(len(col))]*(1+r.normal(0,v)); id_[m]=t; X[m]=np.arange(W-j)[None,:]
            dx=np.minimum(np.arange(W-j),np.arange(W-j)[::-1])[None,:]; dy=np.minimum(np.arange(y1-y0),np.arange(y1-y0)[::-1])[:,None]; z[m]=np.clip(np.minimum(dx,dy)/(5+3*r.random()),0,1)**.5
            if est:
                for l in np.arange(y0+r.integers(6,14),y1-6,est):
                    if r.random()<.88: es[np.ix_(np.arange(int(l),int(l)+max(3,est//4)),ix)]=.25+.2*r.random()
            x+=W
    d,e,ro=piezas(X,Y,id_,P,seed); es=cv2.GaussianBlur(es,(0,0),1.0) if est else es
    guarda(k,a*d**g*(.8+.2*z)[...,None]*(.72+.28*es)[...,None],e*ef+inclina(z*hondo+es*(3.5 if est else 0)),rug*(.8+.2*ro))
def liso(k,n,base,P,rug,g=1.,ef=1.,gris=0,nr=512,color=True):
    d,e,r=P; s=len(d); m=np.ix_(np.arange(n)%s,np.arange(n)%s); assert n%s==0 or s>=n,(k,n,s)
    d,e,r=d[m],e[m],r[m]; d=d.mean(-1,keepdims=True)*np.ones(3) if gris else d
    guarda(k,base*d**g if color else None,e*ef,rug*(.6+.4*r),nr=nr)
def entera(k,metros,rep,n,gira=0): # ajusta la foto a un numero entero de repeticiones para que no se vea la union
    v=max(1,round(rep/metros)); return foto(k,0,rep/v,rep,n,gira)
f=lambda k,m,rep,n,g=0:foto(k,0,m,rep,n,g)
# ---- maderas
listones('listones',1024,1.2,20,[C(142,88,58),C(120,70,47),C(158,102,66),C(104,60,42),C(172,118,74),C(130,72,52)],1.6,.05,f('oak_veneer_01',1.4,1.2,1024),.34,1.5,ef=.5)
listones('cieloraso',1024,1.2,24,[C(104,78,54),C(84,60,42),C(122,92,62),C(72,52,38)],9,.06,f('red_oak_veneer',1.,1.2,1024,1),.5,2.2,ef=.7,hondo=6)
liso('caoba',1024,C(150,86,60),entera('sapele_veneer_02',1.2,1.2,1024,1),.36,2.4,.6)
liso('veta',1024,C(232,232,232),entera('oak_veneer_01',1.2,1.2,1024),.42,.95,.6,gris=1)
liso('wenge',1024,C(78,66,58),entera('black_oak_veneer',1.,1.,1024),.42,1.5,.8)
liso('roblegris',1024,C(168,163,156),entera('washed_grey_oak_veneer',.9,.9,1024),.45,2.2,.8)
bald('tablagris',1024,2,4,[C(142,132,120),C(130,121,110),C(152,143,131)],.03,3,C(172,166,156),f('black_oak_veneer',1.,1.2,1024),.3,.5,1.7,.5)
# ---- piedra y revoque
pie=f('yellow_plaster',1.1,1.2,1024)
sill('piedra',1024,1.2,4,[C(200,180,148),C(188,166,134),C(208,192,164),C(192,172,144)],.04,8,C(128,112,92),pie,(.22,.42),seed=4,g=.75,ef=1.6)
sill('estriada',1024,1.5,5,[C(202,184,154),C(192,172,140),C(208,194,168)],.03,3,C(160,142,114),f('yellow_plaster',1.2,1.5,1024),(.3,.5),18,5,g=.7,ef=1.4)
sill('bloque',1024,1.4,6,[C(228,227,222),C(223,222,216)],.012,2,C(206,205,200),f('white_plaster_02',1.,1.4,1024),(.33,.42),22,6,g=.7,ef=1.)
y=np.arange(1024)[:,None]; on=np.sin((y+ruido(1024,4,4,4)*52)*2*np.pi*4/1024+ruido(1024,3,2,5)*.8); d,e,r=entera('yellow_plaster',1.6,1.6,1024); guarda('arenisca',(1+.035*on)[...,None]*C(204,160,104)*d**.45,e*1.,.85)
liso('estuco',512,C(238,238,238),entera('plaster_grey_04',1.2,1.2,512),.88,.12,.5,gris=1)
liso('rustico',512,C(220,220,220),entera('beige_wall_002',.75,1.5,512),.9,1.2,2.2,gris=1)
liso('pintura',512,None,entera('beige_wall_001',1.,1.,512),.62,1,.7,color=False)
liso('asfalto',512,C(224,224,224),entera('clean_asphalt',1.5,1.5,512),.9,1.4,1.6,gris=1)
# ---- ceramica, porcelanato, gres
b1,b2=f('white_plaster_02',.9,1.,512),f('grey_plaster_02',1.2,1.,512)
bald('ceramica',512,3,3,[C(172,112,68),C(162,104,62),C(180,120,74)],.03,2.5,C(196,150,104),b2,.28,g=.55,onda=.25)
bald('ocre',512,5,5,[C(206,156,96),C(200,150,92),C(210,162,104)],.03,2.5,C(170,122,72),b2,.3,g=.4,onda=.25)
bald('loseta',1024,2,2,[C(168,72,52)],0,60,C(176,166,154),f('grey_plaster_02',.8,.8,1024),.55,g=.6,ef=.8,diag=1,hondo=5)
bald('gres',512,4,8,[C(172,104,70),C(150,88,60),C(186,116,78),C(128,82,62)],.05,4,C(118,84,64),b2,.6,.5,g=.55,ef=.8,hondo=3)
v1=np.abs(ruido(512,5,7,11)+.35*ruido(512,22,26,12)); v2=np.abs(ruido(512,9,6,13)+.4*ruido(512,40,40,14))
def veta(id_):
    R=np.random.default_rng(8).integers(0,512,(id_.max()+1,2)); Y,X=np.mgrid[0:512,0:512]; y,x=(Y+R[id_,0])%512,(X+R[id_,1])%512; return (1-.09*np.exp(-(v1[y,x]/.045)**2)-.05*np.exp(-(v2[y,x]/.03)**2))*(1+.02*ruido(512,6,6,9)[y,x])
bald('marmol',512,3,3,[C(212,212,210),C(206,207,206)],.008,1.6,C(170,170,168),b1,.14,g=.12,ef=.03,extra=veta,hondo=1)
bald('azgris',512,4,3,[C(205,206,206),C(198,200,201)],.01,1.8,C(226,226,224),b1,.2,g=.5,ef=.06,onda=.12)
bald('azoscuro',512,4,3,[C(120,130,136),C(112,122,129)],.025,1.8,C(168,172,174),b2,.24,g=.55,ef=.1,onda=.12)
bald('azbeige',512,3,3,[C(226,218,202),C(222,213,196)],.01,1.6,C(204,195,178),b1,.2,g=.25,ef=.05,onda=.12)
bald('azblanco',512,4,3,[C(236,237,235),C(232,234,232)],.008,1.6,C(208,210,208),b1,.12,g=.06,ef=.02,onda=.22)
bald('baldosa',512,2,2,[C(238,238,238)],.015,3,C(184,184,184),b1,.4,g=.3,ef=.2)
bald('adoquin',1024,4,8,[C(224,224,224)],.05,8,C(158,158,158),f('grey_plaster_02',1.6,2.4,1024),.85,.5,g=.35,ef=1.3,hondo=5)
bald('ladrillo',512,5,16,[C(168,96,74),C(176,102,78),C(156,88,68)],.08,5,C(194,186,173),f('grey_plaster_02',.8,1.2,512),.85,.5,g=.9,ef=1.2,hondo=4)
# ---- terrazo: mismas piedras, mas definicion y con brillo pulido
def vor(k,s,seed):
    r=np.random.default_rng(seed); p=r.random((k,2))*s; q=np.concatenate([p+[a*s,b*s] for a in(-1,0,1) for b in(-1,0,1)]); y,x=np.mgrid[0:s,0:s]; d,i=cKDTree(q).query(np.stack([x,y],-1).reshape(-1,2),k=2); return (i[:,0]%k).reshape(s,s),(d[:,1]-d[:,0]).reshape(s,s)
i,e=vor(2600,2048,1); r=np.random.default_rng(3); pal=np.array([C(58,54,50),C(92,84,74),C(120,108,92),C(74,78,78),C(168,160,148),C(196,190,180)]); cc=pal[r.choice(6,2600,p=[.33,.2,.13,.12,.12,.10])]*r.uniform(.85,1.12,(2600,1)); j=r.uniform(4,22,2600)[i]
t=np.clip((e+2.2*ruido(2048,150,150,6)-j)/1.6+.5,0,1)[...,None]; gr=1+.05*ruido(2048,420,420,7)[...,None]+.05*ruido(2048,90,90,8)[...,None]; g=cv2.resize((cc[i]*gr*t+C(188,183,174)*(1+.035*ruido(2048,500,500,9))[...,None]*(1-t)),(1024,1024),interpolation=cv2.INTER_AREA)
guarda('granito',g,inclina(ruido(1024,5,5,3))*.35,np.full((1024,1024),.17)+.04*ruido(1024,12,12,4))
a=cv2.imread(f'{D}/meson.jpg')[...,::-1]/255.; z=C(96,92,84)*(1+.16*ruido(1024,170,170,31)+.10*ruido(1024,60,60,32))[...,None]; z[ruido(1024,110,110,33)>2.3]*=1.9; guarda('meson',z,inclina(ruido(1024,6,6,3))*.3,.2)
# ---- telas, pasto
liso('tela',512,C(224,224,224),entera('rough_linen',.5,.5,512),.95,3.5,2.6,gris=1)
liso('felpa',512,C(224,224,224),entera('curly_teddy_natural',.4,.8,512),.97,1.6,1.4,gris=1)
liso('cesped',512,C(204,204,184),entera('leafy_grass',1.5,3,512),.95,.8,1.)
# ---- acabados propios (foto de la muestra): se conserva su color y solo se agrega relieve
for k,rg,am in(('robleclaro',.4,1.),('robleoscuro',.42,1.),('cenefa',.2,.25),('veteado',.2,.2)):
    v=cv2.imread(f'{D}/{k}.jpg',0).astype(np.float32)/255; v=cv2.resize(v,(1024,1024),interpolation=cv2.INTER_AREA); h=v-cv2.GaussianBlur(v,(0,0),12); guarda(k,None,np.clip(inclina(h*9*am),-.6,.6),np.clip(rg-h*.6,.05,1),nr=1024 if k=='robleclaro' else 512)
# ---- cielo fotografico (mitad de arriba), sin el disco del sol: lo dibuja el visor en la direccion del sol de la casa
a=cv2.imread(f'{F}/cielo4.hdr',-1)[:1024]; a=np.clip(a/3.,0,1)**(1/2.2); cv2.imwrite(f'{D}/cielo.jpg',(a*255+.5).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,80])
print('texturas listas')
