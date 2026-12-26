import numpy as np,sys,cv2,time
a=np.load(sys.argv[1]).astype(np.float32); print(a.shape,np.percentile(a[a.sum(2)>0],[5,50,95,99]))
if len(sys.argv)>4:
    import pyoidn; r=pyoidn.denoise(np.ascontiguousarray(a),hdr=True); a=np.asarray(r)
v=np.clip(a/4,0,1); s=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055); cv2.imwrite(sys.argv[2],(s[...,::-1]*255+.5).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,int(sys.argv[3])])
