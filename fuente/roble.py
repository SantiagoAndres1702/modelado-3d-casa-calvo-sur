"""Texturas del piso y el guardaescobas de los cuartos del piso 2, sacadas de la foto de la muestra.
uso: python3 roble.py FOTO CARPETA_TEX"""
import sys,numpy as np
from PIL import Image,ImageOps,ImageFilter
F=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); K=F.width/1500; R=np.random.default_rng(5)
def endereza(q,w,h):  # cuadrilatero (arriba-izq, abajo-izq, abajo-der, arriba-der) a rectangulo, con perspectiva
    A=[];B=[]
    for (X,Y),(x,y) in zip(((0,0),(0,h),(w,h),(w,0)),[(a*K,b*K) for a,b in q]):
        A+=[[X,Y,1,0,0,0,-x*X,-x*Y],[0,0,0,X,Y,1,-y*X,-y*Y]]; B+=[x,y]
    return F.transform((w,h),Image.PERSPECTIVE,np.linalg.solve(np.array(A,float),np.array(B,float)),Image.BICUBIC)
def pareja(im,r):  # quita sombras y reflejos de la tienda, conserva la veta y el color medio
    a=np.asarray(im,float); s=im.resize((im.width//8,im.height//8),Image.BOX); p=r//8
    s=Image.fromarray(np.pad(np.asarray(s),((p,p),(p,p),(0,0)),'reflect')).filter(ImageFilter.GaussianBlur(p/2.5)).crop((p,p,p+s.width,p+s.height))
    b=np.asarray(s.resize(im.size,Image.BICUBIC),float); m=np.median(a.reshape(-1,3),0); return a/b*(.75*m+.25*b)
def escribe(a,k,q=84): Image.fromarray(np.clip(a,0,255).astype('uint8')).save(f'{sys.argv[2]}/{k}.jpg',quality=q)
n=2048; filas=14; T=2.44; bw=n/filas; W=int(np.ceil(bw))+2; L=n//2  # tablas de 0,174 x 1,22 m
der=pareja(endereza([(846,30),(782,1180),(1232,1180),(1272,30)],W,int(L*1.25)),260)
izq=pareja(endereza([(530,60),(110,790),(562,790),(692,60)],W,int(L*1.05)),260)
m=np.median(der.reshape(-1,3),0); CLARO=np.array((192,167,136.))  # color de la muestra, corregida la luz azulada de la tienda (el carton blanco sale 207,219,245)
der*=CLARO/m; izq*=CLARO/np.median(izq.reshape(-1,3),0); izq=CLARO+(izq-CLARO)*der.std()/izq.std(); print('claro',m)
a=np.zeros((n,n,3))
for f in range(filas):
    x0,x1=round(f*bw),round((f+1)*bw); off=int(R.integers(0,L)) if f%2 else int(R.integers(0,L//3))
    for k in range(2):
        s=der if R.random()<.62 else izq; o=int(R.integers(0,s.shape[0]-L+1)); t=s[o:o+L,:x1-x0].copy()
        if R.random()<.5: t=t[::-1]
        if R.random()<.5: t=t[:,::-1]
        t*=1+R.normal(0,.035); t[:,:1]*=.62; t[:,-1:]*=.8; t[:2]*=.68
        a[(np.arange(L)+off+k*L)%n,x0:x1]=t
escribe(a,'robleclaro')
# guardaescobas: veta a lo largo (horizontal), franjas de 10 cm que se repiten cada 1,20 m
g=pareja(endereza([(720,60),(488,1500),(738,1500),(826,60)],86,1024),200); print('oscuro',np.median(g.reshape(-1,3),0))
g*=np.array((122,102,77.))/np.median(g.reshape(-1,3),0); g=g.transpose(1,0,2); e=80; w=np.linspace(0,1,e)[None,:,None]; g[:,:e]=g[:,:e]*w+g[:,-e:][:,::-1]*(1-w)*.5+g[:,:e]*(1-w)*.5; g[:,-e:]=g[:,-e:]*(1-w)+g[:,:e][:,::-1]*w
escribe(np.concatenate([g[:, ::(1 if i%2 else -1)] for i in range(12)])[:1024],'robleoscuro',86)
