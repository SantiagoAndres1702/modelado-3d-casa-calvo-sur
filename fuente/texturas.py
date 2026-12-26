"""Texturas procedurales (512 px, repetibles)."""
import numpy as np, sys, os
from PIL import Image, ImageFilter
D=sys.argv[1]; os.makedirs(D,exist_ok=True); n=512; R=np.random.default_rng(7)
def noise(sx,sy,a=1):
    f=np.fft.fftfreq(n)*n; g=np.exp(-(f[None,:]/sx)**2-(f[:,None]/sy)**2); v=np.fft.ifft2(np.fft.fft2(R.normal(size=(n,n)))*g).real; return v/v.std()*a
def save(k,a,q=88): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).convert('RGB').save(f'{D}/{k}.jpg',quality=q)
def rgb(g,c=(1,1,1)): return g[...,None]*np.array(c)
save('estuco',rgb(.93+noise(60,60,.012)+noise(200,200,.012)))
save('tela',rgb(.88+.06*np.sin(np.arange(n)*2*np.pi*64/n)[None,:]*np.sin(np.arange(n)*2*np.pi*64/n)[:,None]+noise(90,90,.03)))
save('cesped',rgb(.8+noise(40,40,.08)+noise(250,250,.14),(1,1,.9)))
save('veta',rgb(.88+noise(5,90,.05).T+noise(200,20,.02).T))
def tiles(k,nx,ny,j,v,off=0,mort=.72,base=.93):
    a=np.zeros((n,n)); w,h=n/nx,n/ny
    y,x=np.mgrid[0:n,0:n]; r=(y//h).astype(int); xx=(x+(r%2)*w*off)%n; c=(xx//w).astype(int)
    t=R.normal(0,v,(ny,nx)); a=base+t[r%ny,c%nx]+noise(30,30,.01); a[(xx%w<j)|(y%h<j)]=mort; save(k,rgb(a))
tiles('baldosa',2,2,3,.015); tiles('baldosa_b',2,4,3,.02,.5); tiles('azulejo',6,12,3,.012,.5,.8); tiles('adoquin',4,8,4,.05,.5,.62,.88)
# madera: 10 tablas; color absoluto (sRGB)
y,x=np.mgrid[0:n,0:n]; h=n/10; r=(y//h).astype(int); s=R.integers(0,n,10)[r]; c=((x+s)%n//(n/2)).astype(int); t=R.normal(0,.05,(10,2))[r,c]; g=.95+t+noise(4,120,.045)+noise(20,200,.02)
g[(y%h<1.5)|((x+s)%(n//2)<1.5)]*=.6; save('madera',rgb(g,(.78,.60,.44)))
hh=n/16; r=(y//hh).astype(int); w=n/5; xx=(x+(r%2)*w/2)%n; c=(xx//w).astype(int); t=R.normal(0,.09,(16,5))[r,c]; g=.92+t+noise(90,90,.05); a=rgb(g,(.70,.40,.31)); a[(xx%w<5)|(y%hh<5)]=(.76,.73,.68); save('ladrillo',a)
# ---- v2: acabados reales de la casa (colores tomados de las fotos). Color absoluto.
from scipy.spatial import cKDTree
def C(*c): return np.array(c)/255
def vor(k,s,seed):   # celdas de Voronoi repetibles: id, distancia al borde
    r=np.random.default_rng(seed); p=r.random((k,2))*s; q=np.concatenate([p+[a*s,b*s] for a in(-1,0,1) for b in(-1,0,1)]); y,x=np.mgrid[0:s,0:s]
    d,i=cKDTree(q).query(np.stack([x,y],-1).reshape(-1,2),k=2); return (i[:,0]%k).reshape(s,s),(d[:,1]-d[:,0]).reshape(s,s)
def sua(a): return Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).resize((n,n),Image.LANCZOS)
# granito (terrazo) de la sala
i,e=vor(2600,1024,1); r=np.random.default_rng(3); pal=np.array([C(58,54,50),C(92,84,74),C(120,108,92),C(74,78,78),C(168,160,148),C(196,190,180)]); cc=pal[r.choice(6,2600,p=[.33,.2,.13,.12,.12,.10])]*r.uniform(.85,1.12,(2600,1))
g=np.where((e>r.uniform(2,11,2600)[i])[...,None],cc[i],C(188,183,174)); sua(g).save(f'{D}/granito.jpg',quality=88)
# listón de madera rojiza angosto (piso 2)
def listones(k,nb,pal,junta,var,gr=.05,cortes=2):
    r=np.random.default_rng(len(k)); y,x=np.mgrid[0:n,0:n]; h=n/nb; f=(x//h).astype(int); s=r.integers(0,n,nb)[f]; c=((y+s)%n*cortes//n).astype(int)
    b=np.array(pal)[r.integers(0,len(pal),(nb,cortes))[f,c]]*(1+r.normal(0,var,(nb,cortes)))[f,c][...,None]
    b=b*(1+noise(120,5,gr)+noise(30,14,.03))[...,None]; b[(x%h<junta)|((y+s)%(n//cortes)<1.2)]*=.45; save(k,b)
listones('listones',20,[C(142,88,58),C(120,70,47),C(158,102,66),C(104,60,42),C(172,118,74),C(130,72,52)],1.3,.05)
listones('cieloraso',24,[C(104,78,54),C(84,60,42),C(122,92,62),C(72,52,38)],6,.06,.08)
# piedra bogotana: sillares lisos y estriados
def sill(k,rows,col,v,j,mort,w=(.18,.4),est=0,seed=1,amp=.05):
    r=np.random.default_rng(seed); a=np.ones((n,n,3))*mort; h=n//rows; ns=noise(20,60,amp)+noise(150,150,.02)
    for q in range(rows):
        x=int(r.integers(0,n)); end=x+n
        while x<end:
            W=int(r.uniform(*w)*n); W=end-x if end-x-W<w[0]*n*.7 else W; ix_=np.arange(x+j,x+W)%n; c=col[r.integers(len(col))]*(1+r.normal(0,v)); y0,y1=q*h+j,(q+1)*h
            a[y0:y1][:,ix_]=c
            if est:
                for m in np.arange(y0+r.integers(3,8),y1-3,est): a[int(m):int(m)+max(2,est//5)][:,ix_]*=.72 if r.random()<.85 else 1
            x+=W
    save(k,a*(1+ns)[...,None])
beig=[C(200,180,148),C(188,166,134),C(208,192,164),C(192,172,144)]
sill('piedra',4,beig,.04,4,C(128,112,92),(.22,.42),seed=4)
sill('estriada',5,[C(202,184,154),C(192,172,140),C(208,194,168)],.03,3,C(140,120,92),(.3,.5),9,5)
sill('bloque',6,[C(228,227,222),C(223,222,216)],.012,3,C(196,195,190),(.33,.42),11,6,.01)
y,x=np.mgrid[0:n,0:n]; on=np.sin((y+noise(4,4,26))*2*np.pi*4/n+noise(3,2,.8)); save('arenisca',(1+.035*on+noise(200,200,.02))[...,None]*C(204,160,104))
# baldosas
def bald(k,nx,ny,col,v,j,mort,off=0,vt=(20,20,.03),diag=0):
    r=np.random.default_rng(nx*7+ny); y,x=np.mgrid[0:n,0:n]; w,h=n/nx,n/ny
    if diag: x,y=(x+y)%n,(x-y)%n
    f=(y//h).astype(int)%ny; xx=(x+(f%2)*w*off)%n; c=(xx//w).astype(int)%nx; b=np.array(col)[r.integers(0,len(col),(ny,nx))[f,c]]*(1+r.normal(0,v,(ny,nx)))[f,c][...,None]
    b=b*(1+noise(*vt))[...,None]; b[(xx%w<j)|(y%h<j)]=mort; save(k,b)
bald('ceramica',3,3,[C(172,112,68),C(162,104,62),C(180,120,74)],.02,2.5,C(196,150,104),vt=(6,22,.09))
bald('ocre',5,5,[C(206,156,96),C(200,150,92),C(210,162,104)],.02,2.5,C(170,122,72))
bald('loseta',2,2,[C(168,72,52),C(158,64,46),C(176,82,58)],.03,30,C(176,166,154),diag=1)
bald('gres',4,8,[C(172,104,70),C(150,88,60),C(186,116,78),C(128,82,62)],.05,3,C(118,84,64),.5,(60,60,.04))
bald('marmol',3,3,[C(212,212,210),C(206,207,206)],.008,1.6,C(170,170,168),vt=(7,9,.045))
bald('azgris',4,3,[C(205,206,206),C(198,200,201)],.008,1.6,C(226,226,224),vt=(12,12,.035))
bald('azoscuro',4,3,[C(120,130,136),C(112,122,129)],.02,1.6,C(168,172,174),vt=(12,12,.06))
bald('azbeige',3,3,[C(226,218,202),C(222,213,196)],.008,1.6,C(204,195,178),vt=(9,9,.012))
bald('azblanco',4,3,[C(236,237,235),C(232,234,232)],.006,1.6,C(208,210,208),vt=(9,9,.006))
y,x=np.mgrid[0:n,0:n]; t=np.hypot((x%128)-64,(y%128)-64); b=np.ones((n,n,3))*C(214,206,190); b[(np.abs(t-40)<6)|(t<14)]=C(150,122,92); b[(np.abs(((x+64)%128)-64)<4)]=C(170,140,104); save('cenefa',b)
g=noise(3,40,1); b=np.ones((n,n,3))*C(238,236,230); b[np.abs(g)<.05]=C(206,176,150); save('veteado',b)
save('caoba',(1+noise(120,5,.07)+noise(8,3,.05))[...,None]*C(150,86,60)); save('wenge',(1+noise(5,160,.16)+noise(3,40,.08))[...,None]*C(78,66,58))
save('meson',(1+noise(200,200,.16))[...,None]*C(96,92,84)); save('rustico',rgb(.86+noise(110,110,.045)))
# cocina actual del piso 3: roble gris y baldosa tipo tabla
save('roblegris',(1+noise(6,150,.05)+noise(3,30,.045))[...,None]*C(168,163,156))
bald('tablagris',2,4,[C(142,132,120),C(130,121,110),C(152,143,131)],.03,2.5,C(172,166,156),.5,(5,60,.09))
