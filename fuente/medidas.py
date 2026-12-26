# Uso: python3 fuente/medidas.py CARPETA (con dwg/p1.json, p2.json y p3.json exportados de los DWG). Compara cada cara de muro del modelo con las lineas del plano.
import json,sys
src=open('fuente/construir.py').read().split('\n')
end=[i for i,l in enumerate(src) if l.startswith('# ---------- losas')][0]
off_on=True
off={0:0,1:-.15,2:0}
def lines(n):
    d=json.load(open(f'{sys.argv[1]}/dwg/p{n+1}.json'));V=[];H=[]
    for e in d['entities']:
        if e['type'] not in('LINE','LWPOLYLINE'): continue
        v=[(p['x'],p['y']) for p in e['vertices']] if 'vertices' in e else [(e[k]['x'],e[k]['y']) for k in('startPoint','endPoint')]
        for a,b in zip(v,v[1:]):
            if abs(a[0]-b[0])<.004: V.append((a[0],*sorted((a[1],b[1]))))
            if abs(a[1]-b[1])<.004: H.append((a[1],*sorted((a[0],b[0]))))
    return V,H
L=[lines(n) for n in range(3)]
for modo in([],['--propuesta']):
    sys.argv=['construir.py','/tmp/medidas']+modo; g={'__file__':'fuente/construir.py'}
    import sys as _s, types; _s.modules.setdefault('bmesh',types.ModuleType('bmesh')); mm=types.ModuleType('mathutils'); mm.Matrix=mm.Vector=None; _s.modules['mathutils']=mm
    exec('\n'.join(src[:end]).replace('import bpy, bmesh, sys','bpy=None; import sys') ,g)
    tot=0;ok=0;bad=[]
    for w in g['WALL']:
        l,x0,y0,x1,y1=w[:5]
        for nm,c,a,b,S_ in(('x',x0,y0,y1,0),('x',x1,y0,y1,0),('y',y0,x0,x1,1),('y',y1,x0,x1,1)):
            if b-a<.25: continue
            o=off[l] if off_on else 0
            if S_==0: c-=o
            else: a-=o;b-=o
            d=[abs(q[0]-c) for q in L[l][S_] if min(q[2],b)-max(q[1],a)>.5*(b-a)*.4]
            m=min(d,default=9);tot+=1
            if m<=.02: ok+=1
            else: bad.append((l+1,nm,round(c,2),round(a,2),round(b,2),round(m,2)))
    print('PROPUESTA' if modo else 'V3',tot,'caras;',ok,'a 2 cm o menos');[print(' ',*b) for b in bad]
