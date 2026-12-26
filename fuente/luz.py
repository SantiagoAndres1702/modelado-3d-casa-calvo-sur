# luz.py LM.npy SALIDA.jpg CALIDAD MODELO.glb : quita el ruido de la luz sin mezclar superficies vecinas del mapa
import numpy as np,sys,cv2,json,struct,pyoidn
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
a=np.load(sys.argv[1]).astype(np.float32); H=a.shape[0]
g=open(sys.argv[4],'rb').read(); n=struct.unpack('<I',g[12:16])[0]; J=json.loads(g[20:20+n]); B=g[28+n:]
def lee(i):
    A=J['accessors'][i]; v=J['bufferViews'][A['bufferView']]; d={5126:np.float32,5125:np.uint32,5123:np.uint16}[A['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[A['type']]
    return np.frombuffer(B,d,A['count']*k,v.get('byteOffset',0)+A.get('byteOffset',0)).reshape(-1,k)
T=np.concatenate([lee(p['attributes']['TEXCOORD_1'])[lee(p['indices']).ravel()].reshape(-1,3,2) for m in J['meshes'] for p in m['primitives']])*H
# islas: triángulos que comparten vértices en el mapa
_,q=np.unique(np.round(T.reshape(-1,2)*8).astype(np.int64)@np.array([1<<20,1]),return_inverse=True); q=q.reshape(-1,3); m=q.max()+1
isla=connected_components(coo_matrix((np.ones(len(q)*2),(q[:,[0,1]].T.ravel(),q[:,[1,2]].T.ravel())),(m,m)),False)[1][q[:,0]]
I=np.zeros((H,H),np.int32)
for t,k in zip(np.round((T-.5)*256).astype(np.int32),isla): cv2.fillConvexPoly(I,t,int(k)+1,cv2.LINE_8,8)
print('islas',isla.max()+1,'ocupado',(I>0).mean())
iy,ix=nd.distance_transform_edt(I==0,return_distances=False,return_indices=True); K=I[iy,ix]
c=np.random.default_rng(3).random((K.max()+1,3),np.float32)
r=np.asarray(pyoidn.denoise(np.ascontiguousarray(a),c[K],np.ascontiguousarray(c[K][...,::-1]*2-1),hdr=True,clean_aux=True)).copy()
# franjas angostas (marcos, dinteles, bordes): promedio dentro de la misma isla, que el filtro general no resuelve bien
for k,o in enumerate(nd.find_objects(I)):
    if o is None: continue
    h,w=(e.stop-e.start for e in o)
    if min(h,w)>40 or max(h,w)<4: continue
    M=(I[o]==k+1).astype(np.float32); z=lambda x:cv2.GaussianBlur(x,(0,0),2.6,borderType=cv2.BORDER_CONSTANT); L=np.minimum(a[o],8)*M[...,None]
    f=z(L)/np.maximum(z(M),1e-4)[...,None]; r[o]=np.where(M[...,None]>0,f,r[o])
r=r[iy,ix]
v=np.clip(r/4,0,1); s=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
cv2.imwrite(sys.argv[2],(s[...,::-1]*255+.5).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,int(sys.argv[3]),cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
