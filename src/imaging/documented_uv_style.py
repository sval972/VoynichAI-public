"""Literal E433 background-subtraction recipe, not physical ultraviolet evidence."""
import cv2
import numpy as np

def plate(gray):
    if gray.dtype!=np.uint8 or gray.ndim!=2 or min(gray.shape)<=0:raise ValueError('Nonempty uint8 grayscale required')
    cv2.setNumThreads(1)
    sigma=max(45,int(gray.shape[1]*.035))
    blur=cv2.GaussianBlur(gray,(0,0),sigmaX=sigma,sigmaY=sigma)
    diff=cv2.normalize(cv2.subtract(blur,gray),None,0,255,cv2.NORM_MINMAX)
    t=cv2.convertScaleAbs(cv2.GaussianBlur(diff,(3,3),0),alpha=1.4,beta=0)
    return np.clip(cv2.addWeighted(np.full_like(t,18),1.,t,1.,0),0,255).astype(np.uint8)

def jpeg85(gray):
    if gray.dtype!=np.uint8 or gray.ndim!=2:raise ValueError('uint8 grayscale required')
    ok,b=cv2.imencode('.jpg',cv2.merge([gray]*3),[cv2.IMWRITE_JPEG_QUALITY,85])
    if not ok:raise ValueError('JPEG encode refused')
    pixels=cv2.imdecode(b,cv2.IMREAD_GRAYSCALE)
    return pixels,b.tobytes()
